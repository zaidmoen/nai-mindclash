# MINDCLASH — SOLID architecture refactor

Branch: `refactor/solid-architecture`. Baseline: `4df53e1c2b4ed0ddcdad7354dacc5eba2db57646`.
This is an unmerged refactor, not a production release. Existing routes, JSON fields, registration models, prior migration history, registration references, student uniqueness, payment records, staff permissions and visual identity are retained. The audit feature adds one independent table and its operator-name field via migrations 0003 and 0004; no existing registration or payment table is altered. No new dependency is required.

## System context

```mermaid
flowchart TD
  UI[React registration and i18n] --> Hook[useRegistration]
  Hook --> Validation[Pure draft validation]
  Hook --> Gateway[RegistrationGateway]
  Gateway --> API[Django REST adapter]
  API --> Serializer[Input serializer]
  Serializer --> Rules[Domain policies]
  Serializer --> Register[Registration service]
  Admin[Django staff organizer dashboard] --> Input[Command input adapter]
  Input --> Commands[Organizer command dispatcher]
  Commands --> Roster[Roster service]
  Commands --> Payments[Payment service]
  Admin --> Queries[Read-only selectors and dashboard]
  Admin --> Export[CSV presenter]
  Register --> ORM[Django ORM]
  Roster --> ORM
  Payments --> ORM
  Queries --> ORM
  ORM --> DB[(Supabase PostgreSQL)]
```

## Boundaries and SOLID

| Principle | Application |
|---|---|
| SRP | Domain validation, persistence, assignment, payments, read queries, CSV, receipt presentation and HTTP adapters are separate modules. React components render; the hook coordinates state; the gateway owns transport. |
| OCP | Organizer commands are registered with a permission and a handler rather than added to a large request-handler branch. New commands still require explicit authorization and tests. |
| LSP | Implementations of RegistrationGateway must preserve the configuration and submission contracts; the hook can receive a fake gateway. There is no forced inheritance hierarchy. |
| ISP | The gateway has two operations. Organizer permissions and command input are narrow typed contracts. Components receive their required props. |
| DIP | The hook depends on the gateway interface; API serializers delegate to framework-independent rules and application services. The domain does not import Django or DRF. Persistence intentionally uses Django ORM rather than an unnecessary generic repository. |

## Runtime invariants

- A registration contains one, three or four people; a competing team needs four.
- The leader is included in the total. A student ID stays globally unique.
- A registration is saved atomically. Moving an individual preserves their member record, fee timestamp, cashier and original registration reference.
- Organizer commands check permissions before mutation. All affected team rows are locked in primary-key order inside one transaction.
- Payment confirmation is idempotent: an already confirmed fee keeps its original timestamp and cashier.
- Public API does not expose a student listing or credentials; admin routes still require staff permissions and CSRF.
- Database constraints on existing tables and prior migration files are unchanged. Audit logging adds its own independent table and indexes.

## Source layout

```
backend/registrations/
  domain.py
  models.py
  serializers.py
  presenters.py
  views.py
  admin_input.py
  admin.py
  queries.py
  exports.py
  services/
    registration.py
    organizer.py
    roster.py
    payments.py
frontend/src/features/registration/
  types.ts
  validation.ts
  api.ts
  useRegistration.ts
  components/
```

## Verification and release gates (not executed)

1. Run only against the isolated test settings: from backend, `python manage.py test registrations --settings=config.test_settings`. This overrides a local production DATABASE_URL and uses in-memory SQLite. SQLite does not verify PostgreSQL row-lock semantics; do separate concurrency tests against a disposable PostgreSQL database.
2. In frontend, run `npm ci` and `npm run build` when authorized. Test both languages, switching among 1/3/4 members, retained draft values, validation errors, receipt and reconnect behavior.
3. Test API contracts, permission boundaries, duplicate IDs, four-person approval, payment and assignment, CSV and dashboard against a separate staging database. Do not run tests against production.
4. Preview is fail-closed: set a separate sensitive `MINDCLASH_PREVIEW_DATABASE_URL` and optionally `MINDCLASH_PREVIEW_DATABASE_SCHEMA` on Preview only. The current production project ref is explicitly rejected. A preview without an independent database deliberately fails startup. Use separate preview secret, allowed host and CSRF origins; initialize its schema separately. Do not copy real student records.
5. Before any future production merge, check main has not diverged, review schema diff, back up production, verify deployment readiness, and plan rollback to the previous Vercel deployment. The branch is not a zero-downtime guarantee.


## Audit trail

Every successful organizer command records a timestamp, actor username and user ID (when supplied by the HTTP adapter), action, channel, internal team/member IDs, and before/after snapshots of roster membership, status and payment state. Repeated idempotent operations are explicitly marked unchanged. Native Django admin status changes, bulk status actions, registration deletions and CSV export requests are covered. CSV events store only the registration count, not query text or file contents. Names, student IDs, contact details, passwords and request bodies are excluded from snapshots.

Audit inserts for mutations run inside the same transaction as the operation. Failed validation/permission checks and rolled-back operations do not produce success events. The admin audit browser requires `registrations.view_auditevent` and disallows addition, editing and deletion even for superusers through Django Admin. This is application-level append-only history, not a tamper-proof database ledger: privileged SQL, shell scripts, or direct ORM mutations can bypass it. Authentication attempts and failed commands are outside this audit scope. Existing operations are not retroactively reconstructed.

### Deployment gate (not executed)

- The migration is additive: `registrations/0003_audit_event.py` creates only the audit table and indexes. No changes to existing registrations or payments.
- Before preview use, migrate the isolated preview database. Before any future production deployment, take a backup and apply the migration to the intended production database **before** routing traffic to the new code. The previous application can continue using existing tables.
- Use `python manage.py migrate registrations 0004_audit_operator_name --plan` to inspect the plan after verifying the environment, then `python manage.py migrate registrations 0004_audit_operator_name` only with explicit approval.
- Audit log URL after migration and deployment: `/admin/registrations/auditevent/`. Staff must receive the dedicated view permission; superusers have it automatically.
- Do not reverse the migration as part of a code rollback because that would destroy the accumulated audit history. Retain the table and roll back application code only.
- Tests and build remain unexecuted. Use the isolated test settings described above.


### Shared administrator account

A fresh self-reported organizer name is required on each audited operation, including CSV export and native Django registration actions. The custom dashboard uses a dialog, with a server-rendered confirmation fallback. A missing or invalid name does not execute the requested operation. The logged `actor` and `actor_id` still identify the authenticated shared account; `operator_name` records the claimed human name independently. New payment confirmations use the claimed name in `paid_by`; past payment values remain untouched. Migration 0004 only adds the audit field and index. Existing audit rows display an unknown organizer rather than fabricated names. A typed name is not a verified identity and can be impersonated; separate individual accounts remain the reliable long-term solution.
