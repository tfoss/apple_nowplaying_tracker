#!/bin/bash
# Cron-runnable script: log what is playing on Apple TVs/HomePods and Spotify.
# Suggested crontab entry (every 3 minutes):
#   */3 * * * * /path/to/run_nowplaying.sh >> /path/to/cron.log 2>&1

# Resolve everything relative to this script so the repo can live anywhere
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Call the venv's interpreter directly; no activation needed under cron
PYTHON="$SCRIPT_DIR/.venv/bin/python"
if [ ! -x "$PYTHON" ]; then
    echo "ERROR: $PYTHON not found. Create the venv first (see README.md)." >&2
    exit 1
fi

"$PYTHON" "$SCRIPT_DIR/nowplaying_multi.py"
"$PYTHON" "$SCRIPT_DIR/spotify_nowplaying.py"

echo "$(date) – cron ran" > "$SCRIPT_DIR/last_cron_run.txt"

# Keep cron.log from growing without bound (roughly 1 MB/day at one run a
# minute). Once it passes LOG_MAX_LINES, cut it back to the newest
# LOG_KEEP_LINES; the gap between the two means we rewrite it about once a day
# rather than on every run.
LOG_FILE="${LOG_FILE:-$SCRIPT_DIR/cron.log}"
LOG_MAX_LINES="${LOG_MAX_LINES:-40000}"
LOG_KEEP_LINES="${LOG_KEEP_LINES:-20000}"
if [ -f "$LOG_FILE" ] && [ "$(wc -l < "$LOG_FILE")" -gt "$LOG_MAX_LINES" ]; then
    TMP_FILE="$(mktemp "$LOG_FILE.XXXXXX")"
    # Write back into the same file instead of renaming over it: cron still
    # holds cron.log open in append mode, and a rename would leave it writing
    # to the old, deleted file.
    tail -n "$LOG_KEEP_LINES" "$LOG_FILE" > "$TMP_FILE" && cat "$TMP_FILE" > "$LOG_FILE"
    rm -f "$TMP_FILE"
fi
