# --- file: integrations/shelly.py ---
"""
Shelly Gen2+ local RPC bridge (G27).

Scan: one-shot avahi-browse, plus a subnet sweep of the Pi's own IPv4 subnets.
Include: config_shelly.auto.yaml, one idx per selected signal (83000-83999).
Telemetry: inbound ws://<ip>/rpc NotifyStatus, reconciled by Switch status every 60s.
Commands: HTTP Switch.Set only when the requested on/off differs from RAM,
unless the rule sets force. No device password: HTTP 401 takes that host offline.
"""

from __future__ import annotations

import asyncio
import ipaddress
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import aiohttp
from aiohttp import ClientSession, ClientTimeout, TCPConnector
from loguru import logger

from core.command_commit import claim_and_finish, claim_payload, is_outbound_hub_command
from core.config import ShellyConfig
from core.event_catalog import legacy_key_for_bus_token
from core.models import Event, EventType, SystemState

LOG_TAG = "[Shelly]"
CONFIG_FILENAME = "config_shelly.auto.yaml"
IDX_LO = 83000
IDX_HI = 83999
FAIL_HYSTERESIS = 3
STALE_POLL_MULT = 3.0
POLL_TIMEOUT_SECS = 8.0
COMMAND_TIMEOUT_SECS = 8.0
SWEEP_TIMEOUT_SECS = 0.45
IDENTIFIED_TIMEOUT_SECS = 3.0
AVAHI_TIMEOUT_SECS = 12.0

# type = device_metadata type. history_kind None = not a sensor-history series.
SIGNAL_SPEC: Dict[str, Dict[str, Optional[str]]] = {
    "relay": {"type": "switch", "history_kind": None, "unit": ""},
    "power": {"type": "power", "history_kind": "power", "unit": "W"},
    "energy": {"type": "energy", "history_kind": "energy", "unit": "Wh"},
    "voltage": {"type": "sensor", "history_kind": "host", "unit": "V"},
    "frequency": {"type": "sensor", "history_kind": "host", "unit": "Hz"},
    "current": {"type": "sensor", "history_kind": "host", "unit": "A"},
    "temperature": {"type": "sensor", "history_kind": "host", "unit": "°C"},
}
SIGNAL_ORDER: Tuple[str, ...] = tuple(SIGNAL_SPEC.keys())

_IP_ADDR_RE = re.compile(r"\binet\s+(\d+\.\d+\.\d+\.\d+)/(\d+)\b")


class ShellyRpcError(Exception):
    """Gen2 RPC failed (transport, HTTP, or error object)."""


class ShellyAuthError(ShellyRpcError):
    """Device asked for a password. WanOS does not store one."""


def config_path(root: Optional[Path] = None) -> Path:
    """Absolute path of the UI-owned include file."""
    base = root if root is not None else Path(__file__).resolve().parent.parent
    return base / CONFIG_FILENAME


def parse_avahi_browse(text: str) -> List[str]:
    """
    IPv4 addresses from `avahi-browse -t -r -p` output.

    Resolved rows start with '='. Column 7 is the address.
    """
    found: List[str] = []
    seen: Set[str] = set()
    for line in text.splitlines():
        if not line.startswith("="):
            continue
        parts = line.split(";")
        if len(parts) < 8:
            continue
        if parts[2] not in ("IPv4", "4"):
            continue
        addr = parts[7].strip().strip("[]")
        if not addr or ":" in addr or addr in seen:
            continue
        seen.add(addr)
        found.append(addr)
    return found


def hosts_from_ip_addr(text: str) -> List[str]:
    """
    Hosts to probe from `ip -4 -o addr` output.

    Skips loopback, link-local, and the Pi's own address.
    Prefixes wider than /24 are narrowed to the /24 that contains the Pi.
    """
    found: List[str] = []
    seen: Set[str] = set()
    for line in text.splitlines():
        match = _IP_ADDR_RE.search(line)
        if match is None:
            continue
        own = ipaddress.ip_interface(f"{match.group(1)}/{match.group(2)}")
        if own.ip.is_loopback or own.ip.is_link_local:
            continue
        network = own.network
        if network.prefixlen < 24:
            network = ipaddress.ip_network(f"{own.ip}/24", strict=False)
        for host in network.hosts():
            if host == own.ip:
                continue
            text_ip = str(host)
            if text_ip in seen:
                continue
            seen.add(text_ip)
            found.append(text_ip)
    return found


def signals_present(status: Dict[str, Any]) -> List[str]:
    """Signals this switch status object actually reports. Order is SIGNAL_ORDER."""
    present: Set[str] = set()
    if "output" in status:
        present.add("relay")
    if "apower" in status:
        present.add("power")
    energy = status.get("aenergy")
    if isinstance(energy, dict) and "total" in energy:
        present.add("energy")
    if "voltage" in status:
        present.add("voltage")
    if "freq" in status:
        present.add("frequency")
    if "current" in status:
        present.add("current")
    temp = status.get("temperature")
    if isinstance(temp, dict) and "tC" in temp:
        present.add("temperature")
    elif isinstance(temp, (int, float)) and not isinstance(temp, bool):
        present.add("temperature")
    return [name for name in SIGNAL_ORDER if name in present]


def signal_value(status: Dict[str, Any], signal: str) -> Any:
    """
    Current value for one signal, or None when the field is absent.

    Energy is aenergy.total in Wh. Relay is the output bool.
    """
    if signal == "relay":
        if "output" not in status:
            return None
        return bool(status.get("output"))
    if signal == "power":
        if "apower" not in status:
            return None
        return float(status["apower"])
    if signal == "energy":
        energy = status.get("aenergy")
        if not isinstance(energy, dict) or "total" not in energy:
            return None
        return float(energy["total"])
    if signal == "voltage":
        if "voltage" not in status:
            return None
        return float(status["voltage"])
    if signal == "frequency":
        if "freq" not in status:
            return None
        return float(status["freq"])
    if signal == "current":
        if "current" not in status:
            return None
        return float(status["current"])
    if signal == "temperature":
        temp = status.get("temperature")
        if isinstance(temp, dict) and "tC" in temp:
            return float(temp["tC"])
        if isinstance(temp, (int, float)) and not isinstance(temp, bool):
            return float(temp)
        return None
    return None


def switch_components(status: Dict[str, Any]) -> List[Tuple[int, Dict[str, Any]]]:
    """
    (switch id, status object) pairs.

    Shelly.GetStatus uses switch:N keys. A bare Switch.GetStatus body is switch 0.
    """
    found: List[Tuple[int, Dict[str, Any]]] = []
    for key, val in status.items():
        if not isinstance(key, str) or not key.startswith("switch:") or not isinstance(val, dict):
            continue
        try:
            switch_id = int(key.split(":", 1)[1])
        except (TypeError, ValueError):
            continue
        found.append((switch_id, val))
    if found:
        found.sort(key=lambda item: item[0])
        return found
    if any(k in status for k in ("output", "apower", "aenergy")):
        return [(0, status)]
    return []


def _rpc_error_message(data: Any) -> Optional[str]:
    """Shelly error object, or None when the body is a normal result."""
    if not isinstance(data, dict):
        return "empty rpc body"
    if "code" not in data or "message" not in data:
        return None
    if "was_on" in data or "gen" in data:
        return None
    if any(isinstance(k, str) and k.startswith("switch:") for k in data):
        return None
    return str(data.get("message") or data.get("code"))


def _as_int(value: Any) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _device_mapping(config: Any) -> Dict[str, Any]:
    """devices dict from a ShellyConfig or a plain shelly: mapping."""
    if config is None:
        return {}
    if isinstance(config, ShellyConfig):
        dumped = config.model_dump()
        devices = dumped.get("devices") or {}
        return devices if isinstance(devices, dict) else {}
    if isinstance(config, dict):
        if "devices" in config and isinstance(config.get("devices"), dict):
            return config["devices"]
        return config
    devices = getattr(config, "devices", None)
    if devices is None:
        return {}
    if isinstance(devices, dict):
        plain: Dict[str, Any] = {}
        for key, node in devices.items():
            if hasattr(node, "model_dump"):
                plain[str(key)] = node.model_dump()
            elif isinstance(node, dict):
                plain[str(key)] = node
        return plain
    return {}


def iter_included(config: Any) -> List[Dict[str, Any]]:
    """
    Included signals that own an idx inside 83000-83999.

    Each row is the device_metadata seed for that idx.
    """
    rows: List[Dict[str, Any]] = []
    for device_id, dev in _device_mapping(config).items():
        if not isinstance(dev, dict):
            continue
        host = str(dev.get("host") or "").strip()
        channels = dev.get("channels") or {}
        if not isinstance(channels, dict):
            continue
        for sw_key, channel in channels.items():
            switch_id = _as_int(sw_key)
            if switch_id is None or not isinstance(channel, dict):
                continue
            signals = channel.get("signals") or {}
            if not isinstance(signals, dict):
                continue
            for signal, node in signals.items():
                spec = SIGNAL_SPEC.get(str(signal))
                if spec is None or not isinstance(node, dict):
                    continue
                if not node.get("included"):
                    continue
                idx = _as_int(node.get("idx"))
                if idx is None or idx < IDX_LO or idx > IDX_HI:
                    continue
                name = str(node.get("name") or "").strip() or f"Shelly {device_id} {signal}"
                rows.append({
                    "idx": idx,
                    "name": name,
                    "type": spec["type"],
                    "signal": str(signal),
                    "device_id": str(device_id),
                    "switch_id": switch_id,
                    "host": host,
                })
    return rows


def _collect_idx_owners(devices: Dict[str, Any]) -> Dict[int, str]:
    """idx -> 'device/switch/signal' for included signals only (G29)."""
    owners: Dict[int, str] = {}
    for device_id, dev in devices.items():
        if not isinstance(dev, dict):
            continue
        channels = dev.get("channels") or {}
        if not isinstance(channels, dict):
            continue
        for sw_key, channel in channels.items():
            if not isinstance(channel, dict):
                continue
            signals = channel.get("signals") or {}
            if not isinstance(signals, dict):
                continue
            for signal, node in signals.items():
                if not isinstance(node, dict) or not node.get("included"):
                    continue
                idx = _as_int(node.get("idx"))
                if idx is None:
                    continue
                owners[idx] = f"{device_id}/{sw_key}/{signal}"
    return owners


def _alloc_idx(owners: Dict[int, str], owner_key: str) -> int:
    """Next free idx in 83000-83999. Raises ValueError when the band is full."""
    for idx in range(IDX_LO, IDX_HI + 1):
        if idx not in owners:
            owners[idx] = owner_key
            return idx
    raise ValueError("Shelly idx band 83000-83999 is full")


def public_devices(config: Any) -> List[Dict[str, Any]]:
    """Saved include map as a list the include page can edit."""
    out: List[Dict[str, Any]] = []
    for device_id, dev in _device_mapping(config).items():
        if not isinstance(dev, dict):
            continue
        channels_out: List[Dict[str, Any]] = []
        channels = dev.get("channels") or {}
        if isinstance(channels, dict):
            for sw_key in sorted(channels.keys(), key=lambda k: _as_int(k) or 0):
                channel = channels.get(sw_key)
                if not isinstance(channel, dict):
                    continue
                switch_id = _as_int(sw_key)
                if switch_id is None:
                    continue
                signals_out: List[Dict[str, Any]] = []
                signals = channel.get("signals") or {}
                if isinstance(signals, dict):
                    for signal in SIGNAL_ORDER:
                        node = signals.get(signal)
                        if not isinstance(node, dict):
                            continue
                        signals_out.append({
                            "signal": signal,
                            "name": str(node.get("name") or ""),
                            "included": bool(node.get("included")),
                            "idx": _as_int(node.get("idx")),
                        })
                channels_out.append({"switch_id": switch_id, "signals": signals_out})
        out.append({
            "device_id": str(device_id),
            "host": str(dev.get("host") or ""),
            "mac": str(dev.get("mac") or ""),
            "model": str(dev.get("model") or ""),
            "app": str(dev.get("app") or ""),
            "gen": _as_int(dev.get("gen")) or 0,
            "fw": str(dev.get("fw") or ""),
            "name": dev.get("name"),
            "auth_en": bool(dev.get("auth_en")),
            "channels": channels_out,
        })
    out.sort(key=lambda row: str(row.get("device_id") or ""))
    return out


def build_saved_tree(existing: Any, posted: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge an include-page save onto the stored map.

    G29: untick drops idx and clears the friendly name. Re-tick allocates the
    lowest free idx in 83000-83999. Devices omitted from the post stay on disk.
    """
    if isinstance(existing, ShellyConfig):
        tree = existing.model_dump()
    elif isinstance(existing, dict) and isinstance(existing.get("devices"), dict):
        tree = {
            "poll_secs": float(existing.get("poll_secs") or 60.0),
            "devices": existing.get("devices") or {},
        }
    else:
        mapping = _device_mapping(existing)
        poll = 60.0
        if isinstance(existing, dict):
            try:
                poll = float(existing.get("poll_secs") or 60.0)
            except (TypeError, ValueError):
                poll = 60.0
        tree = {"poll_secs": poll, "devices": mapping}

    devices = tree.setdefault("devices", {})
    if not isinstance(devices, dict):
        devices = {}
        tree["devices"] = devices
    owners = _collect_idx_owners(devices)

    for dev in posted:
        if not isinstance(dev, dict):
            raise ValueError("device row is not an object")
        device_id = str(dev.get("device_id") or "").strip()
        host = str(dev.get("host") or "").strip()
        if not device_id:
            raise ValueError("device id is empty")
        if not host:
            raise ValueError(f"{device_id}: host is empty")
        slot = devices.get(device_id)
        if not isinstance(slot, dict):
            slot = {"channels": {}}
            devices[device_id] = slot
        slot["host"] = host
        slot["mac"] = str(dev.get("mac") or slot.get("mac") or "")
        slot["model"] = str(dev.get("model") or slot.get("model") or "")
        slot["app"] = str(dev.get("app") or slot.get("app") or "")
        gen = _as_int(dev.get("gen"))
        slot["gen"] = gen if gen is not None else int(slot.get("gen") or 0)
        slot["fw"] = str(dev.get("fw") or slot.get("fw") or "")
        name = dev.get("name")
        slot["name"] = str(name).strip() if isinstance(name, str) and name.strip() else None
        slot["auth_en"] = bool(dev.get("auth_en"))
        channels = slot.setdefault("channels", {})
        if not isinstance(channels, dict):
            channels = {}
            slot["channels"] = channels
        posted_channels = dev.get("channels") or []
        if not isinstance(posted_channels, list):
            raise ValueError(f"{device_id}: channels must be a list")
        for channel in posted_channels:
            if not isinstance(channel, dict):
                raise ValueError(f"{device_id}: channel is not an object")
            switch_id = _as_int(channel.get("switch_id"))
            if switch_id is None:
                raise ValueError(f"{device_id}: switch id missing")
            sw_key = str(switch_id)
            ch_slot = channels.get(sw_key)
            if not isinstance(ch_slot, dict):
                ch_slot = {"signals": {}}
                channels[sw_key] = ch_slot
            signals = ch_slot.setdefault("signals", {})
            if not isinstance(signals, dict):
                signals = {}
                ch_slot["signals"] = signals
            posted_signals = channel.get("signals") or []
            if not isinstance(posted_signals, list):
                raise ValueError(f"{device_id} switch {switch_id}: signals must be a list")
            for sig in posted_signals:
                if not isinstance(sig, dict):
                    raise ValueError(f"{device_id} switch {switch_id}: signal is not an object")
                signal = str(sig.get("signal") or "").strip()
                if signal not in SIGNAL_SPEC:
                    raise ValueError(f"{device_id} switch {switch_id}: unknown signal {signal}")
                included = bool(sig.get("included"))
                label = str(sig.get("name") or "").strip()
                if included and not label:
                    raise ValueError(
                        f"{device_id} switch {switch_id} {signal}: friendly name is required"
                    )
                prev = signals.get(signal) if isinstance(signals.get(signal), dict) else {}
                owner_key = f"{device_id}/{sw_key}/{signal}"
                if not included:
                    # G29: drop identity on Save.
                    prev_idx = _as_int(prev.get("idx"))
                    if prev_idx is not None and owners.get(prev_idx) == owner_key:
                        owners.pop(prev_idx, None)
                    signals[signal] = {"name": "", "included": False, "idx": None}
                    continue
                idx = _as_int(prev.get("idx"))
                if idx is not None and owners.get(idx) not in (None, owner_key):
                    raise ValueError(f"idx {idx} is already used by {owners.get(idx)}")
                if idx is None:
                    idx = _alloc_idx(owners, owner_key)
                else:
                    owners[idx] = owner_key
                signals[signal] = {"name": label, "included": True, "idx": idx}
    return tree


def dump_shelly_yaml(tree: Dict[str, Any]) -> str:
    """File body for config_shelly.auto.yaml. Header stays ASCII."""
    import yaml

    body = yaml.safe_dump({"shelly": tree}, sort_keys=False, allow_unicode=True)
    return (
        "# --- file: config_shelly.auto.yaml ---\n"
        "# UI-owned Shelly include map (G27).\n"
        "# G29: untick+Save drops idx and friendly name. Re-tick gets the\n"
        "# lowest free idx in 83000-83999 and a new entity_id.\n"
        + body
    )


def write_shelly_file(tree: Dict[str, Any], root: Optional[Path] = None) -> Path:
    """Validate against ShellyConfig, then write the include file."""
    ShellyConfig.model_validate(tree)
    path = config_path(root)
    path.write_text(dump_shelly_yaml(tree), encoding="utf-8")
    return path


class ShellyBridge:
    """Gen2+ RPC poll + inbound WebSocket + C18 Switch.Set."""

    def __init__(self, state_manager: Any, config: Any) -> None:
        self.state_manager = state_manager
        self._integration_enabled = False
        self.is_connected = False
        # G25: health must not strike while the re-enable poll is in flight.
        self.awaiting_enable_poll = False
        self._wake: asyncio.Event = asyncio.Event()
        self._ws_reload: asyncio.Event = asyncio.Event()
        self._stop = False
        self._started = False
        self._poll_task: Optional[asyncio.Task] = None
        self._ws_task: Optional[asyncio.Task] = None
        self._ws_hosts: Dict[str, asyncio.Task] = {}
        self._session: Optional[ClientSession] = None
        self._host_locks: Dict[str, asyncio.Lock] = {}
        self._host_status: Dict[str, str] = {}
        self._last_ok_mono: Dict[str, float] = {}
        self._fail_streak: Dict[str, int] = {}
        self._by_host: Dict[str, List[Dict[str, Any]]] = {}
        self._by_idx: Dict[int, Dict[str, Any]] = {}
        # Relay idxs that already received a first sync this process.
        self._relay_booted: Set[int] = set()
        self._apply_config(config)

    def _apply_config(self, config: Any) -> None:
        """Rebuild the included-signal index from AppConfig.shelly."""
        self.config = config
        shelly = getattr(config, "shelly", None) if config is not None else None
        if shelly is None and isinstance(config, ShellyConfig):
            shelly = config
        try:
            self.poll_secs = float(getattr(shelly, "poll_secs", 60.0) or 60.0)
        except (TypeError, ValueError):
            self.poll_secs = 60.0
        self._by_host = {}
        self._by_idx = {}
        for row in iter_included(shelly):
            host = str(row.get("host") or "").strip()
            idx = int(row["idx"])
            if not host:
                logger.warning(f"{LOG_TAG} idx {idx} has no host - skipped")
                continue
            self._by_host.setdefault(host, []).append(row)
            self._by_idx[idx] = row

    def _stale_after_secs(self) -> float:
        """Max age of a host's last good status before health calls it stale."""
        return max(5.0, float(self.poll_secs)) * STALE_POLL_MULT

    def _host_lock(self, host: str) -> asyncio.Lock:
        lock = self._host_locks.get(host)
        if lock is None:
            lock = asyncio.Lock()
            self._host_locks[host] = lock
        return lock

    async def _ensure_session(self) -> ClientSession:
        if self._session is not None and not self._session.closed:
            return self._session
        self._session = ClientSession(
            connector=TCPConnector(limit=8),
            timeout=ClientTimeout(total=POLL_TIMEOUT_SECS),
        )
        return self._session

    async def _close_session(self) -> None:
        if self._session is not None and not self._session.closed:
            await self._session.close()
        self._session = None

    def _log_host_status(self, host: str, status: str) -> None:
        prev = self._host_status.get(host)
        self._host_status[host] = status
        if prev != status:
            logger.info(f"{LOG_TAG} host {host}: {status}" + (f" (was {prev})" if prev else ""))

    def _note_success(self, host: str) -> None:
        self._fail_streak[host] = 0
        self._last_ok_mono[host] = time.monotonic()
        self._log_host_status(host, "online")

    def _note_failure(self, host: str, status: str, detail: str) -> None:
        """INFO only after 3 misses. One dead plug does not drop the others."""
        streak = int(self._fail_streak.get(host, 0)) + 1
        self._fail_streak[host] = streak
        if streak < FAIL_HYSTERESIS:
            logger.debug(f"{LOG_TAG} {host} miss {streak}/{FAIL_HYSTERESIS}: {detail}")
            return
        self._last_ok_mono.pop(host, None)
        self._log_host_status(host, status)
        logger.warning(f"{LOG_TAG} {host} offline: {detail}")

    def _note_auth(self, host: str) -> None:
        """HTTP 401. No password support, so the host is offline immediately."""
        self._fail_streak[host] = FAIL_HYSTERESIS
        self._last_ok_mono.pop(host, None)
        self._log_host_status(host, "offline (401)")
        logger.warning(f"{LOG_TAG} {host} HTTP 401 - device password is not supported")

    def _seed_boot_ok(self) -> None:
        """Grace so health does not auto-kill before the first poll window."""
        now = time.monotonic()
        for host in self._by_host:
            self._last_ok_mono[host] = now
            self._fail_streak[host] = 0

    def _health_ok(self) -> bool:
        """True when at least one included host answered inside 3x poll_secs."""
        if not self._by_host:
            return False
        now = time.monotonic()
        stale_after = self._stale_after_secs()
        for host in self._by_host:
            last = self._last_ok_mono.get(host)
            if last is not None and (now - last) <= stale_after:
                return True
        return False

    async def start(self) -> None:
        """Listen for commands, poll, and open one WebSocket per included host."""
        if self._started:
            return
        self._started = True
        self._stop = False
        hosts = sorted(self._by_host.keys())
        logger.info(
            f"{LOG_TAG} Bridge started (poll_secs={self.poll_secs}, "
            f"stale_after={self._stale_after_secs():.0f}s, "
            f"hosts={hosts or '-'}, signals={len(self._by_idx)})"
        )
        self.state_manager.register_listener(self._on_state_changed)
        await self._ensure_session()
        if self._by_host:
            self._seed_boot_ok()
            self.is_connected = True
        if self._poll_task is None or self._poll_task.done():
            self._poll_task = asyncio.create_task(self._poll_loop())
        if self._ws_task is None or self._ws_task.done():
            self._ws_task = asyncio.create_task(self._ws_supervisor())

    async def stop(self) -> None:
        """Cancel poll and sockets. Idempotent."""
        self._stop = True
        self.is_connected = False
        self._integration_enabled = False
        self._wake.set()
        self._ws_reload.set()
        tasks = [self._poll_task, self._ws_task, *self._ws_hosts.values()]
        for task in tasks:
            if task is not None and not task.done():
                task.cancel()
        for task in tasks:
            if task is None:
                continue
            try:
                await task
            except asyncio.CancelledError:
                pass
        self._poll_task = None
        self._ws_task = None
        self._ws_hosts.clear()
        await self._close_session()
        logger.info(f"{LOG_TAG} Bridge stopped")

    def set_enabled(self, enabled: bool) -> None:
        """Mirror the Admin switch. Disabled still polls, but does not ingest."""
        was = self._integration_enabled
        self._integration_enabled = bool(enabled)
        if not enabled:
            self.awaiting_enable_poll = False
            return
        if not was and self._health_ok():
            self._wake.set()
            return
        if not was:
            had_activity = any(self._fail_streak.values()) or bool(self._host_status)
            if had_activity:
                self.awaiting_enable_poll = True
                for host in self._by_host:
                    self._fail_streak[host] = 0
                self._wake.set()

    def apply_reload(self, config: Any) -> None:
        """Full reload remaps hosts and signals. Poll and sockets keep running."""
        self._apply_config(config)
        now = time.monotonic()
        for host in self._by_host:
            if host not in self._last_ok_mono:
                self._last_ok_mono[host] = now
                self._fail_streak[host] = 0
        self._ws_reload.set()
        self._wake.set()
        logger.info(
            f"{LOG_TAG} Config reloaded ({len(self._by_idx)} signal(s), "
            f"{len(self._by_host)} host(s))"
        )

    async def ping(self) -> bool:
        """Poll-staleness health. No extra probe (same lesson as HomeWizard G21)."""
        ok = self._health_ok()
        self.is_connected = ok
        return ok

    def _finish_enable_poll(self, ok: bool) -> None:
        if not self.awaiting_enable_poll:
            return
        self.awaiting_enable_poll = False
        if ok:
            return
        self.state_manager.dispatch(
            Event(
                type=EventType.SHELLY_TOGGLED,
                payload={
                    "enabled": False,
                    "error_msg": "Shelly status read failed after re-enable. Integration disabled.",
                },
            )
        )

    async def _poll_loop(self) -> None:
        """Status read forever. Disabled passes refresh health and do not ingest."""
        while not self._stop:
            try:
                self._wake.clear()
                ingest = self._integration_enabled
                ok = await self._poll_once(ingest=ingest)
                if ingest:
                    self._finish_enable_poll(ok)
                if self._wake.is_set():
                    continue
                try:
                    await asyncio.wait_for(self._wake.wait(), timeout=max(5.0, float(self.poll_secs)))
                except asyncio.TimeoutError:
                    pass
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.error(f"{LOG_TAG} Poll loop error: {exc}")
                self._finish_enable_poll(False)

    async def _poll_once(self, ingest: bool) -> bool:
        """Shelly.GetStatus per included host. True if any host returned HTTP 200."""
        if not self._by_host:
            return False
        any_ok = False
        for host in list(self._by_host.keys()):
            try:
                status = await self._rpc_get(host, "Shelly.GetStatus")
            except ShellyAuthError:
                continue
            except ShellyRpcError as exc:
                self._note_failure(host, "offline", str(exc))
                continue
            except Exception as exc:
                self._note_failure(host, "offline", str(exc))
                continue
            self._note_success(host)
            any_ok = True
            if ingest:
                self._apply_components(host, switch_components(status), from_poll=True)
        return any_ok

    async def _rpc_get(self, host: str, method: str, params: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        session = await self._ensure_session()
        url = f"http://{host}/rpc/{method}"
        async with self._host_lock(host):
            try:
                async with session.get(url, params=params) as resp:
                    return await self._read_rpc(host, resp)
            except asyncio.TimeoutError as exc:
                raise ShellyRpcError("timeout") from exc
            except aiohttp.ClientError as exc:
                raise ShellyRpcError(str(exc) or "connection failed") from exc

    async def _read_rpc(self, host: str, resp: aiohttp.ClientResponse) -> Dict[str, Any]:
        if resp.status == 401:
            self._note_auth(host)
            raise ShellyAuthError("HTTP 401")
        if resp.status < 200 or resp.status >= 300:
            raise ShellyRpcError(f"HTTP {resp.status}")
        try:
            data = await resp.json(content_type=None)
        except Exception as exc:
            raise ShellyRpcError("response was not JSON") from exc
        message = _rpc_error_message(data)
        if message:
            raise ShellyRpcError(message)
        if not isinstance(data, dict):
            raise ShellyRpcError("response was not an object")
        return data

    def _apply_components(
        self,
        host: str,
        components: List[Tuple[int, Dict[str, Any]]],
        *,
        from_poll: bool,
    ) -> None:
        """Push included signals for this host. Poll writes history; a notify does not for watts."""
        if not self._integration_enabled:
            return
        rows = self._by_host.get(host) or []
        by_switch: Dict[int, Dict[str, Any]] = {sw: body for sw, body in components}
        for row in rows:
            body = by_switch.get(int(row["switch_id"]))
            if body is None:
                continue
            signal = str(row["signal"])
            value = signal_value(body, signal)
            if value is None:
                continue
            self._dispatch_signal(row, value, from_poll=from_poll)

    def _dispatch_signal(self, row: Dict[str, Any], value: Any, *, from_poll: bool) -> None:
        idx = int(row["idx"])
        signal = str(row["signal"])
        if signal == "relay":
            state = "ON" if value else "OFF"
            current = self.state_manager._state.devices.get(idx)
            first = idx not in self._relay_booted
            if not first and current == state:
                return
            self._relay_booted.add(idx)
            self.state_manager.dispatch(
                Event(
                    type=EventType.HUB_STATE_CHANGED,
                    payload={
                        "idx": idx,
                        "state": state,
                        "origin": "shelly",
                        "is_initialization": first,
                    },
                )
            )
            return
        if signal == "power":
            # NotifyStatus is live RAM only. The 60s poll is what history integrates.
            self.state_manager.dispatch(
                Event(
                    type=EventType.POWER_UPDATED,
                    payload={
                        "idx": idx,
                        "value": float(value),
                        "origin": "shelly",
                        "skip_history": not from_poll,
                    },
                )
            )
            return
        self.state_manager.dispatch(
            Event(
                type=EventType.SHELLY_METRIC,
                payload={
                    "idx": idx,
                    "signal": signal,
                    "value": float(value),
                    "origin": "shelly",
                },
            )
        )

    async def _ws_supervisor(self) -> None:
        """One socket per included host. Reload opens new hosts and drops removed ones."""
        while not self._stop:
            wanted = set(self._by_host.keys())
            for host in list(self._ws_hosts.keys()):
                if host not in wanted:
                    task = self._ws_hosts.pop(host, None)
                    if task is not None and not task.done():
                        task.cancel()
            for host in wanted:
                task = self._ws_hosts.get(host)
                if task is None or task.done():
                    self._ws_hosts[host] = asyncio.create_task(self._ws_loop(host))
            self._ws_reload.clear()
            try:
                await asyncio.wait_for(self._ws_reload.wait(), timeout=5.0)
            except asyncio.TimeoutError:
                pass

    async def _ws_loop(self, host: str) -> None:
        """Inbound NotifyStatus. A dead socket is repaired here and by the 60s read."""
        backoff = 2.0
        while not self._stop and host in self._by_host:
            try:
                session = await self._ensure_session()
                async with session.ws_connect(f"ws://{host}/rpc", heartbeat=30.0) as ws:
                    backoff = 2.0
                    logger.info(f"{LOG_TAG} ws connected {host}")
                    async for msg in ws:
                        if self._stop or host not in self._by_host:
                            break
                        if msg.type == aiohttp.WSMsgType.TEXT:
                            self._on_ws_text(host, msg.data)
                        elif msg.type in (aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR):
                            break
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.debug(f"{LOG_TAG} ws {host} down: {exc}")
            if self._stop or host not in self._by_host:
                break
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2.0, 30.0)

    def _on_ws_text(self, host: str, raw: str) -> None:
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            return
        if not isinstance(msg, dict):
            return
        method = str(msg.get("method") or "")
        if method not in ("NotifyStatus", "NotifyFullStatus"):
            return
        params = msg.get("params")
        if not isinstance(params, dict):
            return
        # A notify proves the socket is alive. Do not clear a 401 from HTTP.
        if self._host_status.get(host, "").startswith("offline (401)"):
            return
        self._note_success(host)
        self._apply_components(host, switch_components(params), from_poll=False)

    async def _on_state_changed(
        self, state: SystemState, events: Optional[List[Event]] = None
    ) -> None:
        """C18: Switch.Set for outbound relay commands. Drain must not await I/O."""
        try:
            if not events:
                return
            for event in events:
                if legacy_key_for_bus_token(event.type) != "HUB_STATE_CHANGED":
                    continue
                payload = event.payload or {}
                if not is_outbound_hub_command(payload):
                    continue
                idx = _as_int(payload.get("idx"))
                if idx is None or idx not in self._by_idx:
                    continue
                if str(self._by_idx[idx].get("signal")) != "relay":
                    continue
                claim_payload(self.state_manager, payload)
                asyncio.create_task(self._command_and_report(dict(payload)))
        except Exception as exc:
            logger.error(f"{LOG_TAG} listener error: {exc}")

    async def _command_and_report(self, payload: Dict[str, Any]) -> None:
        ok, reason = await self._execute_switch(payload)
        claim_and_finish(self.state_manager, payload, ok, reason if not ok else "")

    async def _execute_switch(self, payload: Dict[str, Any]) -> Tuple[bool, str]:
        """
        HTTP Switch.Set when requested on/off differs from the pre-command RAM value.

        force still sends. Success is HTTP 200 and an RPC body with no error.
        """
        if not self._integration_enabled:
            return False, "[Shelly] integration disabled"
        idx = _as_int(payload.get("idx"))
        row = self._by_idx.get(idx) if idx is not None else None
        if row is None or str(row.get("signal")) != "relay":
            return False, "[Shelly] unmapped"
        requested = str(payload.get("state") or "").strip().upper()
        if requested not in ("ON", "OFF"):
            return False, "[Shelly] state must be ON or OFF"
        force = bool(payload.get("force"))
        # Hub stores the pre-command RAM value as old_val (not old_value).
        old = payload.get("old_val")
        if old is None and "old_value" in payload:
            old = payload.get("old_value")
        if isinstance(old, dict):
            old = old.get("state")
        if not force and old is not None and str(old).strip().upper() == requested:
            return True, ""
        host = str(row.get("host") or "").strip()
        if not host:
            return False, "[Shelly] host missing"
        on = requested == "ON"
        try:
            result = await self._switch_set(host, int(row["switch_id"]), on)
        except ShellyAuthError:
            return False, "[Shelly] HTTP 401"
        except ShellyRpcError as exc:
            text = str(exc)
            if "timeout" in text.lower():
                return False, "[Shelly] timeout"
            return False, f"[Shelly] {text}"
        except Exception as exc:
            return False, f"[Shelly] {exc}"
        if _rpc_error_message(result):
            return False, f"[Shelly] { _rpc_error_message(result) }"
        return True, ""

    async def _switch_set(self, host: str, switch_id: int, on: bool) -> Dict[str, Any]:
        session = await self._ensure_session()
        url = f"http://{host}/rpc/Switch.Set"
        timeout = ClientTimeout(total=COMMAND_TIMEOUT_SECS)
        async with self._host_lock(host):
            try:
                async with session.post(url, json={"id": switch_id, "on": on}, timeout=timeout) as resp:
                    return await self._read_rpc(host, resp)
            except asyncio.TimeoutError as exc:
                raise ShellyRpcError("timeout") from exc
            except aiohttp.ClientError as exc:
                raise ShellyRpcError(str(exc) or "connection failed") from exc

    async def scan(self, mode: str) -> Dict[str, Any]:
        """
        Discover Gen2+ devices. mode is 'mdns' or 'sweep'.

        Does not write the include file. Gen1 is dropped.
        """
        mode_l = str(mode or "").strip().lower()
        errors: List[str] = []
        if mode_l == "mdns":
            ips, err = await self._avahi_ips()
            if err:
                errors.append(err)
        elif mode_l == "sweep":
            ips, err = await self._sweep_ips()
            if err:
                errors.append(err)
        else:
            return {"devices": [], "errors": ["mode must be mdns or sweep"]}
        devices: List[Dict[str, Any]] = []
        if ips:
            probed = await asyncio.gather(*(self._probe_host(ip, IDENTIFIED_TIMEOUT_SECS) for ip in ips))
            for ip, row, err in probed:
                if row is not None:
                    devices.append(row)
                elif err:
                    errors.append(f"{ip}: {err}")
        devices.sort(key=lambda row: str(row.get("device_id") or ""))
        return {"devices": devices, "errors": errors}

    async def _avahi_ips(self) -> Tuple[List[str], Optional[str]]:
        try:
            proc = await asyncio.create_subprocess_exec(
                "avahi-browse", "-t", "-r", "-p", "_shelly._tcp",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError:
            return [], "avahi-browse not found. Install avahi-utils and start avahi-daemon."
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=AVAHI_TIMEOUT_SECS)
        except asyncio.TimeoutError:
            proc.kill()
            return [], "avahi-browse timed out"
        text = (stdout or b"").decode("utf-8", errors="replace")
        ips = parse_avahi_browse(text)
        if proc.returncode not in (0, None) and not ips:
            err = (stderr or b"").decode("utf-8", errors="replace").strip()
            return [], err or f"avahi-browse exited {proc.returncode}"
        if not ips:
            return [], "mDNS found no _shelly._tcp devices"
        return ips, None

    async def _sweep_ips(self) -> Tuple[List[str], Optional[str]]:
        try:
            proc = await asyncio.create_subprocess_exec(
                "ip", "-4", "-o", "addr", "show", "scope", "global",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError:
            return [], "ip command not found"
        try:
            stdout, _stderr = await asyncio.wait_for(proc.communicate(), timeout=5.0)
        except asyncio.TimeoutError:
            proc.kill()
            return [], "ip addr timed out"
        text = (stdout or b"").decode("utf-8", errors="replace")
        hosts = hosts_from_ip_addr(text)
        if not hosts:
            return [], "no IPv4 subnet to sweep"
        timeout = ClientTimeout(total=SWEEP_TIMEOUT_SECS, connect=0.3)
        sem = asyncio.Semaphore(32)
        found: List[str] = []

        async def _one(ip: str) -> None:
            async with sem:
                try:
                    async with ClientSession(timeout=timeout) as session:
                        async with session.get(f"http://{ip}/rpc/Shelly.GetDeviceInfo") as resp:
                            if resp.status != 200:
                                return
                            data = await resp.json(content_type=None)
                except Exception:
                    return
                if isinstance(data, dict) and _gen_keeps(data):
                    found.append(ip)

        # One short-lived session per probe keeps a dead host from stalling the rest.
        await asyncio.gather(*(_one(ip) for ip in hosts))
        if not found:
            return [], "subnet sweep found no Gen2+ Shelly"
        return found, None

    async def _probe_host(
        self, host: str, timeout_secs: float
    ) -> Tuple[str, Optional[Dict[str, Any]], Optional[str]]:
        """GetDeviceInfo + GetStatus. Returns (host, device or None, error or None)."""
        timeout = ClientTimeout(total=timeout_secs)
        try:
            async with ClientSession(timeout=timeout) as session:
                async with session.get(f"http://{host}/rpc/Shelly.GetDeviceInfo") as resp:
                    if resp.status == 401:
                        return host, None, "HTTP 401"
                    if resp.status != 200:
                        return host, None, f"HTTP {resp.status}"
                    info = await resp.json(content_type=None)
                if not isinstance(info, dict):
                    return host, None, "device info was not an object"
                if not _gen_keeps(info):
                    return host, None, "gen1 or unknown gen"
                async with session.get(f"http://{host}/rpc/Shelly.GetStatus") as resp:
                    if resp.status == 401:
                        return host, None, "HTTP 401"
                    if resp.status != 200:
                        return host, None, f"status HTTP {resp.status}"
                    status = await resp.json(content_type=None)
        except asyncio.TimeoutError:
            return host, None, "timeout"
        except Exception as exc:
            return host, None, str(exc) or "probe failed"
        if not isinstance(status, dict):
            return host, None, "status was not an object"
        components = switch_components(status)
        if not components:
            return host, None, "no switch channel"
        device_id = str(info.get("id") or "").strip()
        if not device_id:
            return host, None, "device id missing"
        channels = []
        for switch_id, body in components:
            present = signals_present(body)
            if not present:
                continue
            channels.append({
                "switch_id": switch_id,
                "signals": [{"signal": name} for name in present],
            })
        if not channels:
            return host, None, "switch reported no signals"
        return host, {
            "device_id": device_id,
            "host": host,
            "mac": str(info.get("mac") or ""),
            "model": str(info.get("model") or ""),
            "app": str(info.get("app") or ""),
            "gen": _as_int(info.get("gen")) or 0,
            "fw": str(info.get("ver") or info.get("fw_id") or ""),
            "name": info.get("name") if info.get("name") else None,
            "auth_en": bool(info.get("auth_en")),
            "channels": channels,
        }, None


def _gen_keeps(info: Dict[str, Any]) -> bool:
    """True for Gen2+. Gen1 is excluded. Missing gen is rejected."""
    gen = _as_int(info.get("gen"))
    return gen is not None and gen >= 2
