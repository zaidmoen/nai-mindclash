# Single-project Vercel deployment

The root vercel.json uses Vercel Services (beta): Vite at frontend/, Django at backend/. Keep Root Directory at repository root and framework Services. Routes /api/, /admin/, /manage/, /organizers/ and /static/ go to Django. All other paths go to React. No external backend service is required.

## Database (one-time)
Create a dedicated Supabase project and a private schema using SQL Editor: CREATE SCHEMA IF NOT EXISTS mindclash; . Disable Data API for this dedicated project or keep mindclash outside all exposed schemas. Use the session pooler (port 5432), SSL required. Do not use SQLite in production. Read backend/SUPABASE.md.

## Vercel project
Import zaidmoen/nai-mindclash, select main, repository root, Services. Keep default service build detection. Configure these variables for production only:
- DJANGO_DEBUG=0
- DJANGO_SECRET_KEY: random secret of at least 50 characters, sensitive
- DATABASE_URL: Supabase session pooler PostgreSQL connection string including sslmode=require, sensitive
- DATABASE_SCHEMA=mindclash
- DJANGO_ALLOWED_HOSTS: actual production hostname (no https://)
- CSRF_TRUSTED_ORIGINS: actual production origin including https://
- VITE_API_BASE_URL=/api/v1
- REGISTRATION_OPEN=0 initially
- REGISTRATION_RATE=10/hour

Use the actual assigned domain; add any custom domain explicitly. Do not set ALLOWED_HOSTS=* or expose secrets through VITE_ variables. Use separate database and secrets if deploying previews; do not share production student data with previews.

## Initialize database before opening registration
On a trusted local machine, activate the backend Python environment and set the production database connection and schema in a local gitignored backend/.env. Set DJANGO_DEBUG=0 and a strong secret for the migration command. Run python manage.py migrate and python manage.py createsuperuser. Verify python manage.py showmigrations. Do not create a default admin password in the repo or run migrations on each request. If local data already exists, back up and plan a data transfer before switching.

Deploy, verify /api/v1/health/, /api/v1/registration/config/, /manage/ staff login, and the static assets on the organizer page. Verify registration and payment operations using a separate test database or approved test records. Then set REGISTRATION_OPEN=1 and redeploy production. Enable edge rate limiting for registration and admin login. DRF's default per-process cache is not a distributed rate limiter.

If Services is unavailable for the account, deploy two Vercel projects from the same repository (frontend and backend roots) as a fallback; this is not a single-project deployment. No Render is required. The single-project configuration has not been verified on a live deployment yet.
