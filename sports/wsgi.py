"""WSGI config for sports project."""

from __future__ import annotations

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "sports.settings")

application = get_wsgi_application()
