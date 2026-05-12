# MentorGlow

MentorGlow is a **free** Django-based educational web app for booking consultation sessions, hosting **Jitsi** video meetings, sharing downloadable resources, assignment help, Q&amp;A, quizzes, forums with moderation, in-app notifications, optional **OpenAI** tutoring, and separate **student** vs **admin/teacher** dashboards.

> The repository folder may appear as `mentorflow`; the product name is **MentorGlow**.

## Stack

- **Backend:** Python 3.11+, Django 5, Django REST Framework, SimpleJWT (token endpoints).
- **Frontend:** Server-rendered HTML, Bootstrap 5, vanilla JS (dark/light theme).
- **DB:** SQLite by default; PostgreSQL via `DATABASE_URL`.
- **Async / reminders:** Celery + Redis (optional; tasks run eagerly if no broker).
- **Video:** Jitsi Meet (`JITSI_DOMAIN`, default `meet.jit.si`).

## Quick start (local)

1. Create a virtual environment and install dependencies:

```powershell
cd c:\Users\GABBY\Desktop\mentorflow
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt
```

2. Copy environment template and set a secret key:

```powershell
copy .env.example .env
```

Edit `.env`: set `DJANGO_SECRET_KEY`, and optionally `DATABASE_URL`, `OPENAI_API_KEY`, `CELERY_BROKER_URL`, `WHATSAPP_SUPPORT_NUMBER` (digits only for `wa.me`).

3. Migrate and create an admin user (email is the login username):

```powershell
.\.venv\Scripts\python manage.py migrate
.\.venv\Scripts\python createsuperuser
```

In Django admin, set the user’s **Role** to `admin` or `teacher` as needed.

4. Run the dev server:

```powershell
.\.venv\Scripts\python manage.py runserver
```

Open http://127.0.0.1:8000/ — register a student account, add **availability** under a staff/teacher login, then book as a student.

## API

- **JWT:** `POST /api/token/` and `POST /api/token/refresh/` (DRF SimpleJWT; use JSON body with `email` / `password` as configured for your token view — by default SimpleJWT uses `username`; you may extend the serializer to accept email or pass `username` = email).
- **Read-only JSON:** `GET /api/resources/`, `GET /api/qa/` (public `AllowAny` list/detail).

> Tip: subclass `TokenObtainPairSerializer` to treat `email` as `USERNAME_FIELD` if you want email in the JSON body without a `username` key.

## PostgreSQL

Set in `.env`:

```
DATABASE_URL=postgres://USER:PASSWORD@HOST:5432/mentorglow
```

Install deps (already includes `psycopg2-binary`), then `migrate`.

## Celery & booking reminders

With Redis running and `CELERY_BROKER_URL` / `CELERY_RESULT_BACKEND` set, start a worker:

```powershell
celery -A config worker -l info
```

Schedule `bookings.tasks.send_booking_reminders` via **django-celery-beat** in admin, or call it manually for testing.

If no broker is configured, Celery runs in **eager** mode (good for local demos).

## Deployment notes

- Set `DJANGO_DEBUG=False`, `DJANGO_ALLOWED_HOSTS`, and a strong `DJANGO_SECRET_KEY`.
- Run `python manage.py collectstatic`.
- Serve with **Gunicorn** + **Nginx** (or a PaaS), terminate TLS at the proxy.
- Use PostgreSQL in production; configure `EMAIL_*` for real mail (verification, password reset, booking emails).
- Restrict uploaded file types (already validated by extension); consider antivirus scanning for production.

## Project layout (high level)

- `config/` — settings, URLs, Celery app.
- `accounts/` — custom `User`, profile, email verification tokens, password reset.
- `bookings/` — availability slots, approvals, Jitsi room slug on approval.
- `assignments/` — student uploads + staff replies.
- `resources/` — library categories, downloads, previews.
- `knowledge/` — curated Q&amp;A and bookmarks.
- `forum/` — threads, nested comments, likes, reports, moderation queue.
- `notifications/` — in-app notifications.
- `learning/` — quizzes, notes, planner, certificate placeholder.
- `support/` — simple ticket-style messaging for live support.
- `dashboard/` — landing page, role dashboards, AI chat/feedback stubs.
- `templates/`, `static/` — UI.

## License

Use and modify for your school or organization; add your own license file if you redistribute.
