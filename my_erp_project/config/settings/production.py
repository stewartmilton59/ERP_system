import os

from .base import *  # noqa: F401,F403

DEBUG = False

ALLOWED_HOSTS = ["stewartmilton666.pythonanywhere.com"]

DATABASES = {
'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'stewartmilton666$ERP',
        'USER': 'stewartmilton666',
        'PASSWORD': 'stewart*186#',
        'HOST': 'stewartmilton666.mysql.pythonanywhere-services.com',
        'PORT': '3306',
        "OPTIONS": {
            "charset": "utf8mb4",
            "init_command": "SET SESSION sql_mode='STRICT_TRANS_TABLES,NO_ENGINE_SUBSTITUTION';",
        },
    }
}

SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

INSTALLED_APPS = INSTALLED_APPS + ["whitenoise.runserver_nostatic"]  # noqa: F405
MIDDLEWARE = ["whitenoise.middleware.WhiteNoiseMiddleware"] + MIDDLEWARE  # noqa: F405
STATICFILES_STORAGE = "whitenoise.storage.CompressedManifestStaticFilesStorage"

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.locmem.LocMemCache",
        "LOCATION": "erp-cache-prod",
    }
}

LOGGING["handlers"]["file"]["class"] = "logging.handlers.RotatingFileHandler"  # noqa: F405
LOGGING["handlers"]["file"]["maxBytes"] = 10 * 1024 * 1024  # 10MB  # noqa: F405
LOGGING["handlers"]["file"]["backupCount"] = 5  # noqa: F405

try:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.init(
        dsn=os.environ.get("SENTRY_DSN"),
        integrations=[DjangoIntegration()],
        traces_sample_rate=0.1,
        send_default_pii=True,
    )
except ImportError:
    pass
