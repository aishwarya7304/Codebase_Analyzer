#!/bin/bash
# start.sh

# COLORS
GREEN='\033[0;32m'
CYAN='\033[0;36m'
NC='\033[0m'

echo -e "${CYAN}--- LAUNCHING APPLICATION ---${NC}"

# Check for venv
if [ ! -d "venv" ]; then
    echo -e "Virtual environment not found. Please run '${GREEN}./setup.sh${NC}' first."
    exit 1
fi

source venv/bin/activate
echo -e "${GREEN}Environment activated.${NC}"

# Run Tests
echo -e "${CYAN}--- RUNNING TESTS ---${NC}"
pytest tests
if [ $? -ne 0 ]; then
    echo -e "${GREEN}Tests Failed! Aborting launch.${NC}"
    exit 1
fi
echo -e "${GREEN}Tests Passed!${NC}"

echo -e "${GREEN}Starting Launcher...${NC}"

python3 launcher.py
