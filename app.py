import os,secrets,requests
from flask import Flask,request,session,redirect,render_template,abort,flash
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY',secrets.token_hex(32)); app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=os.environ.get('RENDER')=='true')
URL=os.environ.get('SUPABASE_URL','').rstrip('/'); KEY=os.environ.get('SUPABASE_KEY','')
class SessionExpired(Exception):
 pass

def save_session(result):
 session['token'] = result['access_token']
 if result.get('refresh_token'):
  session['refresh_token'] = result['refresh_token']
 if result.get('user'):
  session['uid'] = result['user']['id']

def refresh_session():
 token = session.get('refresh_token')
 if not token:
  raise SessionExpired()
 r = requests.post(
  URL + '/auth/v1/token?grant_type=refresh_token',
  json={'refresh_token': token},
  headers={'apikey': KEY},
  timeout=15
 )
 if r.status_code in (400, 401, 403):
  raise SessionExpired()
 if not r.ok:
  raise ValueError('Authentication service unavailable. Try again.')
 result = r.json()
 if not result.get('access_token'):
  raise SessionExpired()
 save_session(result)

def api(path,method='GET',data=None,auth=True):
 if not URL or not KEY:
  raise ValueError('Configure Supabase environment variables first.')

 def send():
  headers = {
   'apikey': KEY,
   'Prefer': 'return=representation'
  }
  if auth:
   if not session.get('token'):
    raise SessionExpired()
   headers['Authorization'] = 'Bearer ' + session['token']
  return requests.request(
   method, URL + path, json=data,
   headers=headers, timeout=15
  )

 r = send()

 if auth and r.status_code == 401:
  refresh_session()
  r = send()
  if r.status_code == 401:
   raise SessionExpired()

 if not r.ok:
  try:
   error = r.json()
   message = error.get('message') or error.get('msg') or error.get('error_description') or 'Request failed'
  except ValueError:
   message = 'Service unavailable. Try again.'
  raise ValueError(message)

 return r.json() if r.content else None

@app.errorhandler(SessionExpired)
def expired_session(e):
 session.clear()
 flash('Your session expired. Please sign in again.')
 return redirect('/login')

@app.before_request
def csrf():
 if 'csrf' not in session: session['csrf']=secrets.token_hex(24)
 if request.method=='POST' and request.form.get('csrf')!=session['csrf']: abort(403)
@app.errorhandler(ValueError)
@app.errorhandler(requests.RequestException)
def error(e):
 flash(str(e) if isinstance(e,ValueError) else 'Database unavailable. Try again.'); return redirect('/login' if not session.get('token') else '/') if request.method=='POST' else (str(e),503)
@app.route('/health')
def health(): return 'ok'
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  data={'email':request.form['email'],'password':request.form['password']}; signup=request.form.get('action')=='signup'
  result=api('/auth/v1/signup' if signup else '/auth/v1/token?grant_type=password','POST',data,False)
  if not result.get('access_token'): flash('Check your email to confirm registration, then sign in.'); return redirect('/login')
  session.clear(); save_session(result); return redirect('/')
 return render_template('index.html',login=True)
@app.post('/logout')
def logout(): session.clear(); return redirect('/login')
@app.route('/',methods=['GET','POST'])
def home():
 if not session.get('token'): return redirect('/login')
 if request.method=='POST':
  api('/rest/v1/ticket_tickets','POST',{'subject':request.form['subject'][:160],'description':request.form['description'][:5000],'priority':request.form['priority'],'customer':session['uid']}); return redirect('/')
 profile=api('/rest/v1/ticket_profiles?id=eq.'+session['uid'])[0]; tickets=api('/rest/v1/ticket_tickets?order=created_at.desc'); q=request.args.get('q','').lower(); status=request.args.get('status',''); filtered=[t for t in tickets if q in (t['subject']+' '+str(t['id'])).lower() and (not status or t['status']==status)]
 return render_template('index.html',tickets=filtered,all_tickets=tickets,role=profile['role'])
@app.route('/ticket/<int:id>',methods=['GET','POST'])
def ticket(id):
 if not session.get('token'): return redirect('/login')
 rows=api(f'/rest/v1/ticket_tickets?id=eq.{id}');
 if not rows: abort(404)
 role=api('/rest/v1/ticket_profiles?id=eq.'+session['uid'])[0]['role']
 if request.method=='POST':
  if request.form.get('action')=='status':
   if role not in ('agent','admin'): abort(403)
   api(f'/rest/v1/ticket_tickets?id=eq.{id}','PATCH',{'status':request.form['status']})
  else: api('/rest/v1/ticket_messages','POST',{'ticket_id':id,'author':session['uid'],'body':request.form['body'][:5000],'internal':request.form.get('internal')=='yes'})
  return redirect(f'/ticket/{id}')
 return render_template('index.html',ticket=rows[0],messages=api(f'/rest/v1/ticket_messages?ticket_id=eq.{id}&order=created_at.asc'),role=role)
