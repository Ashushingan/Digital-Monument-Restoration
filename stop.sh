#!/bin/bash

YELLOW='\033[1;33m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${YELLOW}Stopping Monument Restoration services...${NC}"

# Kill by saved PIDs if available
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -f "$SCRIPT_DIR/logs/pids.txt" ]; then
  PIDS=$(cat "$SCRIPT_DIR/logs/pids.txt")
  kill $PIDS 2>/dev/null
fi

# Also kill by port
for PORT in 5000 8000 3000; do
  PIDS=$(lsof -ti :$PORT 2>/dev/null)
  [ -n "$PIDS" ] && kill -9 $PIDS 2>/dev/null
done

# Kill by name
pkill -f "node src/server.js" 2>/dev/null
pkill -f "node src/queues/worker.js" 2>/dev/null
pkill -f "nodemon src" 2>/dev/null
pkill -f "python -m app.main" 2>/dev/null
pkill -f "uvicorn app.main" 2>/dev/null
pkill -f "next dev" 2>/dev/null

echo -e "${GREEN}All services stopped.${NC}"
