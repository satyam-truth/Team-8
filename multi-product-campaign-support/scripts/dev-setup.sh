#!/bin/bash
# Development Setup Script for Multi-Product Campaign Support
# Run from project root: ./scripts/dev-setup.sh

set -e

echo "🚀 Setting up Multi-Product Campaign Support development environment..."

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Get absolute path of project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

# Check prerequisites
check_command() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}❌ $1 is not installed. Please install it first.${NC}"
        exit 1
    fi
    echo -e "${GREEN}✅ $1 found${NC}"
}

echo "Checking prerequisites..."
check_command python
check_command node
check_command npm
# check_command docker  # Optional for dev

# Check Python version
PYTHON_VERSION=$(python --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_PYTHON="3.12"
if [ "$(printf '%s\n' "$REQUIRED_PYTHON" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_PYTHON" ]; then
    echo -e "${YELLOW}⚠️  Python $PYTHON_VERSION detected, recommended: $REQUIRED_PYTHON+${NC}"
fi

# Check Node version
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
REQUIRED_NODE="18"
if [ "$NODE_VERSION" -lt "$REQUIRED_NODE" ]; then
    echo -e "${YELLOW}⚠️  Node v$NODE_VERSION detected, recommended: v$REQUIRED_NODE+${NC}"
fi

# Create backend virtual environment
echo ""
echo "Setting up backend..."
cd "$PROJECT_ROOT/backend"
if [ ! -d "venv" ]; then
    python -m venv venv
    echo -e "${GREEN}✅ Virtual environment created${NC}"
fi

# Determine Python executable path
if [ -f "venv/Scripts/python.exe" ]; then
    PYTHON_EXE="$PROJECT_ROOT/backend/venv/Scripts/python.exe"
else
    PYTHON_EXE="$PROJECT_ROOT/backend/venv/bin/python"
fi

$PYTHON_EXE -m pip install --upgrade pip > /dev/null
$PYTHON_EXE -m pip install -r requirements.txt > /dev/null
echo -e "${GREEN}✅ Backend dependencies installed${NC}"

# Generate mock data
cd "$PROJECT_ROOT/data/seeds"
$PYTHON_EXE generate.py > /dev/null
echo -e "${GREEN}✅ Mock data generated${NC}"

# Setup frontend
echo ""
echo "Setting up frontend..."
cd "$PROJECT_ROOT/frontend"
npm install > /dev/null
echo -e "${GREEN}✅ Frontend dependencies installed${NC}"

# Copy env files if they don't exist
cd "$PROJECT_ROOT"
if [ ! -f "backend/.env" ]; then
    cp .env.example backend/.env
    echo -e "${GREEN}✅ Created backend/.env from template${NC}"
fi

if [ ! -f "frontend/.env.local" ]; then
    cat > frontend/.env.local << EOF
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_WS_URL=ws://localhost:8000
EOF
    echo -e "${GREEN}✅ Created frontend/.env.local${NC}"
fi

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}✅ Setup complete!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "To start development servers:"
echo "  make dev"
echo ""
echo "Or run individually:"
echo "  Backend:  cd backend && source venv/bin/activate && python -m uvicorn main:app --reload --port 8000"
echo "  Frontend: cd frontend && npm run dev"
echo ""
echo "Access points:"
echo "  Frontend: http://localhost:3000"
echo "  Backend API: http://localhost:8000"
echo "  API Docs: http://localhost:8000/docs"
echo ""
echo "Run demo scenarios:"
echo "  make demo-scenario1  # Campaign Not Serving (Tier 1)"
echo "  make demo-scenario2  # Policy Violation (Tier 1)"
echo "  make demo-scenario3  # Performance Decline (Tier 2)"
echo "  make demo-scenario4  # Optimization Opportunity (Tier 1/2)"
echo "  make demo-scenario5  # Cross-Campaign Impact (Tier 3)"