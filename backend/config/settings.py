import os
from pathlib import Path

import dj_database_url
from dotenv import load_dotenv
from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

def flag(name, default="0"):
    return os.getenv(name, default).lower() in {"1", "true", "yes"}

def items(name, default=""):
    return [x.strip() for x in os.getenv(name, default).split(",") if x.strip()]

DEBUG = flag("DJANGO_DEBUG")
SECRET_KEY = os.getenv("DJANGO_SECRET_KEY", "")
if DEBUG and not SECRET_KEY:
    SECRET_KEY = "unsafe-local-development-only"
if not DEBUG and (len(SECRET_KEY) < 40 or SECRET_KEY == "replace-with-a-long-random-secret"):
    raise ImproperlyConfigured("Set a strong DJANGO_SECRET_KEY in production.")

ALLOWED_HOSTS = items("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")
INSTALLED_APPS = [
    "django.contrib.admin", "django.contrib.auth", "django.contrib.contenttypes",
    "django.contrib.sessions", "django.contrib.messages", "django.contrib.staticfiles",
    "corsheaders", "rest_framework", "registrations",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]
ROOT_URLCONF = "config.urls"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [], "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]
WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"
# Preview deployments must use independent credentials, never production data.
DATABASE_URL = os.getenv("DATABASE_URL", "")
IS_PREVIEW = os.getenv("VERCEL_ENV") == "preview"
if IS_PREVIEW:
    from urllib.parse import urlsplit, unquote
    DATABASE_URL = os.getenv("MINDCLASH_PREVIEW_DATABASE_URL", "")
    if not DATABASE_URL or DATABASE_URL == os.getenv("DATABASE_URL"):
        raise ImproperlyConfigured("Preview requires independent database credentials.")
    try:
        parsed = urlsplit(DATABASE_URL)
        username = unquote(parsed.username or "")
        hostname = parsed.hostname or ""
        port = parsed.port
    except ValueError as error:
        raise ImproperlyConfigured("Invalid preview database URL.") from error
    # The shared free-tier project is allowed only through the isolated role.
    if not (
        parsed.scheme in ("postgresql", "postgres")
        and username == "mindclash_preview_app.wctxbcckujwrkexxetaj"
        and hostname.endswith(".pooler.supabase.com")
        and port == 5432
        and parsed.path == "/postgres"
        and parsed.password
        and not parsed.query
        and not parsed.fragment
    ):
        raise ImproperlyConfigured("Preview requires the restricted mindclash_preview_app session-pooler credentials.")
    if os.getenv("MINDCLASH_PREVIEW_DATABASE_SCHEMA", "mindclash_preview") != "mindclash_preview":
        raise ImproperlyConfigured("Preview must use mindclash_preview schema.")
DATABASES = {"default": dj_database_url.parse(
    DATABASE_URL or f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    conn_max_age=0 if os.getenv("VERCEL") else (60 if DATABASE_URL else 0),
)}
if DATABASES["default"]["ENGINE"] == "django.db.backends.postgresql":
    import re
    schema = "mindclash_preview" if IS_PREVIEW else os.getenv("DATABASE_SCHEMA", "")
    options = DATABASES["default"].setdefault("OPTIONS", {})
    options.setdefault("sslmode", "require")
    if schema:
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", schema):
            raise ImproperlyConfigured("Invalid DATABASE_SCHEMA.")
        if not IS_PREVIEW:
            options["options"] = f"-c search_path={schema}"
if IS_PREVIEW and DATABASES["default"]["ENGINE"] != "django.db.backends.postgresql":
    raise ImproperlyConfigured("Preview requires PostgreSQL.")
if not DEBUG and DATABASES["default"]["ENGINE"] == "django.db.backends.sqlite3":
    raise ImproperlyConfigured("Set DATABASE_URL to persistent PostgreSQL in production.")
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]
LANGUAGE_CODE = "en-us"
TIME_ZONE = "Asia/Hebron"
USE_I18N = True
USE_TZ = True
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage"},
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
CORS_ALLOWED_ORIGINS = items("CORS_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173" if DEBUG else "")
CORS_URLS_REGEX = r"^/api/"
CSRF_TRUSTED_ORIGINS = items("CSRF_TRUSTED_ORIGINS")
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 3600 if not DEBUG else 0
SECURE_CONTENT_TYPE_NOSNIFF = True
if flag("TRUST_PROXY") or os.getenv("VERCEL") == "1":
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
DATA_UPLOAD_MAX_MEMORY_SIZE = 64 * 1024
REGISTRATION_OPEN = flag("REGISTRATION_OPEN", "1")
# MINDCLASH has four seats; three-person teams are provisional.
MIN_TEAM_SIZE = 3
MAX_TEAM_SIZE = TARGET_TEAM_SIZE = 4
REST_FRAMEWORK = {
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.IsAuthenticated"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    "DEFAULT_THROTTLE_RATES": {"registration": os.getenv("REGISTRATION_RATE", "10/hour")},
    "NUM_PROXIES": int(os.getenv("NUM_PROXIES", "0")),
}
