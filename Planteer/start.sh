#!/bin/bash

set -e

if [ "${RAILWAY_VOLUME_MOUNT_PATH:-}" != "/data" ]; then
    echo "Persistent volume is missing."
    exit 1
fi

mkdir -p /data/media

if [ ! -f /data/db.sqlite3 ]; then
    cp -R media/. /data/media/
    cp db.sqlite3 /data/db.sqlite3
    echo "Existing demo database imported successfully."
fi
python manage.py migrate --noinput
python sync_media.py
python manage.py collectstatic --noinput

exec gunicorn Planteer.wsgi:application --bind 0.0.0.0:$PORT