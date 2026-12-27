# Job Application Tracker API

A REST API built with **Django REST Framework** to track every job you apply for: move applications through a status workflow, keep contacts and follow-up reminders, import or export your data as CSV, and see statistics on how your search is going.

Each user only ever sees their own data.

---

## Features

- **JWT authentication**: register, log in, refresh tokens (SimpleJWT)
- **Per-user data isolation**: users can only access their own companies, applications, contacts and reminders
- **Status workflow**: only sensible transitions are allowed (for example, Wishlist cannot jump straight to Offer)
- **Automatic status history**: every status change is recorded in `StatusHistory`
- **Filtering, search, ordering and pagination** on applications
- **Statistics endpoint**: applications per status, response rate, average days to hear back
- **Contacts** linked to companies
- **Follow-up reminders**: created automatically when you mark an application as Applied, plus a `send_reminders` management command that lists what is due
- **CSV export and import** with Pandas, including row-level validation and duplicate skipping
- **Automated tests** covering the transition rules and data privacy

## Tech stack

- Python 3.13.3
- Django
- Django REST Framework
- djangorestframework-simplejwt
- django-filter
- Pandas
- python-decouple
- SQLite (development)

---

## Getting started

### 1. Clone and create a virtual environment

```powershell
git clone https://github.com/Meghapanchal911/Job-tracker.git
cd Job-tracker
python -m venv venv
.\venv\Scripts\Activate.ps1
```

On macOS or Linux, activate with `source venv/bin/activate` instead.

### 2. Install dependencies

```powershell
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy the example file and edit it:

```powershell
Copy-Item .env.example .env
```

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key. Generate a new one (see below). |
| `DEBUG` | `True` for development, `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hosts, e.g. `127.0.0.1,localhost` |

Generate a secret key:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 4. Set up the database and run the server

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

The API is now available at `http://127.0.0.1:8000/api/`.

---

## Authentication

The API uses JWT. Register, log in, then send the **access** token with every request:

```
Authorization: Bearer <access_token>
```

Access tokens expire after 5 minutes (SimpleJWT default). Use the refresh endpoint to get a new one.

```http
POST /api/auth/register/
{ "username": "megha", "email": "megha@example.com", "password": "a-strong-password" }

POST /api/auth/login/
{ "username": "megha", "password": "a-strong-password" }
```

The login response contains `access` and `refresh` tokens.

---

## API endpoints

All endpoints except `register`, `login` and `refresh` require authentication.

### Auth

| Method | URL | Description |
|---|---|---|
| POST | `/api/auth/register/` | Create an account |
| POST | `/api/auth/login/` | Get access and refresh tokens |
| POST | `/api/auth/refresh/` | Get a new access token |
| GET | `/api/auth/me/` | Current user |

### Companies, applications, contacts, reminders

| Method | URL | Description |
|---|---|---|
| GET, POST | `/api/companies/` | List or create companies |
| GET, PUT, PATCH, DELETE | `/api/companies/{id}/` | Retrieve, update or delete a company |
| GET, POST | `/api/applications/` | List or create applications |
| GET, PUT, PATCH, DELETE | `/api/applications/{id}/` | Retrieve, update or delete an application (includes `history`) |
| GET | `/api/applications/stats/` | Statistics |
| GET | `/api/applications/export/` | Download applications as CSV |
| POST | `/api/applications/import/` | Upload a CSV (form-data, field name `file`) |
| GET, POST | `/api/contacts/` | List or create contacts |
| GET, POST | `/api/reminders/` | List or create reminders |

Detail routes (`/{id}/`) are available for contacts and reminders too.

### Filtering, search, ordering and pagination

Available on `GET /api/applications/` (and `export`, which reuses the filters):

| Query parameter | Example | Description |
|---|---|---|
| `status` | `?status=applied` | Exact status |
| `company` | `?company=2` | Company id |
| `applied_after` | `?applied_after=2026-12-01` | Applied on or after a date |
| `applied_before` | `?applied_before=2026-12-31` | Applied on or before a date |
| `salary_min_gte` | `?salary_min_gte=60000` | Minimum salary at least this value |
| `search` | `?search=analyst` | Searches role, company name and notes |
| `ordering` | `?ordering=-applied_date` | Sort by `applied_date`, `created_at` or `salary_min` (prefix `-` for descending) |
| `page` | `?page=2` | Page number (10 per page) |

Parameters can be combined: `?status=applied&search=google&ordering=-created_at`.

Reminders can be filtered with `?done=false` and `?application=<id>`.

List responses are paginated:

```json
{ "count": 12, "next": "http://127.0.0.1:8000/api/applications/?page=2", "previous": null, "results": [] }
```

### Example: stats response

```json
{
  "total": 7,
  "by_status": { "applied": 3, "rejected": 1, "screening": 2, "wishlist": 1 },
  "response_rate": 50.0,
  "avg_days_to_response": 16.0
}
```

- **Applied** means any application whose status is not `wishlist`.
- **Response** means the application has ever moved to `screening`, `interview`, `offer` or `rejected`. This is read from the status history, so an application that was later withdrawn still counts as a response. Withdrawing yourself is not a response.
- **Response rate** is responses divided by applied, times 100.
- **Average days to response** is the gap between `applied_date` and the date of the first response, averaged over applications that have both.

---

## Status workflow

```
Wishlist -> Applied -> Screening -> Interview -> Offer
```

Allowed transitions:

| From | Can move to |
|---|---|
| Wishlist | Applied, Withdrawn |
| Applied | Screening, Rejected, Withdrawn |
| Screening | Interview, Rejected, Withdrawn |
| Interview | Offer, Rejected, Withdrawn |
| Offer | Withdrawn |
| Rejected | (final) |
| Withdrawn | (final) |

An invalid move returns `400`:

```json
{ "status": ["Cannot move from wishlist to offer."] }
```

Every successful change is saved automatically as a `StatusHistory` row (old status, new status, timestamp). New applications get a first history entry, and the history is included in the application response.

The rules live in a single dictionary in `tracker/transitions.py`, so they are easy to read and change.

---

## Reminders

- Moving an application to **Applied** automatically creates a reminder due 7 days later.
- List what is due (today or earlier, not done) from the command line:

```powershell
python manage.py send_reminders
```

The command currently prints the reminders. It can be scheduled with Windows Task Scheduler or cron, and extended to send emails.

## CSV import and export

**Export**: `GET /api/applications/export/` returns `applications.csv` with the columns `id, company, role, status, job_url, salary_min, salary_max, source, applied_date, notes`. Filters from the query string apply.

**Import**: `POST /api/applications/import/` with a form-data field named `file`.

- `company` and `role` are required for each row. `status` defaults to `wishlist` if empty.
- Empty cells are handled safely, and companies are matched by name per user (created if missing).
- Invalid rows are skipped and reported with their line number; valid rows are still imported.
- Rows that already exist (same company, role and applied date) are skipped, so importing the same file twice does not create duplicates.

Example response:

```json
{
  "created": 6,
  "skipped": 1,
  "errors": [
    { "row": 3, "error": "invalid status 'banana'" },
    { "row": 5, "error": "company and role are required" }
  ]
}
```

---

## Design decisions

- **Privacy by queryset.** Each ViewSet filters its queryset to the logged-in user (`Contact` and `Reminder` go through their company or application). Another user's record returns `404`, not `403`, so its existence is not revealed.
- **Ownership is set on the server.** `user` is never accepted from the request. It is taken from the token.
- **Related objects are validated.** Serializers check that a referenced company or application belongs to the requester, so nobody can attach data to someone else's records.
- **Transition rules in one place.** `tracker/transitions.py` holds the rules, and the serializer enforces them.
- **History is written in the view.** `perform_create` and `perform_update` record history only when the status actually changes.
- **Response rate uses history, not current status.** This keeps the number correct after a later withdrawal.
- **Imports do not create automatic reminders.** A bulk import of old data should not generate a flood of follow-ups.
- **Session login is enabled for the browsable API only.** It is a convenience for testing in the browser. JWT is the real authentication method.

## Running tests

```powershell
python manage.py test
```

The tests cover blocked and valid status transitions (including history creation) and make sure one user cannot read another user's applications.

---

## Project structure

```
config/                  Project settings and root URLs
accounts/                Custom user model, registration, JWT and /me/
tracker/
  models.py              Company, Application, StatusHistory, Contact, Reminder
  serializers.py         Validation, including ownership checks
  views.py               ViewSets, stats, CSV import and export
  transitions.py         Allowed status transitions
  filters.py             Date and salary filters
  management/commands/   send_reminders
  tests.py               Automated tests
```

## Known limitations

- Stats are calculated in Python for each request, which is fine for a personal tracker but would need query optimisation for large datasets.
- `send_reminders` prints to the console and does not send emails yet.
- SQLite is used for development. Use PostgreSQL for production.

## Future work

- Resume upload with file storage (S3 via django-storages)
- Swagger/OpenAPI documentation (drf-spectacular)
- Celery and Redis for scheduled reminders and weekly email summaries
- React dashboard with a board view (a column per status)
- Deployment

---

Built as a portfolio project to practise REST API design with Django REST Framework.
