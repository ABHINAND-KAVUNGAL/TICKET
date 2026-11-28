import os,secrets,requests,time,hmac
from werkzeug.exceptions import HTTPException
from flask import Flask,request,session,redirect,render_template,abort,flash
app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY',secrets.token_hex(32)); app.config.update(SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',SESSION_COOKIE_SECURE=os.environ.get('RENDER')=='true')
if os.environ.get('RENDER')=='true' and not os.environ.get('SECRET_KEY'):
 raise RuntimeError('SECRET_KEY must be configured on Render')
app.config['MAX_CONTENT_LENGTH']=64*1024
URL=os.environ.get('SUPABASE_URL','').rstrip('/'); KEY=os.environ.get('SUPABASE_KEY','')
class SessionExpired(Exception):
 pass

def save_session(result):
 session['token'] = result['access_token']
 session['expires_at'] = time.time() + int(result.get('expires_in',3600))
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

 if auth and session.get('expires_at',float('inf')) <= time.time()+30:
  refresh_session()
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
  raise ValueError("Request could not be completed. Check your details and try again.")

 return r.json() if r.content else None

@app.errorhandler(SessionExpired)
def expired_session(e):
 session.clear()
 flash('Your session expired. Please sign in again.')
 return redirect('/login')

@app.before_request
def csrf():
 if 'csrf' not in session: session['csrf']=secrets.token_hex(24)
 if request.method=='POST' and not hmac.compare_digest(request.form.get('csrf',''),session['csrf']): abort(403)
@app.errorhandler(ValueError)
@app.errorhandler(requests.RequestException)
def error(e):
 flash(str(e) if isinstance(e,ValueError) else 'Database unavailable. Try again.'); return redirect('/login' if not session.get('token') else '/') if request.method=='POST' else (render_template('error.html',message='The service is temporarily unavailable. Please try again.'),503)
@app.after_request
def security_headers(response):
 response.headers['X-Content-Type-Options']='nosniff'
 response.headers['X-Frame-Options']='DENY'
 response.headers['Referrer-Policy']='no-referrer'
 response.headers['Cache-Control']='no-store'
 response.headers['Content-Security-Policy']="default-src 'self'; style-src 'self' 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'"
 return response

def field(name,limit):
 value=request.form.get(name,'').strip()
 if not value or len(value)>limit: raise ValueError('Please check the required fields and length limits.')
 return value

def choice(name,allowed):
 value=request.form.get(name,'')
 if value not in allowed: raise ValueError('Invalid selection.')
 return value

def profile_role():
 rows=api('/rest/v1/ticket_profiles?id=eq.'+session['uid'])
 if not rows: raise ValueError('Your workspace profile is unavailable.')
 return rows[0]['role']

@app.errorhandler(HTTPException)
def http_error(e):
 return render_template('error.html',message=e.name),e.code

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
  api('/rest/v1/ticket_tickets','POST',{'subject':field('subject',160),'description':field('description',5000),'priority':choice('priority',('Low','Medium','High','Critical')),'customer':session['uid']}); return redirect('/')
 profile={'role':profile_role()}; tickets=api('/rest/v1/ticket_tickets?order=created_at.desc'); q=request.args.get('q','').lower(); status=request.args.get('status',''); filtered=[t for t in tickets if q in (t['subject']+' '+str(t['id'])).lower() and (not status or t['status']==status)]
 return render_template('index.html',tickets=filtered,all_tickets=tickets,role=profile['role'])
@app.route('/ticket/<int:id>',methods=['GET','POST'])
def ticket(id):
 if not session.get('token'): return redirect('/login')
 rows=api(f'/rest/v1/ticket_tickets?id=eq.{id}');
 if not rows: abort(404)
 role=profile_role()
 if request.method=='POST':
  if request.form.get('action')=='status':
   if role not in ('agent','admin'): abort(403)
   api(f'/rest/v1/ticket_tickets?id=eq.{id}','PATCH',{'status':choice('status',('Open','In Progress','Pending','Resolved','Closed'))})
  else: api('/rest/v1/ticket_messages','POST',{'ticket_id':id,'author':session['uid'],'body':field('body',5000),'internal':role in ('agent','admin') and request.form.get('internal')=='yes'})
  return redirect(f'/ticket/{id}')
 return render_template('index.html',ticket=rows[0],messages=api(f'/rest/v1/ticket_messages?ticket_id=eq.{id}&order=created_at.asc'),role=role)
