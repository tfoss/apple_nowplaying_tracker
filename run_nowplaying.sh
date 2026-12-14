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
