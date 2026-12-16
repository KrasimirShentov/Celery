import json
import redis
from celery import shared_task


@shared_task
def schedule_two_workers_pipeline():

    client = redis.Redis(
        host="redis",
        port=6379,
        db=2,
        decode_responses=True
    )

    payload = {
        "numbers": [10, 20, 30, 40, 50, 60, 70, 80],
        "multiplier": 10
    }

    client.lpush(
        "scheduled_1",
        json.dumps(payload)
    )

    return "Two-worker pipeline queued successfully"