# Apple Now Playing Tracker

Logs what is playing on the Apple TVs and HomePods on the local network, and on
each family member's Spotify account, to a local DuckDB database
(`atv_usage.duckdb`). A separate job rolls the rows up into viewing sessions and
uploads them to Cloudflare R2.

| Script | Purpose |
|---|---|
| `nowplaying_multi.py` | Scan for Apple TVs/HomePods and log now-playing state |
| `spotify_nowplaying.py` | Log Spotify playback per user |
| `analyze_sessions_enriched.py` | Build `viewing_sessions`, export parquet, upload to R2 |
| `notify.py` | Email alert after 3 consecutive failures for a device |
| `run_nowplaying.sh`, `run_session_analysis.sh` | Cron wrappers |

## Setup on a new machine

The machine must be on the same network as the Apple devices.

1. **Python environment** (Python 3.12):
   ```bash
   python3.12 -m venv .venv          # or: uv venv --python 3.12 .venv
   .venv/bin/pip install -r requirements.txt
   ```
2. **Configuration**: `cp .env.example .env` and fill in the Spotify and
   notification values. See [SPOTIFY_SETUP.md](SPOTIFY_SETUP.md).
3. **Pair the Apple devices** (credentials are stored in `~/.pyatv.conf`):
   ```bash
   .venv/bin/atvremote scan
   .venv/bin/atvremote -s <IP> --protocol companion pair
   ```
4. **Authorize Spotify**: run `.venv/bin/python spotify_nowplaying.py` once
   interactively and complete the browser login for each user.
5. **R2 upload**: add a `cloudflare` profile to `~/.aws/config` and
   `~/.aws/credentials` with the R2 access keys and endpoint URL. The analysis
   script calls `/opt/homebrew/bin/aws s3 --profile cloudflare cp ...`.
6. **Cron**: `crontab -e` and add (adjust the path):
   ```
   */3 * * * * /path/to/apple_nowplaying_tracker/run_nowplaying.sh >> /path/to/apple_nowplaying_tracker/cron.log 2>&1
   0 */12 * * * /path/to/apple_nowplaying_tracker/run_session_analysis.sh
   ```
   See [CRON_SETUP.md](CRON_SETUP.md) for details.

## Moving from another machine

Copying these untracked files from the old machine preserves history and skips
steps 2–4: `atv_usage.duckdb`, `.env`, `.spotify_cache_*`, and `~/.pyatv.conf`.
