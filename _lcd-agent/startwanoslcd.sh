#!/usr/bin/env bash
# --- file: _lcd-agent/startwanoslcd.sh ---
# Service control for WanOS LCD Pi agent (mirrors startwanos.sh on main Pi).
# Bare invoke or "status": short status, no sudo. start/stop/restart/log: elevate.

set -euo pipefail

UNIT="wanos-lcd-agent.service"

# Short human-readable status (P5). ASCII only for console.
print_short_status() {
    local unit="$1"
    local load active sub enabled ts

    load="$(systemctl show -p LoadState --value "$unit" 2>/dev/null || true)"
    if [[ -z "$load" || "$load" == "not-found" ]]; then
        echo "${unit}: not-found"
        return 0
    fi

    active="$(systemctl show -p ActiveState --value "$unit" 2>/dev/null || echo "unknown")"
    sub="$(systemctl show -p SubState --value "$unit" 2>/dev/null || echo "unknown")"
    enabled="$(systemctl is-enabled "$unit" 2>/dev/null || echo "unknown")"
    ts="$(systemctl show -p ActiveEnterTimestamp --value "$unit" 2>/dev/null || true)"

    if [[ "$active" == "active" && -n "$ts" && "$ts" != "n/a" && "$ts" != "0" ]]; then
        echo "${unit}: ${active} (${sub}), ${enabled} since ${ts}"
    else
        echo "${unit}: ${active} (${sub}), ${enabled}"
    fi
}

cmd="${1:-}"

case "$cmd" in
    "")
        # Bare: status + Usage (exit 0). Explicit status: status only.
        print_short_status "$UNIT"
        echo "Usage: $0 {start|stop|restart|log|status}"
        exit 0
        ;;
    status)
        print_short_status "$UNIT"
        exit 0
        ;;
    start|stop|restart|log)
        if [[ "${EUID}" -ne 0 ]]; then
            echo "Elevating privileges... (Please enter your password if prompted)"
            exec sudo "$0" "$@"
        fi
        ;;
    *)
        echo "Usage: $0 {start|stop|restart|log|status}"
        exit 1
        ;;
esac

case "$cmd" in
    start)
        echo "Starting WanOS LCD agent..."
        systemctl start "$UNIT"
        ;;
    stop)
        echo "Stopping WanOS LCD agent..."
        systemctl stop "$UNIT"
        ;;
    restart)
        echo "Restarting WanOS LCD agent..."
        systemctl restart "$UNIT"
        ;;
    log)
        echo "Tailing WanOS LCD console log (Press CTRL+C to exit)..."
        journalctl -u "$UNIT" -n 50 -f
        ;;
esac
