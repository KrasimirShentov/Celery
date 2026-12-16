from celery import Celery

from testing_django.celery_config import app as django_app

from tasks.two_workers_pipeline.advanced_tasks import (
    validate_data,
    process_django_batch,
    combine_results,
    save_summary
)


standalone_app = Celery(
    "standalone_client",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0",
    set_as_current=False
)


def run_final_workflow(numbers, factor=10):

    try:
        validated = validate_data.apply(
            args=[numbers]
        ).get()

        midpoint = len(validated) // 2

        django_result = django_app.send_task(
            "tasks.two_workers_pipeline.advanced_tasks.process_django_batch",
            args=[validated[:midpoint]]
        )

        redis_result = standalone_app.send_task(
            "tasks.process_redis_batch",
            args=[validated[midpoint:]]
        )

        django_data = django_result.get(timeout=30)
        redis_data = redis_result.get(timeout=30)

        combined = combine_results.apply(
            args=[[django_data, redis_data]]
        ).get()

        transformed = standalone_app.send_task(
            "tasks.transform_result",
            args=[combined, factor]
        )

        final_data = transformed.get(timeout=30)

        saved = django_app.send_task(
            "tasks.two_workers_pipeline.advanced_tasks.save_summary",
            args=[final_data]
        )

        return saved.get(timeout=30)

    except Exception as exc:
        print(f"Workflow failed: {exc}")
        raise