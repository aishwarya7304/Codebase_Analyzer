#!/bin/bash

# COLORS
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

echo -e "${CYAN}--- SETTING UP PROJECT ---${NC}"

# 1. SETUP PYTHON VENV
if [ ! -d "venv" ]; then
    echo -e "${GREEN}[1/3] Creating Python virtual environment...${NC}"
    python3 -m venv venv
else
    echo -e "${GREEN}[1/3] Virtual environment already exists.${NC}"
fi

# 2. INSTALL BACKEND DEPENDENCIES
echo -e "${GREEN}[2/3] Installing backend dependencies...${NC}"
source venv/bin/activate
pip install -r requirements.txt
deactivate

# 3. INSTALL FRONTEND DEPENDENCIES
echo -e "${GREEN}[3/3] Installing frontend dependencies...${NC}"
cd frontend
npm install
cd ..

echo -e "${CYAN}--- SETUP COMPLETE! ---${NC}"
echo -e "Run ${GREEN}./start.sh${NC} to launch the application."
