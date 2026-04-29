# PythonAnywhere Deployment Guide

This project is prepared for deployment to PythonAnywhere using your username:

- `2400090250`

## 1. Clone the repository

Open a Bash console on PythonAnywhere and run:

```bash
git clone https://github.com/ArsiyaTasleem90250/PFSD-PROJECT.git
cd PFSD-PROJECT
```

## 2. Create a virtualenv and install packages

Choose the same Python version as your web app. If your account supports it, Python `3.13` is a good match for this project.

```bash
mkvirtualenv --python=/usr/bin/python3.13 pfsd-project-venv
workon pfsd-project-venv
pip install -r requirements.txt
```

## 3. Create the environment file

Create a `.env` file in `/home/2400090250/PFSD-PROJECT/.env` using `.env.example` as the template.

Recommended PythonAnywhere `.env` values:

```env
DJANGO_SECRET_KEY=replace-with-a-secure-secret-key
DJANGO_DEBUG=False
PYTHONANYWHERE_USERNAME=2400090250
DJANGO_ALLOWED_HOSTS=2400090250.pythonanywhere.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://2400090250.pythonanywhere.com
DJANGO_DATABASE_ENGINE=sqlite3
DJANGO_SQLITE_PATH=/home/2400090250/.election_monitoring_system/monitoring.sqlite3
```

## 4. Create the web app

According to PythonAnywhere's Django deployment guide, create a **Manual Configuration** web app, not the quick-start Django option:

- Domain: `2400090250.pythonanywhere.com`
- Python version: the same version used for your virtualenv
- Virtualenv: `/home/2400090250/.virtualenvs/pfsd-project-venv`
- Source code: `/home/2400090250/PFSD-PROJECT/election_system`
- Working directory: `/home/2400090250/PFSD-PROJECT/election_system`

Official guide:

- [Deploying an existing Django project on PythonAnywhere](https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/)

## 5. Update the PythonAnywhere WSGI file

PythonAnywhere uses the WSGI file from the **Web** tab, not the Django project's own `wsgi.py`.

Use `pythonanywhere_wsgi.py.example` in this repository as the template, and update the web app WSGI file so it points to:

- project path: `/home/2400090250/PFSD-PROJECT/election_system`
- settings module: `election_system.settings`

## 6. Run migrations and collect static files

In the Bash console:

```bash
cd ~/PFSD-PROJECT/election_system
python manage.py migrate
python manage.py collectstatic --noinput
```

## 7. Configure static files

PythonAnywhere's static files help says Django deployments need:

- `STATIC_ROOT` set in `settings.py`
- `collectstatic` run
- a static files mapping on the **Web** tab

Create this mapping:

- URL: `/static/`
- Directory: `/home/2400090250/PFSD-PROJECT/election_system/staticfiles`

Official help:

- [Django static files on PythonAnywhere](https://help.pythonanywhere.com/pages/DjangoStaticFiles)

## 8. Reload the web app

After saving the WSGI file and static mapping, click **Reload** on the Web tab.

## Notes

- This project now defaults to `sqlite3` on Linux/PythonAnywhere and `postgresql` on local Windows, unless you override it with environment variables.
- If you later move to a paid PythonAnywhere plan with PostgreSQL, you can switch `DJANGO_DATABASE_ENGINE` back to `postgresql` and set the PostgreSQL variables in `.env`.
