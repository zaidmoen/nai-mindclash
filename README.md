# NAI MINDCLASH

Team registration platform by Najah AI Society, with a React + TypeScript frontend and Django REST Framework backend. Competition teams require **4 people**, but a provisional team of **3** can register and be completed by organizers.

## Frontend (Windows PowerShell)

Start the backend below, then in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://127.0.0.1:5173/. Vite forwards `/api` requests to Django on port 8000. The UI checks registration availability, validates every participant, shows API errors next to fields, and displays a receipt only after the server confirms registration. It does not save participant details in browser storage.

Build for production with `npm run build` inside `frontend`. Serve `frontend/dist` with `/api/v1` reverse-proxied to Django, or set `VITE_API_BASE_URL` at build time to your backend's full HTTPS API base URL and configure that frontend origin in Django CORS settings.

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

Read [API contract](backend/API.md). Frontend source is in `frontend/`. Both frontend and API allow three or four registered members; teams must have four before approval. Do not store student records in localStorage or expose organizer APIs. Fetch availability and team limits from the config endpoint. Submit only once, after consent. Display server validation and conflict responses.

The visual identity is based on the user-supplied `NAI-MINDCLASH.png`; asset origins are documented in `frontend/ASSETS.md`. Before event launch, provide the official organizer contact and retention period for the privacy notice.

## Organizer features

Staff with appropriate Django permissions can review registrations, approve/reject teams and export selected registrations as CSV. Student IDs are unique across teams. All members supply their WhatsApp number. Registration status starts pending; a receipt does not imply acceptance.

## Deployment

Use persistent PostgreSQL via DATABASE_URL, DEBUG=0, a unique random secret key, exact allowed hosts and frontend CORS origins, HTTPS and a restricted admin account. Run migrate and collectstatic before starting gunicorn config.wsgi:application from backend. Do not commit .env or actual student records. Configure edge rate limiting and trusted proxy settings; default DRF throttle uses per-process cache and is not a complete anti-abuse solution. Keep exports restricted and delete personal data when no longer necessary. No automatic WhatsApp messages are sent.

## Tests

```bash
python manage.py test
```

## Event operations
Open http://127.0.0.1:8000/organizers/ and sign in using Django staff credentials. Review teams, search students, complete three-person rosters, approve/reject, confirm fees per student or all currently registered members, undo a mistaken confirmation, and export CSV from Teams. A ready team has 4 members, approval, and 4 fee confirmations. Run migrate after updating. See [Supabase setup](backend/SUPABASE.md).

The organizer workspace is also available at `/manage/`. Its standalone Arabic RTL layout is inspired by NAI-membership-system. Staff authentication and database mutations remain Django server-side. Export uses the active search and filter.

## Deploy on Vercel
The root Services configuration combines the React and Django services into one Vercel deployment. See [single-project deployment](DEPLOY_VERCEL.md).


The `/manage/` organizer dashboard uses the NAI navy/violet identity with Arabic RTL content, genuine registration trends (7/14/30 days), team-size distribution, participant payment statistics, and recent registration/payment activity. Existing staff permissions, CSRF-protected actions, roster completion, CSV exports, and payment confirmation remain enforced. `filter=payments` shows teams with any confirmed participant fee; `filter=paid` shows complete fully paid teams. The dashboard serves all imagery/fonts locally through Django static files. Run `python manage.py collectstatic --noinput` during production deployment.

## Architecture refactor (isolated branch)
See [ARCHITECTURE.md](ARCHITECTURE.md) for application boundaries, SOLID mapping, preview isolation and verification gates. Do not merge this branch before reviewing the gates.
