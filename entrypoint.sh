#!/bin/bash

python manage.py makemigration --noinput
python manage.py migrate --noinput

python manage.py runserver


exec "$@"
