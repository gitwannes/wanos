# --- file: integrations/homewizard.py ---
"""
HomeWizard Energy Local API bridge (G10 + G17 include map + G17b sockets).

Telemetry-only. Poll every poll_secs (default 60):
  v2 hosts: HTTPS /api/measurement + bearer token
  v1 hosts: HTTP /api/v1/data (Energy Socket Local API, no token)
Uses aiohttp (Pi Python 3.9 — HomeWizardEnergyV2 needs 3.12+).
Tokens (v2): ~/.config/wanos/homewizard_tokens.json
Include map: config_homewizard.auto.yaml

Health (A+B+D, 2026-09-22):
  A — connected = last successful poll within 3 * poll_secs (no 2s HTTPS probe).
  B — one shared ClientSession, connector limit=1, per-host lock.
  D — host online/offline INFO only after 3 consecutive poll failures (or recovery).

While the integration is off, the same GET still runs every poll_secs and
does not ingest. One HTTP 200 makes Admin READY, DISABLED. The switch stays
disabled until that check says a meter answered.
"""

from __future__ import annotations

import asyncio
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from aiohttp import ClientSession, ClientTimeout, TCPConnector
from loguru import logger

from core.models import Event, EventType
from integrations.homewizard_map import (
    DEFAULT_TOKEN_FILE,
    _device_mapping,
    fetch_device_info,
    hosts_from_ip_addr,
    iter_included,
    load_tokens,
    measure_fields,
    is_socket_product,
    measure_fields_v1,
    normalize_api,
    pair_host,
    product_allowed,
)

LOG_TAG = "[HomeWizard]"

# Staleness multiplier for health (connected iff last OK within this many poll_secs).
STALE_POLL_MULT = 3.0
# Consecutive poll failures before INFO offline / non-online host status.
FAIL_HYSTERESIS = 3
# Measurement GET budget (P1 TLS often 0.8-1.6s; spikes to ~5s observed).
POLL_TIMEOUT_SECS = 15.0
# Include-page discovery (Shelly-style avahi + scout-aligned sweep).
AVAHI_TIMEOUT_SECS = 12.0
SWEEP_PROBE_TIMEOUT_SECS = 3.0
SWEEP_CONCURRENCY = 64
# mDNS service types: v2 (_homewizard) and legacy v1 energy (_hwenergy).
AVAHI_SERVICES = ("_homewizard._tcp", "_hwenergy._tcp")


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


def _load_tokens(path: Path) -> Dict[str, str]:
    """Read host -> bearer token map."""
    return load_tokens(path)


def extract_measurement_field(measurement: Dict[str, Any], field: str) -> Optional[float]:
    """
    Resolve a metric from a v2 measurement dict.
    field: plain key (power_w) or external.<type> (external.gas_meter).
    """
    key = (field or "").strip()
    if not key:
        return None
    if key.startswith("external."):
        want_type = key.split(".", 1)[1].strip()
        external = measurement.get("external")
        if external is None:
            external = measurement.get("external_devices")
        if isinstance(external, list):
            for item in external:
                if not isinstance(item, dict):
                    continue
                if str(item.get("type") or "") == want_type:
                    try:
                        return float(item.get("value"))
                    except (TypeError, ValueError):
                        return None
        elif isinstance(external, dict):
            for item in external.values():
                if not isinstance(item, dict):
                    continue
                if str(item.get("type") or "") == want_type:
                    try:
                        return float(item.get("value"))
                    except (TypeError, ValueError):
                        return None
        return None
    raw = measurement.get(key)
    if raw is None:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


class HomeWizardBridge:
    """Poll HomeWizard P1 / kWh meters and dispatch telemetry."""

    def __init__(self, state_manager: Any, config: Any) -> None:
        self.state_manager = state_manager
        self._poll_task: Optional[asyncio.Task] = None
        self._integration_enabled = False
        self.is_connected = False
        # G25: set when Admin re-enables after health is already stale.
        # HealthMonitor must not strike until that poll returns.
        self.awaiting_enable_poll = False
        self._wake: asyncio.Event = asyncio.Event()
        # host -> last status label (online | offline (...) | no_token | http_N | ...)
        self._host_status: Dict[str, str] = {}
        # host -> monotonic timestamp of last successful measurement
        self._last_ok_mono: Dict[str, float] = {}
        # host -> consecutive failed polls (reset on success)
        self._fail_streak: Dict[str, int] = {}
        # host -> asyncio.Lock (serialize HTTPS to that meter)
        self._host_locks: Dict[str, asyncio.Lock] = {}
        self._session: Optional[ClientSession] = None
        self._apply_config(config)

    def _apply_config(self, config: Any) -> None:
        """Refresh poll interval + include map from AppConfig.homewizard (G17 devices)."""
        self.config = config
        hw = getattr(config, "homewizard", None) if config is not None else None
        self.poll_secs: float = float(getattr(hw, "poll_secs", 60.0) or 60.0)
        token_path = getattr(hw, "token_file", None) if hw else None
        self.token_file = (
            Path(str(token_path)).expanduser()
            if token_path
            else DEFAULT_TOKEN_FILE
        )
        # host -> list of (idx, field, name, type) from included auto.yaml fields
        self._by_host: Dict[str, List[Tuple[int, str, str, str]]] = {}
        # host -> "v1" | "v2" (G17b Energy Socket = v1, no token)
        self._host_api: Dict[str, str] = {}
        self.device_map: Dict[int, Any] = {}
        for device_id, dev in _device_mapping(hw).items():
            if not isinstance(dev, dict):
                continue
            host = str(dev.get("host") or device_id or "").strip()
            if not host:
                continue
            api = normalize_api(dev.get("api"), str(dev.get("product_type") or ""))
            if api:
                self._host_api[host] = api
        for row in iter_included(hw):
            idx = int(row["idx"])
            host = str(row.get("host") or "").strip()
            field = str(row.get("field") or "").strip()
            name = str(row.get("name") or field or f"hw-{idx}")
            dtype = str(row.get("type") or "sensor").strip().lower()
            if not host or not field:
                continue
            api = normalize_api(row.get("api"), str(row.get("product_type") or ""))
            if api:
                self._host_api[host] = api
            self.device_map[idx] = row
            self._by_host.setdefault(host, []).append((idx, field, name, dtype))

    def _api_for_host(self, host: str, tokens: Dict[str, str]) -> str:
        """Resolve poll API for a host (persisted map, else token => v2)."""
        api = self._host_api.get(host) or ""
        if api in ("v1", "v2"):
            return api
        if tokens.get(host):
            return "v2"
        return ""

    def _stale_after_secs(self) -> float:
        """Max age of last OK poll before health reports disconnected."""
        return max(5.0, float(self.poll_secs)) * STALE_POLL_MULT

    def _host_lock(self, host: str) -> asyncio.Lock:
        """Return (and create) the per-host request lock."""
        lock = self._host_locks.get(host)
        if lock is None:
            lock = asyncio.Lock()
            self._host_locks[host] = lock
        return lock

    async def _ensure_session(self) -> ClientSession:
        """Lazy-create a shared keep-alive session (limit=1 connector)."""
        if self._session is not None and not self._session.closed:
            return self._session
        connector = TCPConnector(limit=1, ssl=False)
        self._session = ClientSession(
            connector=connector,
            timeout=ClientTimeout(total=POLL_TIMEOUT_SECS),
        )
        return self._session

    async def _close_session(self) -> None:
        """Tear down the shared aiohttp session."""
        if self._session is not None and not self._session.closed:
            await self._session.close()
        self._session = None

    def _log_host_status(self, host: str, status: str) -> None:
        """INFO only when a host status label changes."""
        prev = self._host_status.get(host)
        self._host_status[host] = status
        if prev != status:
            logger.info(f"{LOG_TAG} host {host}: {status}" + (f" (was {prev})" if prev else ""))

    def _note_success(self, host: str) -> None:
        """Record a good poll: clear fail streak, refresh OK time, mark online."""
        self._fail_streak[host] = 0
        self._last_ok_mono[host] = time.monotonic()
        self._log_host_status(host, "online")

    def _note_failure(self, host: str, status: str, detail: str) -> None:
        """
        Count a failed poll. INFO status change only after FAIL_HYSTERESIS
        consecutive failures; earlier misses stay DEBUG. When hysteresis
        trips, drop last-OK so health/staleness matches the offline status.
        """
        streak = int(self._fail_streak.get(host, 0)) + 1
        self._fail_streak[host] = streak
        if streak < FAIL_HYSTERESIS:
            logger.debug(
                f"{LOG_TAG} {host} poll miss {streak}/{FAIL_HYSTERESIS}: {detail}"
            )
            return
        self._last_ok_mono.pop(host, None)
        self._log_host_status(host, status)
        logger.warning(f"{LOG_TAG} {host} poll failed: {detail}")

    def _seed_boot_ok(self) -> None:
        """
        Boot grace: treat configured hosts as fresh so health does not
        auto-kill before the first poll_secs window completes.
        """
        now = time.monotonic()
        for host in self._by_host:
            self._last_ok_mono[host] = now
            self._fail_streak[host] = 0

    def _health_ok(self) -> bool:
        """
        True if at least one pollable host has a successful poll within
        3 * poll_secs (boot seed counts until first real poll).

        v1 hosts (Energy Socket) need no token; v2 hosts need a bearer token.
        """
        if not self._by_host:
            return True
        tokens = _load_tokens(self.token_file)
        now = time.monotonic()
        stale_after = self._stale_after_secs()
        any_fresh = False
        for host in self._by_host:
            api = self._api_for_host(host, tokens)
            if api == "v2" and not tokens.get(host):
                self._log_host_status(host, "no_token")
                continue
            if api not in ("v1", "v2"):
                self._log_host_status(host, "no_api")
                continue
            last = self._last_ok_mono.get(host)
            if last is not None and (now - last) <= stale_after:
                any_fresh = True
        return any_fresh

    async def start(self) -> None:
        """Mark bridge process up and start poll loop."""
        hosts = sorted(self._by_host.keys())
        logger.info(
            f"{LOG_TAG} Bridge started (poll_secs={self.poll_secs}, "
            f"stale_after={self._stale_after_secs():.0f}s, "
            f"fail_hysteresis={FAIL_HYSTERESIS}, "
            f"hosts={hosts or '-'}, metrics={len(self.device_map)})"
        )
        await self._ensure_session()
        self._seed_boot_ok()
        self.is_connected = True
        if self._poll_task is None or self._poll_task.done():
            self._poll_task = asyncio.create_task(self._poll_loop())

    async def stop(self) -> None:
        """Stop poll loop and close the shared session."""
        self.is_connected = False
        self._integration_enabled = False
        if self._poll_task and not self._poll_task.done():
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass
        self._poll_task = None
        await self._close_session()
        logger.info(f"{LOG_TAG} Bridge stopped")

    def set_enabled(self, enabled: bool) -> None:
        """Mirror Admin integration enable into the poll gate."""
        was = self._integration_enabled
        self._integration_enabled = bool(enabled)
        if not enabled:
            self.awaiting_enable_poll = False
            return
        if not was and self._health_ok():
            # Readiness check already passed. Ingest on the next loop turn.
            self._wake.set()
            return
        # Handler rejects Admin enable while health is false. If set_enabled
        # is still called after a real miss, hold strikes until that poll returns.
        if not was:
            had_activity = any(self._fail_streak.values()) or bool(self._host_status)
            if had_activity:
                self.awaiting_enable_poll = True
                for host in self._by_host:
                    self._fail_streak[host] = 0
                self._wake.set()

    def apply_reload(self, config: Any) -> None:
        """Hot-reload config map (full CONFIG_RELOAD)."""
        self._apply_config(config)
        # New hosts get boot grace so health does not flap mid-reload.
        now = time.monotonic()
        for host in self._by_host:
            if host not in self._last_ok_mono:
                self._last_ok_mono[host] = now
                self._fail_streak[host] = 0
        logger.info(f"{LOG_TAG} Config reloaded ({len(self.device_map)} metrics)")

    async def ping(self) -> bool:
        """
        Health for HealthMonitor: no live HTTPS.
        True if at least one configured host has a fresh last-OK poll
        (age <= 3 * poll_secs).
        """
        ok = self._health_ok()
        logger.debug(
            f"{LOG_TAG} ping ok={ok} status={dict(self._host_status)} "
            f"last_ok_age="
            + ",".join(
                f"{h}:{(time.monotonic() - t):.0f}s"
                for h, t in sorted(self._last_ok_mono.items())
            )
        )
        return ok

    def _finish_enable_poll(self, ok: bool) -> None:
        """G25: the poll woken by re-enable decides LIVE vs disable. One attempt."""
        if not self.awaiting_enable_poll:
            return
        self.awaiting_enable_poll = False
        if ok:
            return
        self.state_manager.dispatch(
            Event(
                type=EventType.HOMEWIZARD_TOGGLED,
                payload={
                    "enabled": False,
                    "error_msg": "HomeWizard poll failed after re-enable. Integration disabled.",
                },
            )
        )

    async def _poll_loop(self) -> None:
        """Poll forever. Disabled passes are readiness checks (no ingest)."""
        while True:
            try:
                # Drop a wake that arrived before this pass. A wake during the
                # GET means enable landed mid-probe: loop again and ingest.
                self._wake.clear()
                ingest = self._integration_enabled
                ok = await self._poll_once(ingest=ingest)
                if ingest:
                    self._finish_enable_poll(ok)
                if self._wake.is_set():
                    continue
                try:
                    await asyncio.wait_for(
                        self._wake.wait(),
                        timeout=max(5.0, float(self.poll_secs)),
                    )
                except asyncio.TimeoutError:
                    pass
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                logger.error(f"{LOG_TAG} Poll loop error: {exc}")
                self._finish_enable_poll(False)

    async def _poll_once(self, ingest: bool = True) -> bool:
        """
        Poll each included host. True if any host answered HTTP 200.

        v2: HTTPS /api/measurement + bearer token.
        v1: HTTP /api/v1/data (Energy Socket Local API, no token).

        ingest True stores mapped fields. ingest False is the disabled
        readiness check: same GET, last-OK / fail streak updated, no metrics.
        """
        if not self._by_host:
            return False
        tokens = _load_tokens(self.token_file)
        session = await self._ensure_session()
        any_ok = False
        for host, metrics in self._by_host.items():
            api = self._api_for_host(host, tokens)
            measurement: Any = None
            async with self._host_lock(host):
                try:
                    if api == "v1":
                        async with session.get(
                            f"http://{host}/api/v1/data",
                            timeout=ClientTimeout(total=POLL_TIMEOUT_SECS),
                        ) as res:
                            body = await res.text()
                            if res.status != 200:
                                self._note_failure(
                                    host,
                                    f"http_{res.status}",
                                    f"v1 data HTTP {res.status}",
                                )
                                continue
                            measurement = json.loads(body)
                    elif api == "v2":
                        token = tokens.get(host)
                        if not token:
                            self._log_host_status(host, "no_token")
                            logger.warning(
                                f"{LOG_TAG} No token for {host} - pair the device"
                            )
                            continue
                        async with session.get(
                            f"https://{host}/api/measurement",
                            headers={
                                "Authorization": f"Bearer {token}",
                                "X-Api-Version": "2",
                                "Accept": "application/json",
                            },
                            ssl=False,
                            timeout=ClientTimeout(total=POLL_TIMEOUT_SECS),
                        ) as res:
                            body = await res.text()
                            if res.status != 200:
                                self._note_failure(
                                    host,
                                    f"http_{res.status}",
                                    f"measurement HTTP {res.status}",
                                )
                                continue
                            measurement = json.loads(body)
                    else:
                        self._log_host_status(host, "no_api")
                        logger.warning(
                            f"{LOG_TAG} {host}: no api version (pair again / set api: v1|v2)"
                        )
                        continue
                except Exception as exc:
                    exc_name = type(exc).__name__
                    detail = str(exc).strip() or exc_name
                    self._note_failure(
                        host,
                        f"offline ({exc_name})",
                        detail,
                    )
                    continue
            if not isinstance(measurement, dict):
                self._note_failure(host, "bad_json", "measurement JSON not an object")
                continue
            self._note_success(host)
            any_ok = True
            if not ingest:
                continue
            for idx, field, name, dtype in metrics:
                value = extract_measurement_field(measurement, field)
                if value is None:
                    continue
                self._dispatch_metric(idx, value, name, dtype)
        # Steady-state success summary every poll_secs - DEBUG only
        logger.debug(
            f"{LOG_TAG} {'poll' if ingest else 'ready-check'} done any_ok={any_ok} "
            f"hosts={dict(self._host_status)}"
        )
        if self._integration_enabled:
            self.is_connected = self._health_ok()
        return any_ok

    def _dispatch_metric(
        self,
        idx: int,
        value: float,
        name: str,
        dtype: str,
    ) -> None:
        """Push one metric into WanOS bus."""
        sm = self.state_manager
        if dtype == "power":
            sm.dispatch(
                Event(
                    type=EventType.POWER_UPDATED,
                    payload={
                        "idx": idx,
                        "value": float(value),
                        "device_type": "power",
                        "origin": "homewizard",
                        "name": name,
                    },
                )
            )
            return
        # energy / fluid / sensor — store absolute reading
        sm.dispatch(
            Event(
                type=EventType.HOMEWIZARD_METRIC,
                payload={
                    "idx": idx,
                    "value": float(value),
                    "device_type": dtype,
                    "origin": "homewizard",
                    "name": name,
                },
            )
        )

    async def pair(self, host: str) -> Dict[str, Any]:
        """In-page pair: v1 Local API probe, else v2 button-press token."""
        return await pair_host(host, token_file=self.token_file)

    async def scan(self, mode: str) -> Dict[str, Any]:
        """
        Discover HomeWizard hosts (mdns or sweep). Does not write the include file.

        mDNS uses system avahi-browse (Shelly pattern) — not Python zeroconf.
        Sweep probes API v2 then v1 (scout-aligned). Energy Sockets (v1) are includable.
        """
        mode_l = (mode or "mdns").strip().lower()
        errors: List[str] = []
        raw_rows: List[Dict[str, str]] = []
        if mode_l == "sweep":
            raw_rows, sweep_errs = await self._scan_sweep()
            errors.extend(sweep_errs)
        elif mode_l == "mdns":
            ips, err = await self._avahi_ips()
            if err:
                errors.append(err)
            if ips:
                raw_rows = await self._probe_hosts(ips)
        else:
            return {"devices": [], "errors": ["mode must be mdns or sweep"]}

        tokens = _load_tokens(self.token_file)
        devices: List[Dict[str, Any]] = []
        # Dedicated session for enrich (do not use poll connector limit=1).
        timeout = ClientTimeout(total=POLL_TIMEOUT_SECS)
        async with ClientSession(timeout=timeout) as session:
            for row in raw_rows:
                host = str(row.get("ip") or row.get("host") or "").strip()
                if not host:
                    continue
                product_type = str(row.get("product_type") or "")
                product_name = str(row.get("product_name") or "")
                serial = str(row.get("serial") or "")
                row_api = normalize_api(row.get("api"), product_type)
                token = tokens.get(host)
                paired = bool(token)
                api = row_api or ("v2" if token else "")
                fields: List[Dict[str, Any]] = []
                if token:
                    api = "v2"
                    try:
                        info = await fetch_device_info(session, host, token)
                        if info.get("product_type"):
                            product_type = info["product_type"]
                        if info.get("product_name"):
                            product_name = info["product_name"]
                        if info.get("serial"):
                            serial = info["serial"]
                        for fr in await measure_fields(host, token):
                            fields.append({
                                "field": fr["field"],
                                "type": fr["type"],
                                "label": fr.get("label") or fr["field"],
                                "name": "",
                                "included": False,
                                "idx": None,
                            })
                    except Exception as exc:
                        errors.append(f"{host}: {exc}")
                elif row_api == "v1" or is_socket_product(product_type):
                    # v1 Energy Socket: offer /api/v1/data fields when Local API answers.
                    try:
                        v1_fields = await measure_fields_v1(host)
                        if v1_fields:
                            api = "v1"
                            paired = True
                            if not product_type:
                                product_type = "HWE-SKT"
                            if not product_name:
                                product_name = "Energy Socket"
                            for fr in v1_fields:
                                fields.append({
                                    "field": fr["field"],
                                    "type": fr["type"],
                                    "label": fr.get("label") or fr["field"],
                                    "name": "",
                                    "included": False,
                                    "idx": None,
                                })
                    except Exception as exc:
                        errors.append(f"{host}: {exc}")
                devices.append({
                    "device_id": host,
                    "host": host,
                    "product_type": product_type,
                    "product_name": product_name,
                    "serial": serial,
                    "api": api,
                    "allowed": product_allowed(product_type),
                    "paired": paired,
                    "fields": fields,
                })
        devices.sort(key=lambda d: str(d.get("host") or ""))
        return {"devices": devices, "errors": errors}

    async def _avahi_ips(self) -> Tuple[List[str], Optional[str]]:
        """
        One-shot avahi-browse for HomeWizard service types (Shelly pattern).

        Needs avahi-utils + running avahi-daemon on the Pi.
        """
        found: List[str] = []
        seen: Set[str] = set()
        last_err: Optional[str] = None
        for service in AVAHI_SERVICES:
            try:
                proc = await asyncio.create_subprocess_exec(
                    "avahi-browse",
                    "-t",
                    "-r",
                    "-p",
                    service,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
            except FileNotFoundError:
                return [], (
                    "avahi-browse not found. Install avahi-utils and start avahi-daemon."
                )
            try:
                stdout, stderr = await asyncio.wait_for(
                    proc.communicate(),
                    timeout=AVAHI_TIMEOUT_SECS,
                )
            except asyncio.TimeoutError:
                proc.kill()
                last_err = f"avahi-browse timed out ({service})"
                continue
            text = (stdout or b"").decode("utf-8", errors="replace")
            ips = parse_avahi_browse(text)
            if proc.returncode not in (0, None) and not ips:
                err = (stderr or b"").decode("utf-8", errors="replace").strip()
                last_err = err or f"avahi-browse exited {proc.returncode} ({service})"
                continue
            for ip in ips:
                if ip not in seen:
                    seen.add(ip)
                    found.append(ip)
        if not found:
            return [], last_err or (
                "mDNS found no _homewizard._tcp / _hwenergy._tcp devices"
            )
        return found, None

    async def _probe_one_host(
        self,
        session: ClientSession,
        host: str,
    ) -> Optional[Dict[str, str]]:
        """
        Scout-aligned probe: HTTPS v2 (/api -> 401), else HTTP v1 product JSON.
        """
        try:
            async with session.get(
                f"https://{host}/api",
                ssl=False,
                timeout=ClientTimeout(total=SWEEP_PROBE_TIMEOUT_SECS),
            ) as res:
                if res.status == 401:
                    return {
                        "ip": host,
                        "api": "v2",
                        "product_type": "",
                        "product_name": "",
                        "serial": "",
                    }
        except Exception:
            pass
        try:
            async with session.get(
                f"http://{host}/api",
                timeout=ClientTimeout(total=SWEEP_PROBE_TIMEOUT_SECS),
            ) as res:
                if res.status != 200:
                    return None
                data = await res.json(content_type=None)
                if not isinstance(data, dict):
                    return None
                if not (
                    data.get("product_type")
                    or data.get("product_name")
                    or data.get("serial")
                ):
                    return None
                return {
                    "ip": host,
                    "api": "v1",
                    "product_type": str(data.get("product_type") or ""),
                    "product_name": str(data.get("product_name") or ""),
                    "serial": str(data.get("serial") or ""),
                }
        except Exception:
            return None

    async def _probe_hosts(self, hosts: List[str]) -> List[Dict[str, str]]:
        """Probe a host list for HomeWizard API v1/v2 (own session, not poll limit=1)."""
        sem = asyncio.Semaphore(SWEEP_CONCURRENCY)
        found: Dict[str, Dict[str, str]] = {}
        timeout = ClientTimeout(total=SWEEP_PROBE_TIMEOUT_SECS)

        async with ClientSession(timeout=timeout) as session:

            async def probe(host: str) -> None:
                async with sem:
                    row = await self._probe_one_host(session, host)
                    if row is not None:
                        found[host] = row

            await asyncio.gather(*(probe(h) for h in hosts))
        return [found[k] for k in sorted(found.keys())]

    async def _scan_sweep(self) -> Tuple[List[Dict[str, str]], List[str]]:
        """Sweep Pi subnets for HomeWizard API v1 and v2 (scout-aligned timeouts)."""
        errors: List[str] = []
        try:
            proc = await asyncio.create_subprocess_exec(
                "ip",
                "-4",
                "-o",
                "addr",
                "show",
                "scope",
                "global",
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
        except FileNotFoundError:
            return [], ["ip command not found"]
        try:
            stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=5.0)
        except asyncio.TimeoutError:
            proc.kill()
            return [], ["ip addr timed out"]
        text = (stdout or b"").decode("utf-8", errors="replace")
        if proc.returncode not in (0, None) and not text:
            errors.append(
                "ip -4 -o addr failed: "
                + (stderr or b"").decode("utf-8", errors="replace")[:200]
            )
            return [], errors

        hosts = hosts_from_ip_addr(text)
        if not hosts:
            errors.append("No IPv4 subnet hosts to sweep.")
            return [], errors

        rows = await self._probe_hosts(hosts)
        if not rows:
            errors.append("Subnet sweep found no HomeWizard devices.")
        return rows, errors
