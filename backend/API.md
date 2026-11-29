# NAI MINDCLASH API v1

Base URL for local development: http://127.0.0.1:8000/api/v1/

| Method | Path | Purpose |
|---|---|---|
| GET | /health/ | Process liveness |
| GET | /registration/config/ | Open/closed flag and team size limits |
| POST | /registrations/ | Register an entire team |

Public endpoints require no login. No public list or lookup of student records exists.

## Registration payload

Content-Type: application/json

```json
{
  "team_name": "Example Team",
  "team_size": 4,
  "leader": {
    "full_name": "Example Leader",
    "student_id": "10000001",
    "major": "Computer Science",
    "academic_year": 3,
    "whatsapp": "+970590000001",
    "email": "leader@example.com"
  },
  "members": [
    {
      "full_name": "Example Member A",
      "student_id": "10000002",
      "major": "Artificial Intelligence",
      "whatsapp": "+970590000002"
    },
    {
      "full_name": "Example Member B",
      "student_id": "10000003",
      "major": "Computer Engineering",
      "whatsapp": "+970590000003"
    },
    {
      "full_name": "Example Member C",
      "student_id": "10000004",
      "major": "Mathematics",
      "whatsapp": "+970590000004"
    }
  ],
  "consent": true,
  "information_accurate": true
}
```

team_size includes the leader and must be **3 or 4**. `members` must contain exactly `team_size - 1` entries. The config endpoint returns `min_team_size: 3`, `max_team_size: 4`, and `target_team_size: 4`. Three-person teams are provisional; four are required to compete. Academic year is numeric (1–10); student IDs are strings of 6–12 digits. Majors are free text. Use international WhatsApp format; local 059/056 numbers normalize to +970. Both confirmations are required. Consent text should explicitly say all members agreed to participation and collection/use of their contact details for event organization. Show a separate event privacy notice with organizer contact and retention details.

## Success (201)

```json
{
  "registration_code": "MC-0123456789ABCDEF0123456789ABCDEF",
  "team_name": "Example Team",
  "team_size": 4,
  "status": "pending",
  "message": "Your registration has been received."
}
```

## Errors

- 400: DRF field errors, including nested leader/members arrays; display beside corresponding inputs.
- 403: registration closed.
- 409: duplicate team name or student conflict; show generic detail without identifying another registered student.
- 429: rate limit exceeded; honor Retry-After.
- 5xx / network error: do not claim registration succeeded; advise contacting organizers if uncertain.

Disable submit while pending. Clear form after success. Do not retry automatically after an ambiguous timeout. Do not include real student data in analytics, logs, or browser persistence. No frontend admin credentials. Staff use Django admin separately.

## Provisional registrations
The API accepts 3 or 4 current members including the leader. Send exactly team_size - 1 member objects. Response includes missing_members (0 or 1) and roster_status (complete or needs_member). Organizers fill the fourth seat through /organizers/. Payment status is private and manually verified per student.
