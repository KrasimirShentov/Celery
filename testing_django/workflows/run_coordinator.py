import os
import json
import time
import redis
import django
from redis.exceptions import ConnectionError, TimeoutError
from workflows.two_workers_pipeline import run_final_workflow

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "testing_django.settings"
)
django.setup()

client = redis.Redis(
    host="redis",
    port=6379,
    db=2,
    decode_responses=True
)

print("Coordinator started", flush=True)

while True:

    item = client.brpop("scheduled_1", timeout=5)

    if item is None:
        continue

    _, message = item

    payload = json.loads(message)

    try:
        result = run_final_workflow(
            payload["numbers"],
            factor=payload["multiplier"]
        )

        print("Pipeline result:", result, flush=True)

    except Exception as exc:
        print("Pipeline failed:", exc, flush=True)