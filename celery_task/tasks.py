import time
from datetime import datetime, timezone
from celeryconfig import app


@app.task(
    bind=True,
    autoretry_for=(ConnectionError,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 3}
)
def process_redis_batch(self, numbers):

    start = datetime.now(timezone.utc).isoformat(
            timespec="milliseconds"
        )
    print(f"REDIS START: {start}", flush=True)

    time.sleep(10)

    result = sum(numbers)

    end = datetime.now(timezone.utc).isoformat(
                timespec="milliseconds"
            )
    print(f"REDIS END: {end}", flush=True)

    return {
        "worker": "standalone",
        "result": result,
        "started": start,
        "finished": end
    }


@app.task
def transform_result(data, factor):

    data["final_result"] = data["total"] * factor

    return data