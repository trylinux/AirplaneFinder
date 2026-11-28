#!/usr/bin/env bash
# Server-side deploy. Runs ON the production host, normally as the forced
# command of the GitHub Actions deploy key (see docs/DEPLOY.md), but it is
# also the manual deploy entry point:
#
#     scripts/deploy_remote.sh                # deploy origin/main
#     scripts/deploy_remote.sh <40-hex-sha>   # deploy that commit of main
#
# Under a forced command the sha arrives in $SSH_ORIGINAL_COMMAND.
#
# What it does, in order:
#   1. take a lock (one deploy at a time)
#   2. refuse if the checkout has local tracked changes or the sha is not on main
#   3. fast-forward the checkout to the sha (never moves backwards)
#   4. warn if schema.sql / migrate_*.sql changed (migrations are NOT auto-run)
#   5. pip install -r requirements-prod.txt when requirements changed
#   6. verify the venv can import the app's dependencies
#   7. restart the systemd unit and poll the health URL
#   8. on any failure after step 3: reset to the previous commit, reinstall,
#      restart, re-check, and exit non-zero
#
# Everything is wrapped in main() and called on the last line so bash has
# parsed the whole file before step 3 replaces it on disk.

set -Eeuo pipefail

APP_DIR="${APP_DIR:-/storage/AirplaneFinder}"
SERVICE="${SERVICE:-airplanefinder}"
HEALTH_URL="${HEALTH_URL:-https://airplane.museum/api/v1/stats}"
HEALTH_TRIES="${HEALTH_TRIES:-30}"
HEALTH_SLEEP="${HEALTH_SLEEP:-2}"
DEPLOY_VENV_IMPORTS="${DEPLOY_VENV_IMPORTS:-flask flask_sqlalchemy flask_login flask_wtf flask_limiter pymysql gunicorn}"

log()  { printf '[deploy %s] %s\n' "$(date -u +%H:%M:%S)" "$*"; }
die()  { printf '[deploy] ERROR: %s\n' "$*" >&2; exit 1; }

health_ok() {
    local i body
    for ((i = 1; i <= HEALTH_TRIES; i++)); do
        if systemctl is-active --quiet "$SERVICE" \
           && body="$(curl -fsS --max-time 10 "$HEALTH_URL" 2>/dev/null)" \
           && printf '%s' "$body" | "$APP_DIR/.venv/bin/python" -c '
import json, sys
d = json.load(sys.stdin)
sys.exit(0 if all(isinstance(d.get(k), int) and d[k] > 0
                  for k in ("aircraft_count", "museum_count")) else 1)'; then
            log "health check passed (attempt $i)"
            return 0
        fi
        sleep "$HEALTH_SLEEP"
    done
    return 1
}

install_reqs() {
    log "installing requirements-prod.txt"
    "$APP_DIR/.venv/bin/pip" install --disable-pip-version-check -q -r requirements-prod.txt
}

verify_venv() {
    # return 1 (not die) so the ERR trap rolls back: this runs after the checkout moved
    [[ -x .venv/bin/gunicorn ]] || { log "ERROR: .venv/bin/gunicorn missing (see README: Deploying)"; return 1; }
    .venv/bin/gunicorn --version >/dev/null || return 1
    # shellcheck disable=SC2086
    .venv/bin/python -c "import $(echo $DEPLOY_VENV_IMPORTS | sed 's/ /, /g')" \
        || { log "ERROR: venv cannot import app dependencies (orphaned by a Python upgrade? see README)"; return 1; }
}

restart_service() {
    log "restarting $SERVICE"
    sudo -n /usr/bin/systemctl restart "$SERVICE"
}

rollback() {
    local rc=$?
    trap - ERR
    set +e
    log "FAILED (exit $rc) - rolling back to $PREV"
    git reset --hard "$PREV" >/dev/null
    if [[ "$REQS_CHANGED" == 1 ]]; then install_reqs; fi
    restart_service
    if health_ok; then
        log "ROLLED BACK to $PREV and healthy"
        journalctl -u "$SERVICE" -n 40 --no-pager 2>/dev/null || true
        exit 1
    fi
    log "ROLLBACK ALSO UNHEALTHY - manual intervention needed"
    journalctl -u "$SERVICE" -n 80 --no-pager 2>/dev/null || true
    exit 2
}

main() {
    cd "$APP_DIR" || die "APP_DIR $APP_DIR not found"

    exec 9>"$APP_DIR/.deploy.lock"
    flock -n 9 || die "another deploy is running"

    local want="${1:-${SSH_ORIGINAL_COMMAND:-}}"
    want="${want//[[:space:]]/}"
    if [[ -n "$want" && ! "$want" =~ ^[0-9a-f]{40}$ ]]; then
        die "argument must be a full 40-hex commit sha (got: ${want:0:60})"
    fi

    git fetch --quiet origin main
    [[ -n "$want" ]] || want="$(git rev-parse origin/main)"
    git merge-base --is-ancestor "$want" origin/main \
        || die "$want is not on origin/main - refusing to deploy"

    PREV="$(git rev-parse HEAD)"
    REQS_CHANGED=0
    if [[ "$PREV" == "$want" ]]; then
        log "already at $want - restarting and checking only"
    else
        git merge-base --is-ancestor "$PREV" "$want" \
            || die "$want is not a descendant of the deployed $PREV (would move backwards)"
        if ! git diff --quiet HEAD -- || ! git diff --cached --quiet --; then
            git status --short -uno >&2
            die "checkout has local tracked changes - commit or stash them first"
        fi
    fi

    local changed
    changed="$(git diff --name-only "$PREV" "$want")"

    if grep -qE '^requirements(-prod)?\.txt$' <<<"$changed"; then REQS_CHANGED=1; fi

    log "deploying ${PREV:0:9} -> ${want:0:9}"
    trap rollback ERR

    git merge --ff-only --quiet "$want"

    # Migrations are applied by hand, before merging. Say so loudly.
    grep -E '^(schema\.sql|migrate_.*\.sql)$' <<<"$changed" | while read -r f; do
        echo "MIGRATION-WARNING: $f changed in this deploy - it is NOT auto-applied; confirm it ran on live"
    done || true

    if [[ "$REQS_CHANGED" == 1 ]]; then install_reqs; fi
    verify_venv
    restart_service
    health_ok

    trap - ERR
    log "DEPLOYED ${want:0:9} ($(git log -1 --format=%s "$want"))"
}

main "$@"
exit
