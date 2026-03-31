#!/bin/bash
# ═══════════════════════════════════════════════════════════
#  Aura Chat Backend - One-Click Linux Setup & Run
# ═══════════════════════════════════════════════════════════
#
#  Usage:
#    chmod +x start.sh
#    ./start.sh
#
#  This script will:
#    1. Check Python 3.8+ is installed
#    2. Create a virtual environment (if not exists)
#    3. Install all dependencies
#    4. Copy .env.example to .env (if .env doesn't exist)
#    5. Create data directory
#    6. Start the FastAPI server
#
# ═══════════════════════════════════════════════════════════

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}"
echo "  ╔══════════════════════════════════════════╗"
echo "  ║                                          ║"
echo "  ║        🚀 AURA CHAT BACKEND 🚀          ║"
echo "  ║        One-Click Linux Setup             ║"
echo "  ║                                          ║"
echo "  ╚══════════════════════════════════════════╝"
echo -e "${NC}"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"
echo -e "${BLUE}📂 Working directory: $SCRIPT_DIR${NC}"

# ─── Step 1: Check Python ───
echo ""
echo -e "${YELLOW}[1/5] Checking Python installation...${NC}"

PYTHON_CMD=""
if command -v python3 &> /dev/null; then
    PYTHON_CMD="python3"
elif command -v python &> /dev/null; then
    PYTHON_CMD="python"
fi

if [ -z "$PYTHON_CMD" ]; then
    echo -e "${RED}❌ Python is not installed!${NC}"
    echo -e "${YELLOW}   Install Python 3.8+ first:${NC}"
    echo -e "   ${CYAN}sudo apt install python3 python3-pip python3-venv${NC}  (Debian/Ubuntu)"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | awk '{print $2}')
echo -e "${GREEN}✅ Python $PYTHON_VERSION detected${NC}"

# ─── Step 2: Create Virtual Environment ───
echo ""
echo -e "${YELLOW}[2/5] Setting up virtual environment...${NC}"

VENV_DIR="$SCRIPT_DIR/venv"

if [ ! -d "$VENV_DIR" ]; then
    echo -e "   Creating virtual environment..."
    $PYTHON_CMD -m venv "$VENV_DIR"
    echo -e "${GREEN}✅ Virtual environment created${NC}"
else
    echo -e "${GREEN}✅ Virtual environment already exists${NC}"
fi

# Activate venv
source "$VENV_DIR/bin/activate"

# ─── Step 3: Install Dependencies ───
echo ""
echo -e "${YELLOW}[3/5] Installing dependencies...${NC}"

pip install --upgrade pip -q
pip install -r requirements.txt -q

echo -e "${GREEN}✅ All dependencies installed${NC}"

# ─── Step 4: Setup Environment File ───
echo ""
echo -e "${YELLOW}[4/5] Setting up environment...${NC}"

if [ ! -f "$SCRIPT_DIR/.env" ]; then
    if [ -f "$SCRIPT_DIR/.env.example" ]; then
        cp "$SCRIPT_DIR/.env.example" "$SCRIPT_DIR/.env"
        echo -e "${GREEN}✅ Created .env from .env.example${NC}"
    fi
else
    echo -e "${GREEN}✅ .env file already exists${NC}"
fi

mkdir -p "$SCRIPT_DIR/data"
echo -e "${GREEN}✅ Data directory ready${NC}"

# ─── Step 5: Start Server ───
echo ""
echo -e "${YELLOW}[5/5] Starting Aura Chat Backend...${NC}"
echo ""
echo -e "${CYAN}═══════════════════════════════════════════${NC}"
echo -e "${GREEN}  🌐 API Server:     http://0.0.0.0:8000${NC}"
echo -e "${GREEN}  📚 API Docs:       http://0.0.0.0:8000/docs${NC}"
echo -e "${CYAN}═══════════════════════════════════════════${NC}"
echo ""

python main.py
