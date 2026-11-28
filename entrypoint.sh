#!/bin/sh
set -e

# Ждём готовности PostgreSQL (страховка от гонки после healthcheck).
python - <<'PY'
import os, sys, time
import psycopg

host = os.environ.get('POSTGRES_HOST', 'db')
user = os.environ.get('POSTGRES_USER', 'postgres')
pwd = os.environ.get('POSTGRES_PASSWORD', '')
db = os.environ.get('POSTGRES_DB', 'postgres')
dsn = f"host={host} user={user} password={pwd} dbname={db} connect_timeout=3"
for attempt in range(30):
    try:
        with psycopg.connect(dsn):
            print('DB is ready.')
            sys.exit(0)
    except Exception:
        time.sleep(2)
print('DB not reachable after 60s.', file=sys.stderr)
sys.exit(1)
PY

echo "== migrate =="
python manage.py migrate --noinput

echo "== collectstatic =="
python manage.py collectstatic --noinput

echo "== gunicorn =="
exec gunicorn config.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers "${GUNICORN_WORKERS:-2}" \
    --timeout 60
