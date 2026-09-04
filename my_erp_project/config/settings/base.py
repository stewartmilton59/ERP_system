import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent

SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-change-this-in-production",
)

DEBUG = os.environ.get("DJANGO_DEBUG", "False").lower() in ("true", "1", "yes")

ALLOWED_HOSTS: list[str] = ["*"]

INSTALLED_APPS = [
    "jazzmin",
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.humanize",
    "apps.core",
    "apps.authentication",
    "apps.inventory",
    "apps.sales",
    "apps.credits",
    "apps.accounting",
    "apps.analytics",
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

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"
ASGI_APPLICATION = "config.asgi.application"

AUTH_USER_MODEL = "authentication.User"

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

LANGUAGE_CODE = "en-us"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

DB_ENGINE = os.environ.get("DB_ENGINE", "django.db.backends.mysql")
DB_NAME = os.environ.get("DB_NAME", "ERP")
DB_USER = os.environ.get("DB_USER", "ERP")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "erp")
DB_HOST = os.environ.get("DB_HOST", "localhost")
DB_PORT = os.environ.get("DB_PORT", "3306")

DATABASES = {
    "default": {
        "ENGINE": DB_ENGINE,
        "NAME": DB_NAME,
        "USER": DB_USER,
        "PASSWORD": DB_PASSWORD,
        "HOST": DB_HOST,
        "PORT": DB_PORT,
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET NAMES utf8mb4 COLLATE utf8mb4_unicode_ci",
        },
    }
}

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

DEFAULT_DECIMAL_PLACES = 2
DEFAULT_MAX_DIGITS = 12
FINANCIAL_DECIMAL_PLACES = 4

SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_HTTPONLY = True

SESSION_ENGINE = "django.contrib.sessions.backends.db"
SESSION_COOKIE_AGE = 60 * 60 * 24 * 7
SESSION_SAVE_EVERY_REQUEST = False

if not DEBUG:
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "erp-cache",
    }
}

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": LOG_DIR / "django.log",
            "formatter": "verbose",
        },
    },
    "root": {
        "handlers": ["console"],
        "level": "INFO",
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file"],
            "level": "INFO",
            "propagate": False,
        },
        "apps": {
            "handlers": ["console", "file"],
            "level": "DEBUG",
            "propagate": False,
        },
    },
}

SOFT_DELETE_POLICY = True
ACCOUNTING_CURRENCY = "TZS"
CURRENCY_SYMBOL = "TSh"
INVENTORY_VALUATION_METHOD = "FIFO"

# ============================================================================
# JAZZMIN ADMIN THEME
# -------------------
# django-jazzmin provides a modern UI for the Django admin (/admin/).
# Only icons are customized here; everything else uses Jazzmin defaults.
# ============================================================================
JAZZMIN_SETTINGS = {
    # icons shown next to each model/app in the admin navigation (Font Awesome)
    "icons": {
        "auth.User": "fas fa-user",
        "auth.Group": "fas fa-users",
        "authentication.User": "fas fa-user-cog",
        "authentication.Role": "fas fa-tags",
        "authentication.UserRoleAssignment": "fas fa-user-tag",
        "inventory.Product": "fas fa-box",
        "inventory.ProductCategory": "fas fa-tags",
        "inventory.Warehouse": "fas fa-warehouse",
        "inventory.StockLevel": "fas fa-layer-group",
        "inventory.StockBatch": "fas fa-cubes",
        "inventory.StockMovement": "fas fa-exchange-alt",
        "sales.Customer": "fas fa-users",
        "sales.PaymentMode": "fas fa-credit-card",
        "sales.POSTerminalSession": "fas fa-terminal",
        "sales.Invoice": "fas fa-file-invoice-dollar",
        "credits.CustomerCreditAccount": "fas fa-credit-card",
        "credits.CreditTransaction": "fas fa-hand-holding-usd",
        "accounting.Account": "fas fa-book",
        "accounting.JournalEntry": "fas fa-book-open",
        "accounting.JournalItem": "fas fa-list",
        "analytics.ReportCache": "fas fa-chart-line",
        "core.AuditLog": "fas fa-history",
    },
}
