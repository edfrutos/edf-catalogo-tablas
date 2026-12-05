# Script: filters.py
# Descripción: [Explica brevemente qué hace el script]
# Uso: python3 filters.py [opciones]
# Requiere: [librerías externas, si aplica]
# Variables de entorno: [si aplica]
# Autor: EDF Developer - 2025-06-07

import os
import pwd
from datetime import datetime

from app.utils.row_media import display_name, flatten_media, media_key


def datetimeformat(value, format="%Y-%m-%d %H:%M"):
    """Format a datetime object or timestamp string."""
    if value is None:
        return ""
    if isinstance(value, str):
        # Try to parse the string as a datetime
        try:
            # Try ISO format
            value = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            try:
                # Try parsing as timestamp
                value = datetime.fromtimestamp(float(value))
            except (ValueError, TypeError):
                return ""
    elif not isinstance(value, datetime):
        # If it's not a datetime and not a string, try to convert to datetime
        try:
            value = datetime.fromtimestamp(float(value))
        except (ValueError, TypeError):
            return ""

    return value.strftime(format)


def media_url(value):
    """URL servible de un archivo guardado (documento o multimedia).

    Enlaces externos y rutas ya resueltas se devuelven tal cual; los nombres
    sueltos y los enlaces de nuestro bucket pasan por el proxy /admin/s3/, que
    sirve desde S3 y, si no está, desde disco.
    """
    value = (value or "").strip() if isinstance(value, str) else ""
    if not value:
        return ""
    if value.startswith("http") and ".amazonaws.com/" not in value:
        return value
    if value.startswith("/") and not value.startswith("/admin/s3/"):
        return value
    return "/admin/s3/" + media_key(value)


def _home_real():
    """Carpeta de inicio real del usuario. En la app con sandbox, HOME (y por
    tanto ~) apunta al contenedor, así que se lee de la base de usuarios."""
    try:
        return pwd.getpwuid(os.getuid()).pw_dir.rstrip("/")
    except (KeyError, OSError):
        return os.path.expanduser("~").rstrip("/")


def ruta_corta(value):
    """Muestra una ruta de la carpeta de inicio como en el Finder: ~/…"""
    value = (value or "").strip() if isinstance(value, str) else ""
    home = _home_real()
    if home and (value == home or value.startswith(home + "/")):
        return "~" + value[len(home):]
    return value


def expandir_ruta(value):
    """Inversa de ruta_corta: ~/… pasa a la ruta absoluta real."""
    value = (value or "").strip() if isinstance(value, str) else ""
    if value == "~" or value.startswith("~/"):
        return _home_real() + value[1:]
    return value


_TIPOS = {"spreadsheet": "Tabla", "catalog": "Catálogo"}


def tipo_catalogo(value):
    """Nombre visible del tipo de catálogo (en la base se guarda en inglés)."""
    value = (value or "") if isinstance(value, str) else ""
    return _TIPOS.get(value.lower(), value.capitalize())


def init_app(app):
    """Register filters with the Flask app."""
    app.jinja_env.filters["datetimeformat"] = datetimeformat
    app.jinja_env.filters["media_url"] = media_url
    app.jinja_env.filters["media_name"] = display_name
    app.jinja_env.filters["media_list"] = flatten_media
    app.jinja_env.filters["ruta_corta"] = ruta_corta
    app.jinja_env.filters["tipo_catalogo"] = tipo_catalogo
