#!/bin/bash
# Run Both Backend and Frontend Development Servers

set -e

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_PID=""
FRONTEND_PID=""

cleanup() {
    echo ""
    echo "Shutting down servers..."
    if [ -n "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    if [ -n "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    exit 0
}

trap cleanup INT TERM

echo "Starting Multi-Product Campaign Support development servers..."
echo ""

# Start backend - run from project root to properly import backend package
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
$PYTHON_EXE -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait for backend to be ready
echo "Waiting for backend to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8000/api/v1/health > /dev/null 2>&1; then
        echo "Backend ready!"
        break
    fi
    sleep 1
done

# Start frontend
cd "$PROJECT_ROOT/frontend"
if [ ! -d "node_modules" ]; then
    echo "Frontend not set up. Run ./scripts/dev-setup.sh first"
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

echo "Starting Next.js frontend on http://localhost:3000"
npm run dev &
FRONTEND_PID=$!

echo ""
echo "========================================="
echo "✅ Both servers running!"
echo "========================================="
echo "Frontend: http://localhost:3000"
echo "Backend:  http://localhost:8000"
echo "API Docs: http://localhost:8000/docs"
echo "========================================="
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID