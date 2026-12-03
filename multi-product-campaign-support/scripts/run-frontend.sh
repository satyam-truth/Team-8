#!/bin/bash
# Run Frontend Development Server

set -e

cd "$(dirname "$0")/../frontend"

if [ ! -d "node_modules" ]; then
    echo "Node modules not found. Run ./scripts/dev-setup.sh first"
    exit 1
fi

echo "Starting Next.js frontend on http://localhost:3000"
npm run dev