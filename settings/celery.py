import os
from pathlib import Path

from celery import Celery
from decouple import Config, RepositoryEnv

env_file = Path(__file__).resolve().parent / ".env"
config = Config(RepositoryEnv(env_file))
env_id = config("BLOG_ENV_ID", default="local")

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    f"settings.env.{env_id}",
)

app = Celery("blog")

app.config_from_object(
    "django.conf:settings",
    namespace="CELERY",
)

app.autodiscover_tasks()
