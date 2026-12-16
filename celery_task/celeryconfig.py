import os
from celery import Celery

broker = os.environ.get(
    "CELERY_BROKER",
    "redis://redis:6379/0"
)

backend = os.environ.get(
    "CELERY_BACKEND",
    "redis://redis:6379/0"
)

app = Celery(
    "celery_task",
    broker=broker,
    backend=backend,
    include=["tasks"]
)