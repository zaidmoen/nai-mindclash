# NAI MINDCLASH

Team registration platform by Najah AI Society. Django REST Framework backend; frontend is intentionally left for Codex.

## Quick start (Windows PowerShell)

```powershell
cd backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

API: http://127.0.0.1:8000/api/v1/
Organizer dashboard: http://127.0.0.1:8000/admin/

## Frontend integration

Read [API contract](backend/API.md). Use a separate frontend directory. Do not store student records in localStorage or expose organizer APIs. Fetch team limits from the config endpoint. Submit only once, after consent. Display server validation and conflict responses.

## Organizer features

Staff with appropriate Django permissions can review registrations, approve/reject teams and export selected registrations as CSV. Student IDs are unique across teams. All members supply their WhatsApp number. Registration status starts pending; a receipt does not imply acceptance.

## Deployment

Use persistent PostgreSQL via DATABASE_URL, DEBUG=0, a unique random secret key, exact allowed hosts and frontend CORS origins, HTTPS and a restricted admin account. Run migrate and collectstatic before starting gunicorn config.wsgi:application from backend. Do not commit .env or actual student records. Configure edge rate limiting and trusted proxy settings; default DRF throttle uses per-process cache and is not a complete anti-abuse solution. Keep exports restricted and delete personal data when no longer necessary. No automatic WhatsApp messages are sent.

## Tests

```bash
python manage.py test
```
