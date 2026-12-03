#!/bin/bash
# Run Backend Development Server

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

cd "$PROJECT_ROOT"
if [ ! -d "backend/venv" ]; then
    echo "Backend not set up. Run ./scripts/dev-setup.sh first"
    exit 1
fi

# Determine Python executable path
if [ -f "backend/venv/Scripts/python.exe" ]; then
    PYTHON_EXE="$PROJECT_ROOT/backend/venv/Scripts/python.exe"
else
    PYTHON_EXE="$PROJECT_ROOT/backend/venv/bin/python"
fi

echo "Starting FastAPI backend on http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
$PYTHON_EXE -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000