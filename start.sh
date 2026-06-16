#!/bin/bash

# Colors
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${BLUE}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║    Monument Restoration — Starting Up...     ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════╝${NC}"

# ── Kill any existing service processes ───────────────────────
echo -e "\n${YELLOW}[0/5] Stopping any existing services...${NC}"

# Kill processes on the ports we need
for PORT in 5000 8000 3000; do
  PIDS=$(lsof -ti :$PORT 2>/dev/null)
  if [ -n "$PIDS" ]; then
    echo "  Killing processes on port $PORT: $PIDS"
    kill -9 $PIDS 2>/dev/null
  fi
done

# Kill any leftover nodemon / uvicorn / next dev
pkill -f "nodemon src/server.js" 2>/dev/null
pkill -f "nodemon src/queues/worker.js" 2>/dev/null
pkill -f "node src/server.js" 2>/dev/null
pkill -f "node src/queues/worker.js" 2>/dev/null
pkill -f "python -m app.main" 2>/dev/null
pkill -f "uvicorn app.main" 2>/dev/null
pkill -f "next dev" 2>/dev/null

sleep 2

# ── Start databases ────────────────────────────────────────────
echo -e "\n${GREEN}[1/5] Starting databases (Redis & MongoDB)...${NC}"

if docker ps -a --format '{{.Names}}' | grep -q "^redis$"; then
  docker start redis > /dev/null
else
  docker run -d --name redis -p 6379:6379 redis:alpine > /dev/null
fi

if docker ps -a --format '{{.Names}}' | grep -q "^mongodb$"; then
  docker start mongodb > /dev/null
else
  docker run -d --name mongodb -p 27017:27017 mongo:latest > /dev/null
fi

echo "  ✓ Redis   → localhost:6379"
echo "  ✓ MongoDB → localhost:27017"
sleep 2

# ── Start Backend API ──────────────────────────────────────────
echo -e "\n${GREEN}[2/5] Starting Backend API (Express)...${NC}"
cd "$SCRIPT_DIR/backend./backend" || exit 1
node src/server.js > "$SCRIPT_DIR/logs/backend.log" 2>&1 &
BACKEND_PID=$!
echo "  ✓ Backend API starting on port 5000 (PID $BACKEND_PID)"

# ── Start Backend Worker ───────────────────────────────────────
echo -e "\n${GREEN}[3/5] Starting Queue Worker...${NC}"
node src/queues/worker.js > "$SCRIPT_DIR/logs/worker.log" 2>&1 &
WORKER_PID=$!
echo "  ✓ Queue Worker started (PID $WORKER_PID)"

# ── Start AI Service ───────────────────────────────────────────
echo -e "\n${GREEN}[4/5] Starting AI Service (FastAPI + ML models)...${NC}"
cd "$SCRIPT_DIR/ai-service" || exit 1
if [ -d "venv" ]; then
  source venv/bin/activate
fi
python -m app.main > "$SCRIPT_DIR/logs/ai.log" 2>&1 &
AI_PID=$!
echo "  ✓ AI Service starting on port 8000 (PID $AI_PID)"
echo "    (Model loading takes ~30s, check logs/ai.log)"

# ── Start Frontend ─────────────────────────────────────────────
echo -e "\n${GREEN}[5/5] Starting Frontend (Next.js)...${NC}"
cd "$SCRIPT_DIR/frontend./frontend" || exit 1
npm run dev > "$SCRIPT_DIR/logs/frontend.log" 2>&1 &
FRONTEND_PID=$!
echo "  ✓ Frontend starting on port 3000 (PID $FRONTEND_PID)"

# ── Save PIDs for stop script ──────────────────────────────────
mkdir -p "$SCRIPT_DIR/logs"
echo "$BACKEND_PID $WORKER_PID $AI_PID $FRONTEND_PID" > "$SCRIPT_DIR/logs/pids.txt"

echo -e "\n${BLUE}╔══════════════════════════════════════════════╗${NC}"
echo -e "${BLUE}║          All Services Are Starting!          ║${NC}"
echo -e "${BLUE}╠══════════════════════════════════════════════╣${NC}"
echo -e "${BLUE}║  Frontend  →  http://localhost:3000          ║${NC}"
echo -e "${BLUE}║  Backend   →  http://localhost:5000          ║${NC}"
echo -e "${BLUE}║  AI API    →  http://localhost:8000          ║${NC}"
echo -e "${BLUE}║  Logs      →  ./logs/                        ║${NC}"
echo -e "${BLUE}╠══════════════════════════════════════════════╣${NC}"
echo -e "${BLUE}║  Press Ctrl+C to stop all services           ║${NC}"
echo -e "${BLUE}╚══════════════════════════════════════════════╝${NC}"
echo ""

# ── Cleanup on exit ────────────────────────────────────────────
cleanup() {
  echo -e "\n${YELLOW}Stopping all services...${NC}"
  kill $BACKEND_PID $WORKER_PID $AI_PID $FRONTEND_PID 2>/dev/null
  wait $BACKEND_PID $WORKER_PID $AI_PID $FRONTEND_PID 2>/dev/null
  echo -e "${GREEN}All services stopped.${NC}"
  exit 0
}
trap cleanup INT TERM

# ── Tail all logs together ─────────────────────────────────────
sleep 3
tail -f "$SCRIPT_DIR/logs/backend.log" \
        "$SCRIPT_DIR/logs/worker.log" \
        "$SCRIPT_DIR/logs/ai.log" \
        "$SCRIPT_DIR/logs/frontend.log" 2>/dev/null &

wait $BACKEND_PID $WORKER_PID $AI_PID $FRONTEND_PID
