#!/bin/sh
set -e

echo "==> Running Database Migrations..."
python manage.py migrate --noinput

echo "==> Hydrating Static System Nodes..."
python manage.py seed_content

echo "==> Launching Production Server Engine via Gunicorn..."
exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --timeout 60 \
    --access-logformat '%(h)s %(l)s %(u)s %(t)s "%(r)s" %(s)s %(b)s "%(f)s" "%(a)s"'
