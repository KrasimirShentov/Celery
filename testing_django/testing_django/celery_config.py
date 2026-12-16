import os
from pathlib import Path
from celery import Celery


os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "testing_django.settings"
)

app = Celery("testing_django")

app.config_from_object(
    "django.conf:settings",
    namespace="CELERY"
)


def discover_task_modules():
    base_dir = Path(__file__).resolve().parent.parent
    tasks_dir = base_dir / "tasks"

    modules = []

    if not tasks_dir.exists():
        return modules

    for file in tasks_dir.rglob("*.py"):

        if file.name == "__init__.py":
            continue

        relative = file.relative_to(base_dir)

        module_name = ".".join(
            relative.with_suffix("").parts
        )

        modules.append(module_name)

    return sorted(modules)


discovered_modules = discover_task_modules()

app.conf.imports = tuple(discovered_modules)

app.autodiscover_tasks()
