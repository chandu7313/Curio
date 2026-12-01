#!/bin/sh
set -e

echo "=== Curio Django ASGI Backend Starting ==="

# Wait for PostgreSQL to be ready if DATABASE_URL or DB_HOST is set
if [ -n "$DATABASE_URL" ]; then
  echo "Waiting for PostgreSQL database connection..."
  # Simple python socket/connect check to avoid hard postgresql-client dependency
  python - <<END
import os, sys, time, urllib.parse
try:
    import psycopg
    db_url = os.environ.get("DATABASE_URL", "")
    for attempt in range(30):
        try:
            conn = psycopg.connect(db_url, connect_timeout=2)
            conn.close()
            print("PostgreSQL is ready and accepting connections.")
            sys.exit(0)
        except Exception as e:
            time.sleep(1)
    print("Database connection timed out.")
    sys.exit(1)
except Exception as e:
    print(f"Skipping pre-check: {e}")
    sys.exit(0)
END
fi

echo "Applying Django database migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput --clear || true

echo "Starting Uvicorn ASGI Server..."
exec uvicorn config.asgi:application \
  --host 0.0.0.0 \
  --port 3000 \
  --workers "${WORKERS:-4}" \
  --lifespan off

