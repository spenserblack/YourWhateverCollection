#!/bin/sh
python3 -m pip install -U pip
pip install -r requirements.txt -r requirements-dev.txt
pre-commit install
