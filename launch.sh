#!/bin/sh
# Preview the full Flamingo & Cactus site locally before pushing.
# Builds data/ -> site/, serves site/ on loopback, opens it in the browser.
set -eu

URL="http://127.0.0.1:8768/"
STATE_DIR="${XDG_STATE_HOME:-$HOME/.local/state}"
LOG="$STATE_DIR/flamingo-site-preview.log"
REPO=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PORT=8768

PORT_UP() {
  python3 -c "import socket,sys; s=socket.socket(); s.settimeout(1); sys.exit(0 if s.connect_ex(('127.0.0.1', $PORT)) == 0 else 1)"
}

PORT_PID() {
  ss -ltnp 2>/dev/null | grep ":$PORT " | sed -n 's/.*pid=\([0-9]*\).*/\1/p' | head -1
}

open_preview() {
  for b in chromium-browser chromium google-chrome brave-browser microsoft-edge; do
    if command -v "$b" >/dev/null 2>&1; then
      nohup "$b" --new-window "$URL" >/dev/null 2>&1 &
      return 0
    fi
  done
  if command -v xdg-open >/dev/null 2>&1; then
    nohup xdg-open "$URL" >/dev/null 2>&1 &
    return 0
  fi
  return 1
}

mkdir -p "$(dirname "$LOG")"

# Build first so the preview matches current source.
if ! python3 "$REPO/scripts/build.py" >>"$LOG" 2>&1; then
  MSG="Site build failed. See $LOG"
  if command -v zenity >/dev/null 2>&1; then
    zenity --error --text="$MSG" 2>/dev/null &
  elif command -v notify-send >/dev/null 2>&1; then
    notify-send "Flamingo Site Preview" "$MSG" 2>/dev/null
  fi
  echo "$MSG" >&2
  exit 1
fi

# Restart the preview server so it serves the fresh build.
if PORT_UP; then
  PID="$(PORT_PID)"
  if [ -n "$PID" ]; then
    kill "$PID" 2>/dev/null || true
    i=0
    while [ "$i" -lt 10 ] && PORT_UP; do i=$((i+1)); sleep 0.2; done
  fi
fi

if ! PORT_UP; then
  nohup python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$REPO/site" >>"$LOG" 2>&1 &
  i=0
  while [ "$i" -lt 30 ] && ! PORT_UP; do i=$((i+1)); sleep 0.2; done
fi

if ! PORT_UP; then
  MSG="The site preview server did not start. See $LOG"
  if command -v zenity >/dev/null 2>&1; then
    zenity --error --text="$MSG" 2>/dev/null &
  elif command -v notify-send >/dev/null 2>&1; then
    notify-send "Flamingo Site Preview" "$MSG" 2>/dev/null
  fi
  echo "$MSG" >&2
  exit 1
fi

open_preview
