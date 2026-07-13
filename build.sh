#!/usr/bin/env bash
# Render.com build script
set -e

pip install --upgrade pip
pip install -r requirements_render.txt

# Create upload directories
mkdir -p uploads/products uploads/warranties

# Run database migrations
export PYTHONPATH=.
alembic upgrade head
