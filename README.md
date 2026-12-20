# Django Starter

A clean Django **6.1.3** project on Python **3.14**, ready to learn in.
Your `Leave Management.zip` is untouched.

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
