#!/bin/bash
set -e

python manage.py makemigrations --noinput
python manage.py migrate --noinput --fake-initial
python manage.py collectstatic --noinput --clear

python manage.py runserver 0.0.0.0:8000

exec "$@"
