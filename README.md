# Testing Celery: Django, RabbitMQ, Redis and Two Workers

A practical Celery learning project featuring Django tasks, a standalone Celery application, two message brokers, automatic task discovery, task canvases, retries and scheduled cross-worker orchestration.

## Current verified behavior

The two-worker pipeline successfully returned:

```python
{'results': [{'worker': 'django', 'result': 100}, {'worker': 'standalone', 'result': 260}], 'total': 360, 'final_result': 3600}
```

Timestamp measurements on December 16, 2026 showed both processing tasks starting at about 15:08:06.221 and finishing about 15:08:16.22, demonstrating overlapping execution (the standalone timestamp lacked a timezone suffix).

## Architecture

| Service | Responsibility |
| --- | --- |
| `django` | Django application and interactive shell; submits workflows |
| `celery` | Django-integrated worker; RabbitMQ broker, Redis results |
| `celery2` | Standalone worker; Redis broker and Redis results |
| `rabbitmq` | AMQP broker for Django tasks |
| `redis` | Standalone broker, result storage and coordinator queue |
| `beat` | Periodic task dispatcher |
| `coordinator` | Separate process that waits for scheduled requests and runs the cross-broker pipeline |
| `flower` | Monitoring for its configured broker; does not automatically monitor both brokers |

The coordinator is deliberately separate from workers because its workflow waits for task results with `.get()`.

## Directory overview

```text
testing_celery/
├── celery_task/
│   ├── celeryconfig.py
│   ├── Dockerfile
│   ├── requirements.txt
│   └── tasks.py
├── testing_django/
│   ├── tasks/
│   │   ├── advanced_tasks/{pipeline_1.py,retry_tasks.py}
│   │   ├── chaining_tasks/chain_1.py
│   │   ├── error_handling_tasks/error_handling_1.py
│   │   ├── grouping_tasks/group_1.py
│   │   ├── scheduling_tasks/schedule_1.py
│   │   └── two_workers_pipeline/advanced_tasks.py
│   ├── testing_django/{__init__.py,celery_config.py,settings.py,urls.py,wsgi.py,asgi.py}
│   ├── workflows/{advanced_pipeline.py,processing.py,run_coordinator.py,two_workers_pipeline.py}
│   ├── Dockerfile
│   ├── entrypoint.sh
│   ├── requirements.txt
│   └── manage.py
├── docker-compose.yml
└── README.md
```

Directory names are taken from the shared project screenshot. Make sure task packages contain `__init__.py` as appropriate.

## Start and inspect

Run from the folder containing `docker-compose.yml`:

```powershell
docker-compose up -d --build
docker-compose ps
docker-compose logs --tail=80 celery celery2 beat coordinator
```

Registered Django tasks:

```powershell
docker-compose exec celery celery -A testing_django.celery_config:app inspect registered
```

Standalone tasks:

```powershell
docker-compose exec celery2 celery -A celeryconfig:app inspect registered
```

## Run the verified workflow

```powershell
docker-compose exec django python manage.py shell
```

```python
from workflows.two_workers_pipeline import run_final_workflow
numbers = [10, 20, 30, 40, 50, 60, 70, 80]
results = run_final_workflow(numbers, multiplier=10)
print(results)
```

`run_final_workflow` returns a dictionary because it waits for results internally. Do not call `results.get(timeout=30)` on that dictionary.

## Automatic task discovery

The Django Celery configuration recursively finds Python modules in `tasks/`, skips `__init__.py`, constructs dotted names such as `tasks.grouping_tasks.group_1`, and places those modules in `app.conf.imports`. This supports nonstandard filenames like `group_1.py`. Restart the worker after adding task modules.

## Celery concepts demonstrated

- **Chain:** run tasks in sequence and pass the previous result.
- **Group:** submit independent tasks concurrently.
- **Chord:** execute a callback after a successful group.
- **Retry:** bound tasks can call `self.retry()`; `autoretry_for` handles configured exceptions.
- **Scheduling:** Celery Beat dispatches a launcher at a configured time; the launcher pushes a request to Redis; a separate coordinator consumes it and executes the existing pipeline.
- **Two brokers:** use an explicitly configured Django app to publish RabbitMQ tasks and a standalone client to publish Redis tasks.

## Scheduling flow

1. Celery Beat publishes the scheduling task to RabbitMQ.
2. The Django worker adds a JSON request to a Redis list in database 2.
3. The coordinator uses `BRPOP` to wait for that list.
4. The coordinator submits Django and standalone batch tasks before waiting for either.
5. The coordinator combines results, requests the standalone transformation and the Django summary.

The Redis producer and coordinator **must use the same database and list key**. A bounded `BRPOP(..., timeout=5)` with a longer socket read timeout avoids an idle socket timeout. `BRPOP` removes a request before completion, so this is a learning design rather than durable production job processing.

To test the launcher immediately (this bypasses the Beat schedule):

```python
from tasks.scheduling_tasks.schedule_1 import schedule_two_workers_pipeline
result = schedule_two_workers_pipeline.delay()
print(result.get(timeout=10))
```

Verify the actual module spelling in your project before importing it.

## Docker and monitoring

- Django development server previously mapped host port `8001` to container port `8000`.
- RabbitMQ management previously mapped port `15672`.
- Flower previously mapped port `5555`.
- `docker-compose logs -f celery` and `docker-compose logs -f celery2` show execution in each worker.
- `docker-compose logs -f beat coordinator` shows scheduling and coordinator activity.

## Troubleshooting

| Error | Likely explanation |
| --- | --- |
| `NotRegistered` | Task module missing from worker imports, stale worker, wrong task name or broker |
| `ModuleNotFoundError: testing_django` | Wrong working directory / Python import path; use `python -m workflows.run_coordinator` from `/usr/src/app` |
| `Redis.__init__() got unexpected keyword argument 'client'` | Use `host='redis'`, not `client='redis'` |
| `Timeout reading from redis:6379` | Blocking `BRPOP` exceeded socket timeout; use bounded blocking timeout |
| `takes 1 positional argument but 2 were given` | `bind=True` task signature omitted `self` |
| `dict.get() takes no keyword arguments` | Coordinator already returned a dictionary |
| `python: can't open file ...` | Container command path does not match mounted file location |

## Cleanup and security

Add `venv/`, `__pycache__/`, `.env`, `db.sqlite3` and `celerybeat-schedule*` to `.gitignore` as appropriate. Do not commit real secrets. Prefer environment variables for Django `SECRET_KEY`. Avoid root workers and blocking orchestration inside workers in production. Use one Beat scheduler, durable job state, idempotency and monitoring before deploying.

## Documentation scope

This README is based on the shared code, observed task registrations, screenshot structure and successful runtime output. It is not a line-by-line audit of unprovided current files. See the companion Word guide for detailed explanations and verification checkpoints.
