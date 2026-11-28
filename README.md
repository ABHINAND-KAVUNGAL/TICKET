# TICKET
1. Reuse the existing Supabase project. Run schema.sql in SQL Editor once.
2. Enable email/password authentication. Configure Site URL to your Render URL and allow that URL as a redirect. Confirm signup emails before logging in.
3. Upload these files to a GitHub repository. Create a Render Blueprint from the repo, or a free Python web service with build command `pip install -r requirements.txt` and start command `gunicorn app:app`.
4. Set SUPABASE_URL to project URL, SUPABASE_KEY to publishable or anon key (never service role), and SECRET_KEY to a strong random secret (Blueprint generates it).
5. Register an account. To make it staff, run `update public.ticket_profiles set role='agent' where id=(select id from auth.users where email='YOUR_EMAIL');` in SQL Editor.
Local: install requirements, export the three environment variables in your shell, then run `flask --app app run`.
MVP includes login, ticket creation, staff inbox, status updates, replies, private notes, filtering and counts. Staff share an inbox. No automatic assignment, SLA, ratings, CSV, or advanced analytics yet. Sessions expire when the Supabase access token expires; sign out and back in. Live database and deployment require your own account configuration.
