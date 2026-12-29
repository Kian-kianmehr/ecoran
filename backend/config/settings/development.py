import os

from .base import *

SECRET_KEY = os.getenv(
    "DJANGO_SECRET_KEY",
    "ecoran-local-development-only-secret-key",
)

DEBUG = True

ALLOWED_HOSTS = [
    "localhost",
    "127.0.0.1",
]
