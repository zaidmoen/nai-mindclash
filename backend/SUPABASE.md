# Supabase PostgreSQL setup

Django is the only database client; React communicates with Django REST API. Use a dedicated Supabase project for MINDCLASH. Do not add database credentials or service keys to the frontend.

1. Create a project and turn off Data API in Integrations > Data API. No client-side Supabase access is needed.
2. In SQL Editor, create a new non-exposed schema: `CREATE SCHEMA IF NOT EXISTS mindclash;` (run once).
3. From Connect, copy the Session pooler connection string (port 5432, suitable for IPv4), or direct connection if supported. URL-encode special characters in the password. In backend/.env set DATABASE_URL to the copied URL with sslmode=require and DATABASE_SCHEMA=mindclash. Use a new project/schema; changing schema does not migrate existing records.
4. Run python manage.py migrate, python manage.py createsuperuser, python manage.py collectstatic --noinput.
5. Verify with python manage.py check and python manage.py showmigrations. Open /organizers/ with your staff account. Never commit .env.

Do not add the mindclash schema to exposed schemas. For existing local data, back up and plan an explicit migration before switching; existing rows are not copied automatically. Prefer a dedicated least-privilege database role that owns the schema for production; connection secrets stay server-side. Use HTTPS and proper DJANGO_ALLOWED_HOSTS / CORS_ALLOWED_ORIGINS / CSRF_TRUSTED_ORIGINS. Fees are confirmed manually; no payment gateway or automatic payment verification is implemented.
