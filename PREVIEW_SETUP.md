# Isolated MINDCLASH preview (shared Supabase project)

The restricted role and schema were created by an administrator. No registration data was copied. The login is initially disabled and has no password. The operator must privately set a strong unique password and enable LOGIN.

## 1. Enable the preview login

In Supabase SQL Editor, run the following after replacing the placeholder with a strong random password that you keep private. Use a random alphanumeric password at least 32 characters long to avoid URL encoding issues. Do not commit credentials.

```sql
ALTER ROLE mindclash_preview_app WITH LOGIN PASSWORD 'REPLACE_WITH_YOUR_RANDOM_PASSWORD';
```

## 2. Connect locally and initialize Django tables

Copy the Session pooler URL (port 5432) from the project's Connect dialog. Replace the username with `mindclash_preview_app.wctxbcckujwrkexxetaj` and password with the new role password. Keep the original pooler host and /postgres path. Do not use the production postgres password.

From the backend directory on the refactor branch, run in PowerShell with its virtual environment activated:

```powershell
$secure = Read-Host "Preview database URL" -AsSecureString
$env:MINDCLASH_PREVIEW_DATABASE_URL = [System.Net.NetworkCredential]::new("", $secure).Password
$env:VERCEL_ENV = "preview"
$env:DJANGO_DEBUG = "1"
python manage.py migrate
python manage.py createsuperuser
Remove-Item Env:MINDCLASH_PREVIEW_DATABASE_URL
Remove-Item Env:VERCEL_ENV
Remove-Item Env:DJANGO_DEBUG
```

The runtime verifies current_user, current_schema and the absence of production schema access on connection. Django creates tables only in mindclash_preview. Use fake participant information only.

## 3. Configure Vercel

Add MINDCLASH_PREVIEW_DATABASE_URL with the restricted connection URL to the Preview environment only. Optionally set MINDCLASH_PREVIEW_DATABASE_SCHEMA=mindclash_preview. Use a separate preview secret key and configure preview allowed hosts/CSRF origins. Redeploy the refactor branch. Production environment variables must stay unchanged.

This is role/schema isolation, not a separate physical database. Compute, storage and connection resources are shared. Production releases remain gated on successful preview validation.
