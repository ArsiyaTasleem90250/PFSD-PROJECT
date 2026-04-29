"""
Django settings for election_system project.
"""

import os
import tempfile
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BASE_DIR.parent
ENV_FILE = PROJECT_ROOT / ".env"

try:
    from dotenv import load_dotenv

    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)
except ImportError:
    pass

PREFERRED_DATA_DIR = (
    Path.home() / "AppData" / "Local" / "ElectionMonitoringSystem"
    if os.name == "nt"
    else Path.home() / ".election_monitoring_system"
)
FALLBACK_DATA_DIR = Path(tempfile.gettempdir()) / "ElectionMonitoringSystem"

configured_data_dir = os.getenv("DJANGO_DATA_DIR")
data_dir_candidates = [Path(configured_data_dir)] if configured_data_dir else [PREFERRED_DATA_DIR, FALLBACK_DATA_DIR]

DATA_DIR = None
for candidate in data_dir_candidates:
    try:
        candidate.mkdir(parents=True, exist_ok=True)
        DATA_DIR = candidate
        break
    except OSError:
        continue

if DATA_DIR is None:
    raise RuntimeError("Unable to initialize a writable data directory for the project.")

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "django-insecure-change-me")

DEBUG = os.getenv("DJANGO_DEBUG", "True" if os.name == "nt" else "False").lower() == "true"

PYTHONANYWHERE_USERNAME = os.getenv("PYTHONANYWHERE_USERNAME", "2400090250")
PYTHONANYWHERE_HOST = f"{PYTHONANYWHERE_USERNAME}.pythonanywhere.com"

ALLOWED_HOSTS = [
    host.strip()
    for host in os.getenv(
        "DJANGO_ALLOWED_HOSTS",
        f"127.0.0.1,localhost,{PYTHONANYWHERE_HOST}",
    ).split(",")
    if host.strip()
]

CSRF_TRUSTED_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "DJANGO_CSRF_TRUSTED_ORIGINS",
        f"http://127.0.0.1:8000,http://localhost:8000,https://{PYTHONANYWHERE_HOST}",
    ).split(",")
    if origin.strip()
]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "election",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "election_system.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "election_system.wsgi.application"

DATABASE_ENGINE = os.getenv(
    "DJANGO_DATABASE_ENGINE",
    "postgresql" if os.name == "nt" else "sqlite3",
).lower()

if DATABASE_ENGINE in {"postgres", "postgresql", "django.db.backends.postgresql"}:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.postgresql",
            "NAME": os.getenv("POSTGRES_DB", "electiondb"),
            "USER": os.getenv("POSTGRES_USER", "postgres"),
            "PASSWORD": os.getenv("POSTGRES_PASSWORD", "2007"),
            "HOST": os.getenv("POSTGRES_HOST", "localhost"),
            "PORT": os.getenv("POSTGRES_PORT", "5433"),
            "CONN_MAX_AGE": int(os.getenv("POSTGRES_CONN_MAX_AGE", "60")),
        }
    }
else:
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": os.getenv("DJANGO_SQLITE_PATH", str(DATA_DIR / "monitoring.sqlite3")),
        }
    }

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = Path(os.getenv("DJANGO_STATIC_ROOT", str(BASE_DIR / "staticfiles")))

MEDIA_URL = "/media/"
MEDIA_ROOT = Path(os.getenv("DJANGO_MEDIA_ROOT", str(DATA_DIR / "media")))

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "dashboard"
LOGOUT_REDIRECT_URL = "home"

AUTH_USER_MODEL = "election.CustomUser"

LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Kolkata"
USE_I18N = True
USE_TZ = True

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
