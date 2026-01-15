#!/bin/bash

echo "Starting FastAPI backend..."

# Move to api directory relative to this script
cd "$(dirname "$0")/../api" || exit 1

# Activate virtual environment if you use one
# source ../venv/bin/activate

# Start FastAPI
uvicorn api:app --host 127.0.0.1 --port 8000 --reload
