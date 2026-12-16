from celery import shared_task


@shared_task
def error_add(x, y):
    return x + y


@shared_task
def error_multiply(x, y):
    return x * y


def error_normal_function():
    return "Not a Celery task"

@shared_task(
    bind=True,
    autoretry_for=(ConnectionError,),
    retry_backoff=True,
    retry_jitter=True,
    retry_kwargs={"max_retries": 3}
)
def fetch_data(self, value):

    if value < 0:
        raise ValueError("Value cannot be negative")

    return value * 2