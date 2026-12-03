#!/bin/bash
set -euo pipefail
export PATH="/usr/local/bin:/opt/homebrew/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
cd "$(dirname "$0")"

if ! command -v docker >/dev/null 2>&1; then
  echo "Docker is not installed. Install Docker Desktop first."
  exit 1
fi
if ! docker info >/dev/null 2>&1; then
  if [ "$(uname -s)" = Darwin ]; then
    open -a Docker
  else
    echo "Start the Docker daemon, then run this script again."
    exit 1
  fi
  for attempt in {1..60}; do
    if docker info >/dev/null 2>&1; then break; fi
    sleep 2
  done
fi
docker info >/dev/null
docker compose version >/dev/null
docker compose -f compose.yaml config --quiet

if [ "${1:-}" = "--build" ] || ! docker image inspect smartvillages-local-backend:dev smartvillages-local-web:dev >/dev/null 2>&1; then
  docker compose -f compose.yaml build auth-service web
fi
if ! docker compose -f compose.yaml up -d --no-build --wait --wait-timeout 300; then
  docker compose -f compose.yaml ps -a
  echo "Startup failed. Inspect logs: docker compose logs --tail=100 SERVICE"
  exit 1
fi
WEB_PORT="${SV_WEB_PORT:-8088}"
GATEWAY_PORT="${SV_GATEWAY_PORT:-8090}"
AI_PORT="${SV_AI_PORT:-8000}"
AGENT_DIR="$PWD/SmartVillages-Agent"
AGENT_PYTHON="$AGENT_DIR/.venv/bin/python"
AGENT_LOG_DIR="$AGENT_DIR/logs"
AGENT_PID_FILE="$AGENT_LOG_DIR/agent.pid"
AGENT_LOG_FILE="$AGENT_LOG_DIR/agent.log"

ai_agent_summary="AI Agent: http://localhost:${AI_PORT}"
if curl -fsS --noproxy '*' "http://127.0.0.1:${AI_PORT}/health" >/dev/null 2>&1; then
  echo "AI Agent already running: http://localhost:${AI_PORT}"
elif [ -x "$AGENT_PYTHON" ]; then
  mkdir -p "$AGENT_LOG_DIR"
  (
    cd "$AGENT_DIR"
    export NO_PROXY="${NO_PROXY:+${NO_PROXY},}localhost,127.0.0.1"
    export no_proxy="${no_proxy:+${no_proxy},}localhost,127.0.0.1"
    nohup "$AGENT_PYTHON" -m uvicorn app:app --host 127.0.0.1 --port "$AI_PORT" > "$AGENT_LOG_FILE" 2>&1 < /dev/null &
    echo $! > "$AGENT_PID_FILE"
  )
  agent_pid="$(tr -d '[:space:]' < "$AGENT_PID_FILE" || true)"
  agent_ready=false
  agent_exited=false
  for attempt in {1..20}; do
    if curl -fsS --noproxy '*' "http://127.0.0.1:${AI_PORT}/health" >/dev/null 2>&1; then
      agent_ready=true
      break
    fi
    if [ -n "$agent_pid" ] && ! kill -0 "$agent_pid" 2>/dev/null; then
      agent_exited=true
      break
    fi
    sleep 1
  done
  if [ "$agent_ready" = true ]; then
    echo "AI Agent started: http://localhost:${AI_PORT}"
  elif [ "$agent_exited" = true ]; then
    rm -f "$AGENT_PID_FILE"
    ai_agent_summary="AI Agent: not running (exited early; inspect $AGENT_LOG_FILE)"
    echo "Warning: AI Agent exited during startup. Inspect logs: $AGENT_LOG_FILE"
  else
    ai_agent_summary="AI Agent: not ready (timeout after 20s; inspect $AGENT_LOG_FILE)"
    echo "Warning: AI Agent did not become ready within 20s. Inspect logs: $AGENT_LOG_FILE"
  fi
else
  ai_agent_summary="AI Agent: skipped ($AGENT_PYTHON not found)"
  echo "Warning: AI Agent python not found at $AGENT_PYTHON; skipping AI Agent startup."
fi

echo "Frontend: http://localhost:${WEB_PORT}"
echo "Gateway:  http://localhost:${GATEWAY_PORT}"
echo "$ai_agent_summary"
echo "Demo login: villager_zhang / 123456"
echo "Source changed? Run ./start.command --build"

if [ "$(uname -s)" = Darwin ]; then
  open "http://localhost:${WEB_PORT}"
fi
