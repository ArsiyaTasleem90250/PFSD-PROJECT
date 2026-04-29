# PS16 - Election Monitoring and Civic Engagement System

This Django project provides a professional foundation for transparent election monitoring. It supports election updates, citizen issue reporting, observer notes, and an analytics dashboard for administrators and civic stakeholders.

## Roles

- Admin: manages election data.
- Citizen: reports issues and tracks updates.
- Election Observer: monitors election fairness.

## Core Features

- Election update publishing
- Issue reporting with status and priority tracking
- Observer note submission
- Monitoring and analytics dashboard
- Role-based authentication using a custom user model

## Run Locally

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open the app at `http://127.0.0.1:8000/`.

## Deployment

Files added for deployment:

- `requirements.txt`
- `.env.example`
- `pythonanywhere_wsgi.py.example`
- `PYTHONANYWHERE_DEPLOYMENT.md`

PythonAnywhere deployment notes for username `2400090250` are documented in `PYTHONANYWHERE_DEPLOYMENT.md`.
