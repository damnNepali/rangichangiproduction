import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Read KEY=value lines from a .env file next to manage.py (copy .env.example to .env).
_env_file = BASE_DIR / ".env"
if _env_file.exists():
    for _line in _env_file.read_text().splitlines():
        _line = _line.strip()
        if _line and not _line.startswith("#") and "=" in _line:
            _k, _v = _line.split("=", 1)
            os.environ.setdefault(_k.strip(), _v.strip().strip('"').strip("'"))


def env(key, default=""):
    return os.environ.get(key, default)


DEBUG = env("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-only-change-me-before-going-live")
if not DEBUG and SECRET_KEY.startswith("dev-only"):
    raise RuntimeError("Set DJANGO_SECRET_KEY in .env before running with DJANGO_DEBUG=0")

SITE_DOMAIN = env("SITE_DOMAIN", "rangichangi.com.np")
ALLOWED_HOSTS = env("DJANGO_ALLOWED_HOSTS", f"localhost,127.0.0.1,{SITE_DOMAIN},www.{SITE_DOMAIN}").split(",")
CSRF_TRUSTED_ORIGINS = [f"https://{SITE_DOMAIN}", f"https://www.{SITE_DOMAIN}"]

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "studio",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",  # serves CSS/JS/images itself, so cPanel needs no extra setup
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
        "studio.context.studio",
    ]},
}]

# Database. Default: SQLite (one file, db.sqlite3, nothing to set up; fine for one studio).
# DB_ENGINE=mysql  -> MySQL/MariaDB from cPanel "MySQL Databases" (uses PyMySQL, no compiling needed)
# DB_ENGINE=postgres -> PostgreSQL on a VPS
DB_ENGINE = env("DB_ENGINE", "postgres" if env("DB_NAME") and not env("DB_ENGINE") else "sqlite")
if DB_ENGINE == "mysql":
    import pymysql
    pymysql.version_info = (2, 2, 7, "final", 0)  # Django checks the MySQLdb version number
    pymysql.install_as_MySQLdb()
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.mysql", "NAME": env("DB_NAME"), "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"), "HOST": env("DB_HOST", "localhost"), "PORT": env("DB_PORT", "3306"),
        "OPTIONS": {"charset": "utf8mb4", "init_command": "SET sql_mode='STRICT_TRANS_TABLES'"},
    }}
elif DB_ENGINE == "postgres":
    DATABASES = {"default": {
        "ENGINE": "django.db.backends.postgresql", "NAME": env("DB_NAME"), "USER": env("DB_USER"),
        "PASSWORD": env("DB_PASSWORD"), "HOST": env("DB_HOST", "localhost"), "PORT": env("DB_PORT", "5432"),
        "CONN_MAX_AGE": 60,
    }}
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": env("SQLITE_PATH", str(BASE_DIR / "db.sqlite3"))}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]

LANGUAGE_CODE = "en"
TIME_ZONE = "Asia/Kathmandu"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = env("STATIC_ROOT", str(BASE_DIR / "staticfiles"))
MEDIA_URL = "/media/"
MEDIA_ROOT = env("MEDIA_ROOT", str(BASE_DIR / "media"))  # on cPanel: /home/USER/public_html/media
SERVE_MEDIA = env("SERVE_MEDIA", "0") == "1"  # let Django serve uploads if the web server does not
DATA_UPLOAD_MAX_MEMORY_SIZE = 30 * 1024 * 1024
FILE_UPLOAD_MAX_MEMORY_SIZE = 10 * 1024 * 1024
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage" if DEBUG
                    else "whitenoise.storage.CompressedStaticFilesStorage"},
}

LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "overview"
LOGOUT_REDIRECT_URL = "home"

# Email: booking alerts to the studio, confirmations to clients.
# With no EMAIL_HOST set, emails are printed in the terminal instead of sent.
if env("EMAIL_HOST"):
    EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    EMAIL_HOST = env("EMAIL_HOST")
    EMAIL_PORT = int(env("EMAIL_PORT", "587"))
    EMAIL_HOST_USER = env("EMAIL_HOST_USER")
    EMAIL_HOST_PASSWORD = env("EMAIL_HOST_PASSWORD")
    EMAIL_USE_SSL = env("EMAIL_USE_SSL", "0") == "1"   # port 465 (cPanel mail)
    EMAIL_USE_TLS = not EMAIL_USE_SSL and env("EMAIL_USE_TLS", "1") == "1"  # port 587
else:
    EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", f"RangiChangi Production <no-reply@{SITE_DOMAIN}>")
SERVER_EMAIL = DEFAULT_FROM_EMAIL
ADMINS = [("Studio", env("STUDIO_EMAIL"))] if env("STUDIO_EMAIL") else []

# Security for the live site (HTTPS only).
if not DEBUG:
    if env("BEHIND_PROXY", "0") == "1":  # VPS with Nginx in front; not for cPanel
        SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env("SECURE_SSL_REDIRECT", "1") == "1"
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_HSTS_SECONDS = 60 * 60 * 24 * 30
    SECURE_HSTS_INCLUDE_SUBDOMAINS = False
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_REFERRER_POLICY = "strict-origin-when-cross-origin"
    SESSION_COOKIE_AGE = 60 * 60 * 24 * 14

LOGGING = {
    "version": 1, "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"},
                 "mail_admins": {"class": "django.utils.log.AdminEmailHandler", "level": "ERROR"}},
    "loggers": {"django": {"handlers": ["console", "mail_admins"], "level": "WARNING"}},
}

# Printed on the website and on every bill.
STUDIO = {
    "name": "RangiChangi Production",
    "address": "Ramshahpath, Putalisadak, Kathmandu",
    "phone": "9700671603",
    "whatsapp": "9779700671603",
    "instagram": "rangichangiproduction",
    "site": SITE_DOMAIN,
    "email": env("STUDIO_EMAIL"),  # booking alerts go here
    "pan": env("STUDIO_PAN"),      # shown on bills when filled in
    "bill_terms": "Advance is non-refundable. Balance is due on the day of the event.",
}

# The sample online invitation linked from the homepage (its web address, e.g. aarav-weds-sita).
INVITE_SAMPLE_SLUG = env("INVITE_SAMPLE_SLUG", "aarav-weds-sita")

# How many confirmed events one date can hold before the website shows it as booked.
MAX_EVENTS_PER_DAY = int(env("MAX_EVENTS_PER_DAY", "1"))

# Lines added to every new quotation. You can edit or remove them on each quotation.
# (description, quantity, rate in Rs, complimentary)
QUOTE_DEFAULT_ITEMS = [
    ("Karizma album", 1, 7000, False),
    ("Drone shots", 1, 0, True),
]
