#!/bin/bash
set -euo pipefail
export PATH="/usr/local/bin:/opt/homebrew/bin:/Applications/Docker.app/Contents/Resources/bin:$PATH"
cd "$(dirname "$0")"
AGENT_PID_FILE="$PWD/SmartVillages-Agent/logs/agent.pid"
if [ -f "$AGENT_PID_FILE" ]; then
  AGENT_PID="$(tr -d '[:space:]' < "$AGENT_PID_FILE" || true)"
  if [[ "$AGENT_PID" =~ ^[1-9][0-9]*$ ]] && kill -0 "$AGENT_PID" 2>/dev/null; then
    if ps -p "$AGENT_PID" -o command= 2>/dev/null | grep -q "uvicorn"; then
      kill "$AGENT_PID" 2>/dev/null || true
      for _ in 1 2 3 4 5; do
        if ! kill -0 "$AGENT_PID" 2>/dev/null; then
          break
        fi
        sleep 1
      done
      if kill -0 "$AGENT_PID" 2>/dev/null; then
        kill -9 "$AGENT_PID" 2>/dev/null || true
      fi
      echo "AI Agent stopped (PID: $AGENT_PID)."
    else
      echo "Warning: PID $AGENT_PID in $AGENT_PID_FILE is not uvicorn; skipping kill."
    fi
  fi
  rm -f "$AGENT_PID_FILE"
fi

docker compose -f compose.yaml stop
echo "SmartVillages stopped (Docker services + AI Agent). Database volumes are preserved."
