from .base import *  # noqa: F401,F403

DEBUG = True

ALLOWED_HOSTS = ["*"]

# ============================================================================
# DATABASE CONFIGURATION
# ----------------------
# Only ONE backend can be active at a time. The block you uncomment + the one
# that is NOT commented out becomes the live database for this app.
#
#   * MySQL   = current LIVE database (do not touch, this is active now)
#   * SQLite  = commented out (file-based, zero setup, good for quick testing)
#   * Postgres= commented out (robust production-grade server database)
#
# To switch backend:
#   1. Uncomment the "default" block of the backend you want to use.
#   2. Comment out (or delete) the OTHER two "default" blocks.
#   3. Run:  ./venv/bin/python manage.py migrate
#   (Remember each backend stores data separately, so you may need to
#    re-seed / re-run setup_chart_of_accounts after switching.)
# ============================================================================

# ---- OPTION A : SQLite (file-based, no server required) ---------------------
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.sqlite3",
#         "NAME": BASE_DIR / "db.sqlite3",   # stored in project root
#     }
# }

# ---- OPTION B : PostgreSQL (production-grade server database) ---------------
# DATABASES = {
#     "default": {
#         "ENGINE": "django.db.backends.postgresql",
#         "NAME": "ERP",
#         "USER": "ERP",
#         "PASSWORD": "erp",
#         "HOST": "localhost",
#         "PORT": "5432",
#     }
# }

# ---- OPTION C : MySQL (CURRENTLY LIVE - do not edit/remove) -----------------
# Database credentials come from environment variables so the same code runs
# both locally and on PythonAnywhere. Local dev defaults are provided below;
# on PythonAnywhere set DB_* env vars in the Web tab (see production.py too).
import os  # noqa: E402

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.mysql",
        "NAME": os.environ.get("DB_NAME", "ERP"),
        "USER": os.environ.get("DB_USER", "ERP"),
        "PASSWORD": os.environ.get("DB_PASSWORD", "erp"),
        "HOST": os.environ.get("DB_HOST", "localhost"),
        "PORT": os.environ.get("DB_PORT", "3306"),
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci",
        },
    }
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"

SECURE_SSL_REDIRECT = False
SECURE_HSTS_SECONDS = 0
SECURE_HSTS_INCLUDE_SUBDOMAINS = False
SECURE_HSTS_PRELOAD = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
