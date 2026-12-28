# --- file: core/pc_wol.py ---
"""C47: Admin PC Wake-on-LAN helpers (ICMP ping, neighbour MAC check, magic packet)."""

from __future__ import annotations

import asyncio
import ipaddress
import os
import re
import socket
from typing import Any, Optional

from loguru import logger

# C47 locks: two ICMP echoes, 1 s each; three magic packets to subnet broadcast.
PING_COUNT: int = 2
PING_TIMEOUT_SECS: int = 1
WOL_PACKET_COUNT: int = 3
PC_RAIL_ENTITY_ID: str = "zwave.pc"

_MAC_HEX_RE = re.compile(r"[^0-9A-Fa-f]")
_NEIGH_USED_RE = re.compile(r"\bused\s+(\d+)/(\d+)/(\d+)\b")
_NEIGH_DEV_RE = re.compile(r"\bdev\s+(\S+)")
_NEIGH_LLADDR_RE = re.compile(r"\blladdr\s+(\S+)")
_NEIGH_STATE_RE = re.compile(
    r"\b(REACHABLE|STALE|DELAY|PROBE|FAILED|INCOMPLETE|NOARP|PERMANENT)\b",
    re.IGNORECASE,
)
# Linux iputils / BusyBox: "time=0.412 ms", "time=0,412 ms", or "time<1 ms".
_PING_RTT_RE = re.compile(r"\btime=([0-9]+(?:[.,][0-9]+)?)\s*ms\b", re.IGNORECASE)
_PING_RTT_LT1_RE = re.compile(r"\btime<1\s*ms\b", re.IGNORECASE)
_PING_RTT_SUMMARY_RE = re.compile(
    r"rtt\s+min/avg/max(?:/mdev)?\s*=\s*"
    r"([0-9]+(?:[.,][0-9]+)?)/([0-9]+(?:[.,][0-9]+)?)/([0-9]+(?:[.,][0-9]+)?)",
    re.IGNORECASE,
)


def normalize_mac(mac: str) -> Optional[str]:
    """Return lowercase colon MAC, or None when the string is not six octets."""
    hex_only = _MAC_HEX_RE.sub("", str(mac or ""))
    if len(hex_only) != 12:
        return None
    parts = [hex_only[i : i + 2].lower() for i in range(0, 12, 2)]
    return ":".join(parts)


def format_age_secs(secs: int) -> str:
    """Human age for neighbour timers. 0 -> just now."""
    value = max(0, int(secs))
    if value == 0:
        return "just now"
    if value < 60:
        return f"{value} s ago"
    if value < 3600:
        mins = value // 60
        return f"{mins} min ago"
    hours = value // 3600
    mins = (value % 3600) // 60
    if mins:
        return f"{hours} h {mins} min ago"
    return f"{hours} h ago"


def parse_ipv4(host: str) -> Optional[ipaddress.IPv4Address]:
    """Parse a unicast IPv4 address. None when invalid."""
    try:
        addr = ipaddress.IPv4Address(str(host or "").strip())
    except (ipaddress.AddressValueError, ValueError):
        return None
    if addr.is_multicast or addr.is_unspecified or addr.is_loopback or addr.is_reserved:
        return None
    return addr


def local_lan_for_target(target: str) -> tuple[str, ipaddress.IPv4Network]:
    """
    Local IPv4 + subnet used to reach target.

    Raises ValueError when the Pi has no usable IPv4 path or the target is off-LAN.
    """
    addr = parse_ipv4(target)
    if addr is None:
        raise ValueError("PC WOL host is not a valid LAN IPv4 address.")

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect((str(addr), 9))
        local_ip = sock.getsockname()[0]
    except OSError as exc:
        raise ValueError("Cannot resolve the Pi LAN address for this target.") from exc
    finally:
        sock.close()

    import psutil

    netmask: Optional[str] = None
    for addrs in psutil.net_if_addrs().values():
        for item in addrs:
            if item.family == socket.AF_INET and item.address == local_ip and item.netmask:
                netmask = item.netmask
                break
        if netmask:
            break
    if not netmask:
        raise ValueError("Cannot resolve the Pi LAN subnet mask.")

    network = ipaddress.IPv4Network(f"{local_ip}/{netmask}", strict=False)
    if addr not in network or addr == network.network_address or addr == network.broadcast_address:
        raise ValueError("PC WOL host is not on the Pi LAN.")
    return local_ip, network


def parse_neigh_line(line: str) -> dict[str, Any]:
    """Parse one `ip -s neigh` line into fields used by the Admin modal."""
    text = (line or "").strip()
    parsed: dict[str, Any] = {
        "raw": text,
        "iface": None,
        "lladdr": None,
        "state": None,
        "used_secs": None,
        "confirmed_secs": None,
        "updated_secs": None,
    }
    if not text:
        return parsed
    dev_m = _NEIGH_DEV_RE.search(text)
    if dev_m:
        parsed["iface"] = dev_m.group(1)
    ll_m = _NEIGH_LLADDR_RE.search(text)
    if ll_m:
        parsed["lladdr"] = normalize_mac(ll_m.group(1)) or ll_m.group(1).lower()
    state_m = _NEIGH_STATE_RE.search(text)
    if state_m:
        parsed["state"] = state_m.group(1).upper()
    used_m = _NEIGH_USED_RE.search(text)
    if used_m:
        parsed["used_secs"] = int(used_m.group(1))
        parsed["confirmed_secs"] = int(used_m.group(2))
        parsed["updated_secs"] = int(used_m.group(3))
    return parsed


def neighbour_display_lines(
    host: str,
    config_mac: str,
    neigh: Optional[dict[str, Any]],
) -> list[str]:
    """Readable neighbour block for the Admin modal. Hides ref/probes."""
    if not neigh or not neigh.get("raw"):
        return ["LAN neighbour: none"]

    cfg_mac = normalize_mac(config_mac)
    live_mac = neigh.get("lladdr")
    mac_note = ""
    if live_mac and cfg_mac:
        mac_note = " (matches config)" if live_mac == cfg_mac else " (does NOT match config)"
    elif live_mac:
        mac_note = ""

    state = neigh.get("state") or "--"
    confirmed = neigh.get("confirmed_secs")
    state_line = f"State: {state}"
    if state == "REACHABLE" and confirmed is not None:
        state_line = f"State: REACHABLE (confirmed {format_age_secs(int(confirmed))})"

    lines = [
        "LAN neighbour",
        f"IP: {host}",
        f"Interface: {neigh.get('iface') or '--'}",
        f"MAC: {live_mac or '--'}{mac_note}",
        state_line,
    ]
    if neigh.get("used_secs") is not None:
        lines.append(f"Last used: {format_age_secs(int(neigh['used_secs']))}")
    if neigh.get("confirmed_secs") is not None:
        lines.append(f"Last confirmed: {format_age_secs(int(neigh['confirmed_secs']))}")
    if neigh.get("updated_secs") is not None:
        lines.append(f"Last updated: {format_age_secs(int(neigh['updated_secs']))}")
    return lines


def mac_mismatch_error(reachable: bool, live_mac: Optional[str], config_mac: str) -> Optional[str]:
    """Return locked mismatch copy when a live lladdr disagrees with config."""
    cfg = normalize_mac(config_mac)
    live = normalize_mac(live_mac or "")
    if not live or not cfg or live == cfg:
        return None
    if reachable:
        return "IP answered, but MAC is not the configured PC"
    return "Neighbour MAC is not the configured PC"


async def _run_cmd(
    args: list[str],
    timeout_secs: float,
    env: Optional[dict[str, str]] = None,
) -> tuple[int, str, str]:
    """Run a local command. Returns (returncode, stdout, stderr)."""
    proc = await asyncio.create_subprocess_exec(
        *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
        env=env,
    )
    try:
        stdout_b, stderr_b = await asyncio.wait_for(proc.communicate(), timeout=timeout_secs)
    except asyncio.TimeoutError:
        proc.kill()
        await proc.communicate()
        return 1, "", "timeout"
    stdout = (stdout_b or b"").decode("utf-8", errors="replace")
    stderr = (stderr_b or b"").decode("utf-8", errors="replace")
    return int(proc.returncode or 0), stdout, stderr


async def read_neighbour(host: str, iface: str) -> dict[str, Any]:
    """Read `ip -s neigh` for host on one NIC. Empty dict when no row."""
    nic = str(iface or "").strip()
    if not nic:
        logger.warning("[PC-WOL] neighbour lookup skipped: pc_wol.iface is empty")
        return {}
    # Bind to the configured NIC so a stale wlan0 row cannot hide the wired entry.
    code, stdout, stderr = await _run_cmd(
        ["ip", "-s", "neigh", "show", "to", host, "dev", nic],
        3.0,
    )
    if code != 0 and not stdout.strip():
        logger.warning(f"[PC-WOL] ip neigh failed: {stderr.strip() or code}")
        return {}
    for line in stdout.splitlines():
        if not line.strip().startswith(host):
            continue
        parsed = parse_neigh_line(line)
        live_iface = parsed.get("iface")
        # `ip ... dev eth0` omits `dev eth0` on the printed row; stamp the queried NIC.
        if live_iface and live_iface != nic:
            continue
        parsed["iface"] = nic
        return parsed
    return {}


def _rtt_token_to_ms(token: str) -> float:
    """Parse a ping RTT token that may use '.' or ',' as the decimal mark."""
    return float(str(token).replace(",", "."))


def parse_ping_rtt_ms(stdout: str) -> tuple[Optional[float], Optional[str]]:
    """
    Last ICMP reply RTT from ping output.

    Returns (milliseconds, display). Display is the printed token (`1.70` or `<1`).
    Falls back to the summary average when per-reply times are missing.
    Both are None when no reply time is present.
    """
    last_ms: Optional[float] = None
    last_display: Optional[str] = None
    text = stdout or ""
    for line in text.splitlines():
        m = _PING_RTT_RE.search(line)
        if m:
            last_display = m.group(1).replace(",", ".")
            last_ms = _rtt_token_to_ms(m.group(1))
            continue
        if _PING_RTT_LT1_RE.search(line):
            # BusyBox omits the fraction; keep a numeric stand-in for the API.
            last_ms = 0.5
            last_display = "<1"
    if last_display is None:
        summary = _PING_RTT_SUMMARY_RE.search(text)
        if summary:
            # min/avg/max — show average when per-echo times were not printed.
            last_display = summary.group(2).replace(",", ".")
            last_ms = _rtt_token_to_ms(summary.group(2))
    return last_ms, last_display


async def icmp_ping(host: str) -> tuple[bool, Optional[float], Optional[str]]:
    """
    Two ICMP echoes, 1 s timeout each.

    Returns (reachable, last_rtt_ms, rtt_display). Reachable when at least one
    reply arrives. RTT is the last successful reply, or None if unparsable.
    """
    # Linux ping: -c count, -W timeout seconds per reply.
    timeout = float(PING_COUNT * PING_TIMEOUT_SECS + 2)
    ping_env = os.environ.copy()
    # Keep decimal dots in ping output even when the Pi locale uses commas.
    ping_env["LC_ALL"] = "C"
    ping_env["LANG"] = "C"
    code, stdout, stderr = await _run_cmd(
        ["ping", "-c", str(PING_COUNT), "-W", str(PING_TIMEOUT_SECS), host],
        timeout,
        env=ping_env,
    )
    combined = (stdout or "") + "\n" + (stderr or "")
    reachable = code == 0 or bool(re.search(r"\b[1-9]\d*\s+received\b", combined))
    rtt_ms, rtt_display = parse_ping_rtt_ms(combined) if reachable else (None, None)
    if reachable and rtt_display is None:
        snippet = " | ".join(combined.splitlines()[:6])
        logger.warning(f"[PC-WOL] ping reachable but RTT missing: {snippet}")
    return reachable, rtt_ms, rtt_display


def pc_rail_is_on(manager: Any) -> bool:
    """True only when Z-Wave is enabled and zwave.pc is ON."""
    state = manager.get_state_snapshot()
    if not getattr(state.system, "zwave_integration_enabled", False):
        return False
    idx = manager.resolve_entity_id(PC_RAIL_ENTITY_ID)
    if idx is None:
        return False
    return state.devices.get(idx) == "ON"


def pc_wol_config_payload(config: Any) -> dict[str, Any]:
    """Display payload from config. Empty host/mac when the block is missing."""
    block = getattr(config, "pc_wol", None)
    if block is None:
        return {
            "host": "",
            "mac": "",
            "iface": "",
            "off_watts": 10.0,
            "configured": False,
        }
    host = str(getattr(block, "host", "") or "")
    mac = str(getattr(block, "mac", "") or "")
    iface = str(getattr(block, "iface", "") or "")
    return {
        "host": host,
        "mac": mac,
        "iface": iface,
        "off_watts": float(getattr(block, "off_watts", 10.0) or 10.0),
        "configured": bool(host and mac and iface),
    }


async def ping_pc(manager: Any) -> dict[str, Any]:
    """Admin ping + neighbour MAC check. Caller already enforced admin role."""
    cfg = pc_wol_config_payload(manager._config)
    host = cfg["host"]
    mac = cfg["mac"]
    if not cfg["configured"] or parse_ipv4(host) is None or normalize_mac(mac) is None:
        return {"ok": False, "error": "PC WOL is not configured.", "status_code": 400}
    if not pc_rail_is_on(manager):
        return {
            "ok": False,
            "error": "PC rail is off. Ping and WOL refused.",
            "status_code": 409,
        }
    try:
        local_lan_for_target(host)
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "status_code": 400}

    reachable, ping_ms, ping_ms_display = await icmp_ping(host)
    neigh = await read_neighbour(host, cfg["iface"])
    live_mac = neigh.get("lladdr") if neigh else None
    mismatch = mac_mismatch_error(reachable, live_mac, mac)
    deemed_on = bool(reachable and not mismatch)
    deemed_off = (not reachable) and not mismatch
    logger.info(
        f"[PC-WOL] ping {host} reachable={reachable} rtt={ping_ms_display or '-'} "
        f"mac={live_mac or '-'} mismatch={bool(mismatch)}"
    )
    return {
        "ok": mismatch is None,
        "reachable": reachable,
        "ping_ms": ping_ms,
        "ping_ms_display": ping_ms_display,
        "deemed_on": deemed_on,
        "deemed_off": deemed_off,
        "mac_mismatch": mismatch,
        "error": mismatch,
        "neighbour_lines": neighbour_display_lines(host, mac, neigh or None),
        "status_code": 200,
    }


async def neighbour_status(manager: Any) -> dict[str, Any]:
    """Config + current neighbour lines for modal open (no ping)."""
    cfg = pc_wol_config_payload(manager._config)
    host = cfg["host"]
    mac = cfg["mac"]
    neigh: dict[str, Any] = {}
    if parse_ipv4(host) is not None:
        try:
            local_lan_for_target(host)
            neigh = await read_neighbour(host, cfg["iface"])
        except ValueError:
            neigh = {}
    return {
        **cfg,
        "rail_on": pc_rail_is_on(manager),
        "neighbour_lines": neighbour_display_lines(host, mac, neigh or None) if host else ["LAN neighbour: none"],
    }


async def send_pc_wol(manager: Any) -> dict[str, Any]:
    """Send three magic packets to the LAN subnet broadcast."""
    cfg = pc_wol_config_payload(manager._config)
    host = cfg["host"]
    mac = cfg["mac"]
    norm_mac = normalize_mac(mac)
    if not cfg["configured"] or parse_ipv4(host) is None or norm_mac is None:
        return {"ok": False, "error": "PC WOL is not configured.", "status_code": 400}
    if not pc_rail_is_on(manager):
        return {
            "ok": False,
            "error": "PC rail is off. Ping and WOL refused.",
            "status_code": 409,
        }
    try:
        local_ip, network = local_lan_for_target(host)
    except ValueError as exc:
        return {"ok": False, "error": str(exc), "status_code": 400}

    # Re-check neighbour MAC so a stale UI cannot wake through a mismatched IP.
    neigh = await read_neighbour(host, cfg["iface"])
    live_mac = neigh.get("lladdr") if neigh else None
    mismatch = mac_mismatch_error(False, live_mac, mac)
    if mismatch:
        return {"ok": False, "error": mismatch, "status_code": 409}

    from wakeonlan import send_magic_packet

    broadcast = str(network.broadcast_address)
    try:
        for _ in range(WOL_PACKET_COUNT):
            await asyncio.to_thread(
                send_magic_packet,
                norm_mac,
                ip_address=broadcast,
                interface=local_ip,
            )
    except Exception as exc:
        logger.error(f"[PC-WOL] WOL send failed: {exc}")
        return {"ok": False, "error": "WOL send failed.", "status_code": 500}

    logger.info(f"[PC-WOL] WOL sent mac={norm_mac} via {local_ip} -> {broadcast} x{WOL_PACKET_COUNT}")
    return {"ok": True, "message": "WOL sent", "status_code": 200}
