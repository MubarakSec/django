# Django Starter

A clean Django **6.1.3** project on Python **3.14**, ready to learn in.

## Start the server

```bash
cd ~/university/django
source .venv/bin/activate
python manage.py runserver
```

Then open:

- App: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

**Admin login:** `admin` / `admin12345` (local dev only — change it later)

## Sentinel Grand Hotel

The hotel frontend lives in `sentinel-grand-hotel-complete/` and is served by Django at `/hotel/`.

- Public landing page: `/hotel/`
- Hotel admin dashboard: `/hotel/dashboard.html`
- Operations hub: `/hotel/operations-hub.html`
- Staff Leave Management (shared login, inside the hotel sidebar under HR): `/hotel/leave/manage_department/`
- JSON API under `/hotel/api/` (login required) backs booking, payment, check-in/out, POS, inventory, guest services, and reports

### Phase 1 security requirements

[Download the submission ZIP](docs/security-requirements/Sentinel-Grand-Phase-1.zip?raw=true) or [read the Arabic report](docs/security-requirements/Security-Requirements.pdf).
The ZIP contains the full report, [four individual PDFs](docs/security-requirements/Parts/), and [editable EdrawMax models](docs/security-requirements/EdrawMax/).
The [Arabic discussion guide](docs/security-requirements/Discussion-Guide.md) is separate from the submission.

## What works today

- **Login / logout** with real Django user accounts (`/login/`, `/logout/`)
- Pages are protected with `@login_required`; you are redirected to the login page with a `next` back-link
- **Department management**: list `/manage_department/`, add `/add_department/`, edit `/edit_department/<id>/`, delete `POST /delete_department/<id>/`
- **Designation management**: list `/manage_designation/`, add `/add_designation/`, edit `/edit_designation/<id>/`, delete `POST /delete_designation/<id>/`
- **Leave type management**: list `/manage_leave_type/`, add `/add_leave_type/`, edit `/edit_leave_type/<id>/`, delete `POST /delete_leave_type/<id>/`
- **Employee management**: list `/manage_employee/`, add `/add_employee/`, edit `/edit_employee/<id>/`, delete `POST /delete_employee/<id>/`
- **Leave workflow**:
  - apply: `/apply_leave/`
  - lists: `/all_leave/`, `/pending_leave/`, `/approve_leave/`, `/not_approve_leave/`
  - status: `/leave_status/`
  - details + approve / not approve: `/leave_details/<id>/`
- **User management**: list `/manage_user/`, add `/add_user/`, edit `/edit_user/<id>/`, delete `POST /delete_user/<id>/` (Admin vs Staff, active/inactive)
- **My account**: update profile `/update/`, change password `/update_password/`
- **Reports** `/reports/`: live pie chart of leaves by status, plus leaves by type and per-department tables
- Dashboard shows live counts, and the nav bell shows pending leave applications
- Every model is registered in the admin (`/admin/`)
- 26 automated tests (`python manage.py test`)

## Project layout

```
django/
├── .venv/                    # virtual environment (Django lives here)
├── manage.py                 # command-line entry point
├── db.sqlite3                # SQLite database (already migrated)
├── requirements.txt
├── leave_management/         # project config
│   ├── settings.py           # all settings
│   ├── urls.py               # root URL router
│   ├── wsgi.py / asgi.py
├── core/                     # your first app
│   ├── views.py              # home page view
│   ├── urls.py               # app URLs
│   ├── models.py             # database models go here
│   └── admin.py              # register models for the admin
├── templates/                # HTML templates
│   └── home.html
└── static/                   # CSS, JS, images
```

## The loop you'll repeat

1. Write a **model** in `core/models.py`
2. Run `python manage.py makemigrations` then `python manage.py migrate`
3. Register it in `core/admin.py` to see it in `/admin/`
4. Write a **view** in `core/views.py`
5. Add a **URL** in `core/urls.py`
6. Write a **template** in `templates/`

## Environment variables

Settings read these from the environment (defaults are fine for local dev):

| Variable | Default | Purpose |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | insecure dev key | Signing key — set a real one outside dev |
| `DJANGO_DEBUG` | `1` | Set to `0` to turn debug off |

## Useful commands

| Command | What it does |
| --- | --- |
| `python manage.py runserver` | Start the dev server |
| `python manage.py makemigrations` | Create migration files from model changes |
| `python manage.py migrate` | Apply migrations to the database |
| `python manage.py createsuperuser` | Create another admin user |
| `python manage.py shell` | Interactive Python shell with Django loaded |
| `python manage.py startapp <name>` | Create a new app |
| `python manage.py check` | Look for configuration problems |
| `python manage.py test` | Run tests |

## Next step

Do the official tutorial — it matches this exact setup:

<https://docs.djangoproject.com/en/6.1/intro/tutorial01/>

> Note: after activating the venv, plain `python` and `pip` point to the
> project environment. If you skip activation, use `.venv/bin/python`.
