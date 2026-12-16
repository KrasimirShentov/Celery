import random
from celery import shared_task


@shared_task(
    bind=True,
    max_retries=3,
    default_retry_delay=2
)
def unreliable_task(self, value):

    if random.random() < 0.5:
        raise self.retry(
            exc=ConnectionError("Temporary connection failure")
        )

    return value * 10