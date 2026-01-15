#!/bin/bash

echo "Starting React frontend..."

cd "$(dirname "$0")/../frontend" || exit 1

npm run dev
