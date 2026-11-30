"""Configuración de la demo en un servidor con HTTPS en el proxy."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured, ValidationError
from django.core.validators import DomainNameValidator


if not os.environ.get("DJANGO_SECRET_KEY", "").strip():
    raise ImproperlyConfigured("Define DJANGO_SECRET_KEY en el servidor.")

host = os.environ.get("MATERNA_WEB_HOST", "").strip().lower()
try:
    DomainNameValidator()(host)
except ValidationError as error:
    raise ImproperlyConfigured("Define MATERNA_WEB_HOST con el dominio exacto.") from error

base = Path(os.environ.get("MATERNA_DB_PATH", ""))
if not base.is_absolute() or not base.is_file():
    raise ImproperlyConfigured("Define MATERNA_DB_PATH con la ruta absoluta de la base SQLite preparada.")

from .settings import *


DEBUG = False
ALLOWED_HOSTS = [host]
CSRF_TRUSTED_ORIGINS = [f"https://{host}"]
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SECURE = True
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": base}}
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
MATERNA_ACCESO_LOCAL = False
AUTHENTICATION_BACKENDS = ["gestantes.acceso.AccesoWebBackend"]
