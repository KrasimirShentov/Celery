#!/bin/sh

set -e

if [ "$1" = "python" ]; then
    echo "Apply database migrations"
    python manage.py migrate
fi

echo "Starting: $@"

exec "$@"