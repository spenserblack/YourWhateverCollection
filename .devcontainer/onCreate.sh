#!/bin/sh
python3 -m pip install -U pip
pip install -r requirements.txt -r requirements-dev.txt
pre-commit install
npm install
npm run build-css
cp .env.example .env
./manage.py migrate
./manage.py collectstatic --no-input
