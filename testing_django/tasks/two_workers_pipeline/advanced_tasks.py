import time
from datetime import datetime, timezone
from celery import shared_task

@shared_task
def validate_data(numbers):
    if not numbers:
        raise ValueError("Data must be supplied")
    if not all(isinstance(n, (float, int)) for n in numbers):
        raise ValueError("Data must be only numeric values")

    return numbers

@shared_task(
    bind=True,
    autoretry_for=(ConnectionError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def process_django_batch(self, numbers):

    start = datetime.now(timezone.utc).isoformat(
        timespec="milliseconds"
    )

    print(f"DJANGO START: {start}", flush=True)

    time.sleep(10)

    result = sum(numbers)

    end = datetime.now(timezone.utc).isoformat(
        timespec="milliseconds"
    )

    print(f"DJANGO END: {end}", flush=True)

    return {
        "worker": "django",
        "result": result,
        "started": start,
        "finished": end
    }

@shared_task
def combine_results(results):
    total = sum(item["result"] for item in results)

    return {
        "results": results,
        "total": total
    }

@shared_task
def save_summary(data):
    print("Final result:", data)
    return data