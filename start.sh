#!/usr/bin/env bash

set -u

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
SESSION_NAME="football-manager"
BACKEND_PORT="3001"
FRONTEND_PORT="8081"

kill_port() {
  local port="$1"
  local pids

  pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
  if [ -n "$pids" ]; then
    printf 'Stopping process(es) listening on port %s...\n' "$port"
    kill $pids 2>/dev/null || true

    for _ in 1 2 3 4 5; do
      if ! lsof -tiTCP:"$port" -sTCP:LISTEN >/dev/null 2>&1; then
        return
      fi
      sleep 0.2
    done

    pids="$(lsof -tiTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
    [ -z "$pids" ] || kill -KILL $pids 2>/dev/null || true
  fi
}

if ! command -v tmux >/dev/null 2>&1; then
  printf '%s\n' 'tmux is required to run the frontend and backend in side-by-side panes.'
  printf '%s\n' 'Install it with: brew install tmux'
  exit 1
fi

START_BACKEND=1
START_FRONTEND=1

while [[ $# -gt 0 ]]; do
  case "$1" in
    --frontend)
      START_BACKEND=0
      shift
      ;;
    --backend)
      START_FRONTEND=0
      shift
      ;;
    --help|-h)
      printf '%s\n' 'Usage: ./start.sh [--frontend] [--backend]'
      printf '%s\n' '  --frontend   Start only the frontend'
      printf '%s\n' '  --backend    Start only the backend'
      exit 0
      ;;
    *)
      printf '%s\n' "Unknown option: $1"
      exit 1
      ;;
  esac
done

if [[ $START_BACKEND -eq 0 && $START_FRONTEND -eq 0 ]]; then
  printf '%s\n' 'At least one of --frontend or --backend must be selected.'
  exit 1
fi

# Fresh clones have no dependencies or database config; fail clearly instead of
# letting a tmux pane die before its error can be read.
if [[ $START_BACKEND -eq 1 && ! -f "$ROOT_DIR/backend/.env" ]]; then
  printf '%s\n' 'backend/.env is missing. Create it with a DATABASE_URL, for example:'
  printf '%s\n' '  DATABASE_URL="postgresql://postgres:postgres@localhost:5432/football_manager"'
  exit 1
fi
for app in backend frontend; do
  if [[ ( $app == backend && $START_BACKEND -eq 1 ) || ( $app == frontend && $START_FRONTEND -eq 1 ) ]] \
    && [[ ! -d "$ROOT_DIR/$app/node_modules" ]]; then
    printf 'Installing %s dependencies...\n' "$app"
    (cd "$ROOT_DIR/$app" && npm install) || exit 1
  fi
done

if tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
  tmux kill-session -t "$SESSION_NAME"
fi

if [[ $START_BACKEND -eq 1 ]]; then
  kill_port "$BACKEND_PORT"
fi
if [[ $START_FRONTEND -eq 1 ]]; then
  kill_port "$FRONTEND_PORT"
fi

BACKEND_COMMAND=$(printf 'cd %q && npm run db:deploy && npm run build && npm run seed && printf %q && npm run api:dev' \
  "$ROOT_DIR/backend" \
  'Seed complete. Starting backend API...\n')
FRONTEND_COMMAND=$(printf 'cd %q && npm start' "$ROOT_DIR/frontend")

# Run a pane command, and if it exits keep the pane open so its output stays readable.
wrap() {
  printf '%s; status=$?; printf "\\n[exited with status %%s] press Enter to close" "$status"; read -r _' "$1"
}

if [[ $START_BACKEND -eq 1 && $START_FRONTEND -eq 1 ]]; then
  tmux new-session -d -s "$SESSION_NAME" -n app "$(wrap "$BACKEND_COMMAND")"
  tmux split-window -h -t "$SESSION_NAME:app" "$(wrap "$FRONTEND_COMMAND")"
  tmux select-layout -t "$SESSION_NAME:app" even-horizontal
  tmux select-pane -t "$SESSION_NAME:app.1"
elif [[ $START_BACKEND -eq 1 ]]; then
  tmux new-session -d -s "$SESSION_NAME" -n backend "$(wrap "$BACKEND_COMMAND")"
else
  tmux new-session -d -s "$SESSION_NAME" -n frontend "$(wrap "$FRONTEND_COMMAND")"
fi
# Session-scoped options only: never change the user's global tmux config.
tmux set-option -t "$SESSION_NAME" mouse on
tmux set-option -t "$SESSION_NAME" history-limit 10000

if [[ -n "${TMUX:-}" ]]; then
  tmux switch-client -t "$SESSION_NAME"
else
  tmux attach-session -t "$SESSION_NAME"
fi
