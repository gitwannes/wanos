# --- file: integrations/homewizard_map.py ---
"""
HomeWizard include-map helpers (G17 + G17b).

UI-owned file: config_homewizard.auto.yaml
Band 81000-81999. P1 / kWh (v2) + Energy Sockets (v1 Local API).
"""

from __future__ import annotations

import asyncio
import ipaddress
import json
import re
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from loguru import logger

LOG_TAG = "[HomeWizard]"
CONFIG_FILENAME = "config_homewizard.auto.yaml"
IDX_LO = 81000
IDX_HI = 81999
DEFAULT_TOKEN_FILE = Path.home() / ".config" / "wanos" / "homewizard_tokens.json"
PAIR_RETRY_SECS = 2.0
PAIR_TIMEOUT_SECS = 120.0
MDNS_V2 = "_homewizard._tcp.local."
MDNS_V1 = "_hwenergy._tcp.local."
SWEEP_CONCURRENCY = 64

# History kind + unit for dynamic meta (Shelly-style).
TYPE_HISTORY: Dict[str, Tuple[str, str]] = {
    "power": ("power", "W"),
    "energy": ("energy", "Wh"),
    "fluid": ("fluid", "m3"),
    "sensor": ("host", ""),
}

_IP_ADDR_RE = re.compile(r"\binet\s+(\d+\.\d+\.\d+\.\d+)/(\d+)\b")


def config_path(root: Optional[Path] = None) -> Path:
    """Absolute path of the UI-owned include file."""
    base = root if root is not None else Path(__file__).resolve().parent.parent
    return base / CONFIG_FILENAME


def product_allowed(product_type: str) -> bool:
    """
    Includable product types: P1, kWh/PV meters, Energy Sockets (G17b).

    Live Wi-Fi kWh meters often report SDM230-wifi / SDM630-wifi (not HWE-KWH*).
    """
    pt = (product_type or "").strip().upper()
    if not pt:
        return False
    if pt.startswith("HWE-P1"):
        return True
    if pt.startswith("HWE-KWH"):
        return True
    if pt.startswith("SDM230") or pt.startswith("SDM630"):
        return True
    if pt.startswith("HWE-SKT") or "SOCKET" in pt:
        return True
    return False


def is_socket_product(product_type: str) -> bool:
    """True for Energy Socket product ids."""
    pt = (product_type or "").strip().upper()
    return pt.startswith("HWE-SKT") or "SOCKET" in pt


def normalize_api(value: Any, product_type: str = "") -> str:
    """Return 'v1' | 'v2' | ''."""
    api = str(value or "").strip().lower()
    if api in ("v1", "v2"):
        return api
    if is_socket_product(product_type):
        return "v1"
    return ""


def suggest_type(field: str, unit: Optional[str] = None) -> str:
    """Heuristic WanOS product type for a measurement field."""
    key = (field or "").lower()
    u = (unit or "").lower()
    if "power_w" in key or key.endswith("_w") or u in ("w", "watt", "watts"):
        return "power"
    if "kwh" in key or u in ("kwh", "wh"):
        return "energy"
    if "liter" in key or "m3" in key or "gas" in key or u in ("m3", "m^3", "l", "lpm"):
        return "fluid"
    return "sensor"


def field_unit(field: str, dtype: str) -> str:
    """Display / history unit for a field."""
    kind_unit = TYPE_HISTORY.get(dtype)
    if kind_unit and dtype != "sensor":
        return kind_unit[1]
    f = (field or "").lower()
    if f.endswith("_v") or "voltage" in f:
        return "V"
    if f.endswith("_a") or "current" in f:
        return "A"
    if "frequency" in f or f.endswith("_hz"):
        return "Hz"
    if "apparent" in f or f.endswith("_va"):
        return "VA"
    if "reactive" in f or f.endswith("_var"):
        return "VAR"
    if "power_factor" in f:
        return ""
    return ""


def history_kind(dtype: str) -> str:
    """sensor-history kind for a HomeWizard type."""
    return TYPE_HISTORY.get(dtype, ("host", ""))[0]


def _as_int(value: Any) -> Optional[int]:
    """Parse an optional int."""
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _device_mapping(config: Any) -> Dict[str, Any]:
    """devices dict from HomeWizardConfig or raw tree."""
    if config is None:
        return {}
    if isinstance(config, dict):
        devices = config.get("devices")
        return devices if isinstance(devices, dict) else {}
    devices = getattr(config, "devices", None)
    if isinstance(devices, dict):
        return {str(k): (v.model_dump() if hasattr(v, "model_dump") else v) for k, v in devices.items()}
    return {}


def iter_included(config: Any) -> List[Dict[str, Any]]:
    """Included fields with idx — one row per metric for bridge / metadata."""
    out: List[Dict[str, Any]] = []
    for device_id, dev in _device_mapping(config).items():
        if not isinstance(dev, dict):
            continue
        host = str(dev.get("host") or device_id or "").strip()
        fields = dev.get("fields") or {}
        if not isinstance(fields, dict):
            continue
        for field, node in fields.items():
            if not isinstance(node, dict) or not node.get("included"):
                continue
            idx = _as_int(node.get("idx"))
            if idx is None:
                continue
            dtype = str(node.get("type") or "sensor").strip().lower()
            if dtype not in ("power", "energy", "fluid", "sensor"):
                dtype = "sensor"
            product_type = str(dev.get("product_type") or "")
            out.append({
                "idx": idx,
                "host": host,
                "field": str(field),
                "name": str(node.get("name") or field),
                "type": dtype,
                "device_id": str(device_id),
                "product_type": product_type,
                "api": normalize_api(dev.get("api"), product_type),
            })
    return out


def public_devices(config: Any) -> List[Dict[str, Any]]:
    """Saved include map as a list the include page can edit."""
    out: List[Dict[str, Any]] = []
    for device_id, dev in _device_mapping(config).items():
        if not isinstance(dev, dict):
            continue
        fields_out: List[Dict[str, Any]] = []
        fields = dev.get("fields") or {}
        if isinstance(fields, dict):
            for field in sorted(fields.keys()):
                node = fields.get(field)
                if not isinstance(node, dict):
                    continue
                fields_out.append({
                    "field": str(field),
                    "name": str(node.get("name") or ""),
                    "type": str(node.get("type") or "sensor"),
                    "included": bool(node.get("included")),
                    "idx": _as_int(node.get("idx")),
                })
        host = str(dev.get("host") or device_id or "")
        product_type = str(dev.get("product_type") or "")
        api = normalize_api(dev.get("api"), product_type)
        out.append({
            "device_id": str(device_id),
            "host": host,
            "product_type": product_type,
            "product_name": str(dev.get("product_name") or ""),
            "serial": str(dev.get("serial") or ""),
            "api": api,
            "allowed": product_allowed(product_type),
            "paired": None,
            "fields": fields_out,
        })
    out.sort(key=lambda row: str(row.get("host") or row.get("device_id") or ""))
    return out


def _collect_idx_owners(devices: Dict[str, Any]) -> Dict[int, str]:
    """idx -> device_id/field owner key for included fields only (G29)."""
    owners: Dict[int, str] = {}
    for device_id, dev in devices.items():
        if not isinstance(dev, dict):
            continue
        fields = dev.get("fields") or {}
        if not isinstance(fields, dict):
            continue
        for field, node in fields.items():
            if not isinstance(node, dict) or not node.get("included"):
                continue
            idx = _as_int(node.get("idx"))
            if idx is None:
                continue
            owners[idx] = f"{device_id}/{field}"
    return owners


def _alloc_idx(owners: Dict[int, str], owner_key: str) -> int:
    """Next free idx in 81000-81999."""
    for idx in range(IDX_LO, IDX_HI + 1):
        if idx not in owners:
            owners[idx] = owner_key
            return idx
    raise ValueError(f"HomeWizard idx band {IDX_LO}-{IDX_HI} is full")


def build_saved_tree(existing: Any, posted: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Merge an include-page save onto the stored map.

    G29: untick drops idx and clears the friendly name. Re-tick allocates the
    lowest free idx in 81000-81999. Devices omitted from the post stay on disk.
    """
    from core.config import HomeWizardConfig

    if hasattr(existing, "model_dump"):
        tree = existing.model_dump()
    elif isinstance(existing, dict):
        tree = {
            "poll_secs": float(existing.get("poll_secs") or 60.0),
            "token_file": existing.get("token_file"),
            "devices": dict(existing.get("devices") or {}),
            "device_map": {},
        }
    else:
        tree = {"poll_secs": 60.0, "devices": {}, "device_map": {}}

    devices = tree.setdefault("devices", {})
    if not isinstance(devices, dict):
        devices = {}
        tree["devices"] = devices
    tree["device_map"] = {}
    owners = _collect_idx_owners(devices)

    for dev in posted:
        if not isinstance(dev, dict):
            raise ValueError("device row is not an object")
        host = str(dev.get("host") or "").strip()
        if not host:
            raise ValueError("host is empty")
        # Stable map key is always the LAN host (not serial).
        device_id = host
        product_type = str(dev.get("product_type") or "").strip()
        if not product_allowed(product_type):
            # Allow keeping a disk row that was already saved; reject new includes.
            existing_slot = devices.get(device_id)
            has_included = False
            posted_fields = dev.get("fields") or []
            if isinstance(posted_fields, list):
                has_included = any(
                    isinstance(f, dict) and f.get("included") for f in posted_fields
                )
            if has_included and not isinstance(existing_slot, dict):
                raise ValueError(
                    f"{host}: product_type {product_type or '(unknown)'} is not "
                    "includable yet (P1 / kWh only; sockets later)"
                )
            if has_included and isinstance(existing_slot, dict):
                prev_pt = str(existing_slot.get("product_type") or "")
                if not product_allowed(prev_pt) and not product_allowed(product_type):
                    raise ValueError(
                        f"{host}: product_type {product_type or prev_pt or '(unknown)'} "
                        "is not includable yet"
                    )
        slot = devices.get(device_id)
        if not isinstance(slot, dict):
            slot = {"fields": {}}
            devices[device_id] = slot
        slot["host"] = host
        slot["product_type"] = product_type or str(slot.get("product_type") or "")
        slot["product_name"] = str(dev.get("product_name") or slot.get("product_name") or "")
        slot["serial"] = str(dev.get("serial") or slot.get("serial") or "")
        api = normalize_api(
            dev.get("api") if dev.get("api") not in (None, "") else slot.get("api"),
            slot["product_type"],
        )
        if api:
            slot["api"] = api
        elif "api" not in slot:
            slot["api"] = ""
        fields = slot.setdefault("fields", {})
        if not isinstance(fields, dict):
            fields = {}
            slot["fields"] = fields
        posted_fields = dev.get("fields") or []
        if not isinstance(posted_fields, list):
            raise ValueError(f"{device_id}: fields must be a list")
        for row in posted_fields:
            if not isinstance(row, dict):
                raise ValueError(f"{device_id}: field row is not an object")
            field = str(row.get("field") or "").strip()
            if not field:
                raise ValueError(f"{device_id}: field name is empty")
            included = bool(row.get("included"))
            label = str(row.get("name") or "").strip()
            dtype = str(row.get("type") or suggest_type(field)).strip().lower()
            if dtype not in ("power", "energy", "fluid", "sensor"):
                dtype = "sensor"
            if included and not label:
                raise ValueError(f"{device_id} {field}: friendly name is required")
            if included and not product_allowed(slot.get("product_type") or ""):
                raise ValueError(
                    f"{host}: cannot include fields — product type not allowed yet"
                )
            prev = fields.get(field) if isinstance(fields.get(field), dict) else {}
            owner_key = f"{device_id}/{field}"
            if not included:
                # G29: drop identity on Save. Re-tick before Save never reaches here
                # with included false.
                prev_idx = _as_int(prev.get("idx"))
                if prev_idx is not None and owners.get(prev_idx) == owner_key:
                    owners.pop(prev_idx, None)
                fields[field] = {
                    "name": "",
                    "type": dtype,
                    "included": False,
                    "idx": None,
                }
                continue
            idx = _as_int(prev.get("idx"))
            if idx is not None and owners.get(idx) not in (None, owner_key):
                raise ValueError(f"idx {idx} is already used by {owners.get(idx)}")
            if idx is None:
                idx = _alloc_idx(owners, owner_key)
            else:
                owners[idx] = owner_key
            fields[field] = {
                "name": label,
                "type": dtype,
                "included": True,
                "idx": idx,
            }
    HomeWizardConfig.model_validate(tree)
    return tree


def dump_homewizard_yaml(tree: Dict[str, Any]) -> str:
    """File body for config_homewizard.auto.yaml. Header stays ASCII."""
    import yaml

    body = yaml.safe_dump(
        {"homewizard": {
            "poll_secs": float(tree.get("poll_secs") or 60.0),
            "devices": tree.get("devices") or {},
        }},
        sort_keys=False,
        allow_unicode=True,
    )
    return (
        "# --- file: config_homewizard.auto.yaml ---\n"
        "# UI-owned HomeWizard include map (G17).\n"
        "# G29: untick+Save drops idx and friendly name. Re-tick gets the\n"
        "# lowest free idx in 81000-81999 and a new entity_id.\n"
        "# P1/kWh = api v2 (+ token). Energy Sockets = api v1 (Local API, no token).\n"
        + body
    )


def write_homewizard_file(tree: Dict[str, Any], root: Optional[Path] = None) -> Path:
    """Validate and write the include file."""
    from core.config import HomeWizardConfig

    HomeWizardConfig.model_validate(tree)
    path = config_path(root)
    path.write_text(dump_homewizard_yaml(tree), encoding="utf-8")
    return path


def legacy_map_to_devices(device_map: Dict[Any, Any]) -> Dict[str, Any]:
    """Convert flat G10 device_map into host-centric devices."""
    devices: Dict[str, Any] = {}
    for idx_key, node in (device_map or {}).items():
        idx = _as_int(idx_key)
        if idx is None:
            continue
        if hasattr(node, "model_dump"):
            node = node.model_dump()
        if not isinstance(node, dict):
            continue
        host = str(node.get("host") or "").strip()
        field = str(node.get("field") or "").strip()
        if not host or not field:
            continue
        slot = devices.setdefault(
            host,
            {
                "host": host,
                "product_type": "",
                "product_name": "",
                "serial": "",
                "fields": {},
            },
        )
        dtype = str(node.get("type") or suggest_type(field)).strip().lower()
        if dtype not in ("power", "energy", "fluid", "sensor"):
            dtype = "sensor"
        slot["fields"][field] = {
            "name": str(node.get("name") or field),
            "type": dtype,
            "included": True,
            "idx": idx,
        }
    # Guess product types from known site hosts / field shapes.
    for host, slot in devices.items():
        fields = slot.get("fields") or {}
        if any(str(k).startswith("power_l") for k in fields):
            slot["product_type"] = slot.get("product_type") or "HWE-P1"
            slot["product_name"] = slot.get("product_name") or "P1 Meter"
        elif any("frequency" in str(k) or "power_factor" in str(k) for k in fields):
            slot["product_type"] = slot.get("product_type") or "HWE-KWH1"
            slot["product_name"] = slot.get("product_name") or "kWh Meter"
        else:
            slot["product_type"] = slot.get("product_type") or "HWE-P1"
    return devices


def _strip_device_map_from_config_yaml(runtime_yaml_path: Path) -> bool:
    """
    Remove homewizard.device_map from config.yaml while keeping other keys.

    Line-based so comments outside the map block survive. Returns True if changed.
    """
    text = runtime_yaml_path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    out: List[str] = []
    in_hw = False
    in_map = False
    hw_indent = 0
    map_indent = 0
    changed = False
    for line in lines:
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        if re.match(r"^homewizard:\s*$", line.rstrip("\n")):
            in_hw = True
            hw_indent = indent
            in_map = False
            out.append(line)
            continue
        if in_hw and indent <= hw_indent and stripped and not stripped.startswith("#"):
            # Left the homewizard block.
            in_hw = False
            in_map = False
        if in_hw and re.match(r"^device_map:\s*$", stripped.rstrip("\n")):
            in_map = True
            map_indent = indent
            changed = True
            continue
        if in_map:
            if indent > map_indent or (stripped.startswith("#") and indent > map_indent):
                continue
            if stripped.strip() == "" and indent >= map_indent:
                continue
            # End of device_map (sibling key or blank leave).
            in_map = False
            if indent > hw_indent and re.match(r"^\w", stripped):
                out.append(line)
                continue
            if indent <= hw_indent:
                in_hw = indent == hw_indent and bool(re.match(r"^\w", stripped)) is False
            out.append(line)
            continue
        out.append(line)
    if changed:
        runtime_yaml_path.write_text("".join(out), encoding="utf-8")
    return changed


def maybe_migrate_legacy_device_map(
    runtime_yaml_path: Path,
    homewizard_yaml_path: Path,
    hw_runtime: Dict[str, Any],
    homewizard_data: Dict[str, Any],
) -> Dict[str, Any]:
    """
    One-shot: if config.yaml still has device_map and auto file has no devices,
    write auto file and strip YAML map.

    TEMP: list for docs/todo/temp_code_to_remove.md (G17 migrator).
    """
    legacy = hw_runtime.get("device_map") if isinstance(hw_runtime, dict) else None
    if not isinstance(legacy, dict) or not legacy:
        return homewizard_data
    devices = homewizard_data.get("devices")
    if isinstance(devices, dict) and devices:
        # Auto file already authoritative; still strip stale YAML map.
        if _strip_device_map_from_config_yaml(runtime_yaml_path):
            logger.info(f"{LOG_TAG} Stripped legacy homewizard.device_map from config.yaml")
        return homewizard_data

    converted = legacy_map_to_devices(legacy)
    if not converted:
        return homewizard_data
    tree = {
        "poll_secs": float(homewizard_data.get("poll_secs") or hw_runtime.get("poll_secs") or 60.0),
        "devices": converted,
        "device_map": {},
    }
    write_homewizard_file(tree, root=runtime_yaml_path.parent)
    homewizard_data["devices"] = converted
    homewizard_data["device_map"] = {}
    if _strip_device_map_from_config_yaml(runtime_yaml_path):
        logger.info(
            f"{LOG_TAG} Migrated {len(legacy)} device_map rows -> {CONFIG_FILENAME}"
        )
    return homewizard_data


def load_tokens(path: Path) -> Dict[str, str]:
    """Read host -> bearer token map."""
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        logger.warning(f"{LOG_TAG} Could not read token file {path}: {exc}")
        return {}
    if not isinstance(data, dict):
        return {}
    out: Dict[str, str] = {}
    for host, token in data.items():
        if isinstance(host, str) and isinstance(token, str) and token.strip():
            out[host.strip()] = token.strip()
    return out


def save_tokens(path: Path, tokens: Dict[str, str]) -> None:
    """Write host -> token map."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(tokens, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def _v2_headers(token: Optional[str] = None) -> Dict[str, str]:
    """Headers for HomeWizard Local API v2."""
    headers = {"X-Api-Version": "2", "Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


async def probe_v1_local_api(host: str) -> Dict[str, Any]:
    """
    G17b: v1 "pair" = Local API probe (no button, no token).

    Tries HTTP /api then /api/v1/data. Pass if either succeeds.
    """
    from aiohttp import ClientSession, ClientTimeout

    host = (host or "").strip()
    product_type = ""
    product_name = ""
    serial = ""
    data_payload: Dict[str, Any] = {}
    api_ok = False
    data_ok = False
    timeout = ClientTimeout(total=5)
    async with ClientSession() as session:
        try:
            async with session.get(
                f"http://{host}/api",
                timeout=timeout,
            ) as res:
                if res.status == 200:
                    raw = await res.json(content_type=None)
                    if isinstance(raw, dict) and (
                        raw.get("product_type")
                        or raw.get("product_name")
                        or raw.get("serial")
                    ):
                        api_ok = True
                        product_type = str(raw.get("product_type") or "")
                        product_name = str(raw.get("product_name") or "")
                        serial = str(raw.get("serial") or "")
        except Exception:
            pass
        try:
            async with session.get(
                f"http://{host}/api/v1/data",
                timeout=timeout,
            ) as res:
                if res.status == 200:
                    raw = await res.json(content_type=None)
                    if isinstance(raw, dict):
                        data_ok = True
                        data_payload = raw
        except Exception:
            pass
    if not api_ok and not data_ok:
        return {"ok": False, "error": "v1 Local API not reachable (/api and /api/v1/data)"}
    if not product_type and not product_name:
        product_type = "HWE-SKT"
        product_name = "Energy Socket"
    fields = _flatten_measurement(data_payload) if data_payload else []
    return {
        "ok": True,
        "api": "v1",
        "token_saved": False,
        "host": host,
        "product_type": product_type,
        "product_name": product_name,
        "serial": serial,
        "allowed": product_allowed(product_type),
        "fields": fields,
        "error": None,
    }


async def pair_host(
    host: str,
    token_file: Optional[Path] = None,
    user_name: str = "wanos",
    timeout_secs: float = PAIR_TIMEOUT_SECS,
) -> Dict[str, Any]:
    """
    Pair a host: v1 Local API probe first; else v2 button-press token.

    Returns {ok, api, token_saved, product_type, product_name, serial, fields?, error}.
    """
    from aiohttp import ClientSession, ClientTimeout

    host = (host or "").strip()
    if not host:
        return {"ok": False, "error": "host is empty"}

    # G17b: Energy Socket / v1 — no button. Prefer this when Local API answers.
    v1 = await probe_v1_local_api(host)
    if v1.get("ok"):
        return v1

    path = token_file or DEFAULT_TOKEN_FILE
    local_name = user_name if user_name.startswith("local/") else f"local/{user_name}"
    url = f"https://{host}/api/user"
    deadline = time.monotonic() + float(timeout_secs)
    last_err = str(v1.get("error") or "no response")
    timeout = ClientTimeout(total=5)
    async with ClientSession() as session:
        while time.monotonic() < deadline:
            try:
                async with session.post(
                    url,
                    json={"name": local_name},
                    headers=_v2_headers(),
                    ssl=False,
                    timeout=timeout,
                ) as res:
                    body_text = await res.text()
                    if res.status == 403:
                        last_err = "button not pressed yet (403)"
                        await asyncio.sleep(PAIR_RETRY_SECS)
                        continue
                    if res.status != 200:
                        last_err = f"HTTP {res.status}: {body_text[:200]}"
                        await asyncio.sleep(PAIR_RETRY_SECS)
                        continue
                    try:
                        payload = json.loads(body_text)
                    except json.JSONDecodeError:
                        last_err = f"non-JSON body: {body_text[:200]}"
                        await asyncio.sleep(PAIR_RETRY_SECS)
                        continue
                    token = str(payload.get("token") or "").strip()
                    if not token:
                        last_err = f"no token in response: {payload}"
                        await asyncio.sleep(PAIR_RETRY_SECS)
                        continue
                    tokens = load_tokens(path)
                    tokens[host] = token
                    save_tokens(path, tokens)
                    info = await fetch_device_info(session, host, token)
                    product_type = str(info.get("product_type") or "")
                    return {
                        "ok": True,
                        "api": "v2",
                        "token_saved": True,
                        "host": host,
                        "product_type": product_type,
                        "product_name": info.get("product_name") or "",
                        "serial": info.get("serial") or "",
                        "allowed": product_allowed(product_type),
                        "error": None,
                    }
            except Exception as exc:
                last_err = str(exc)
                await asyncio.sleep(PAIR_RETRY_SECS)
    return {
        "ok": False,
        "token_saved": False,
        "host": host,
        "error": f"Pair timed out after {int(timeout_secs)}s (last: {last_err})",
    }


async def fetch_device_info(session: Any, host: str, token: str) -> Dict[str, str]:
    """GET /api with bearer token."""
    from aiohttp import ClientTimeout

    try:
        async with session.get(
            f"https://{host}/api",
            headers=_v2_headers(token),
            ssl=False,
            timeout=ClientTimeout(total=8),
        ) as res:
            if res.status != 200:
                return {}
            data = await res.json(content_type=None)
            if not isinstance(data, dict):
                return {}
            return {
                "product_type": str(data.get("product_type") or ""),
                "product_name": str(data.get("product_name") or ""),
                "serial": str(data.get("serial") or ""),
            }
    except Exception:
        return {}


def _is_numeric_sample(val: Any) -> bool:
    """True if val can be stored as a WanOS float metric."""
    if isinstance(val, bool) or val is None:
        return False
    if isinstance(val, (int, float)):
        return True
    try:
        float(val)
        return True
    except (TypeError, ValueError):
        return False


def _flatten_measurement(meas: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Measurement fields offered on the include page (numeric keys only)."""
    data = dict(meas)
    external = data.pop("external", None)
    data.pop("external_devices", None)
    rows: List[Dict[str, Any]] = []
    for key in sorted(data.keys()):
        val = data[key]
        if val is None or isinstance(val, (dict, list)):
            continue
        if not _is_numeric_sample(val):
            continue
        dtype = suggest_type(str(key))
        rows.append({
            "field": str(key),
            "type": dtype,
            "label": str(key),
            "sample": val,
        })
    if isinstance(external, list):
        for item in external:
            if not isinstance(item, dict):
                continue
            etype = item.get("type")
            if not etype:
                continue
            if not _is_numeric_sample(item.get("value")):
                continue
            field = f"external.{etype}"
            dtype = suggest_type(str(etype), str(item.get("unit") or ""))
            rows.append({
                "field": field,
                "type": dtype,
                "label": field,
                "sample": item.get("value"),
            })
    return rows


async def measure_fields(host: str, token: str) -> List[Dict[str, Any]]:
    """GET /api/measurement (v2) and flatten to field rows."""
    from aiohttp import ClientSession, ClientTimeout

    async with ClientSession() as session:
        async with session.get(
            f"https://{host}/api/measurement",
            headers=_v2_headers(token),
            ssl=False,
            timeout=ClientTimeout(total=15),
        ) as res:
            body = await res.text()
            if res.status != 200:
                raise RuntimeError(f"measurement HTTP {res.status}: {body[:200]}")
            data = json.loads(body)
            if not isinstance(data, dict):
                raise RuntimeError("measurement JSON not an object")
            return _flatten_measurement(data)


async def measure_fields_v1(host: str) -> List[Dict[str, Any]]:
    """GET http://host/api/v1/data and flatten numeric fields."""
    from aiohttp import ClientSession, ClientTimeout

    async with ClientSession() as session:
        async with session.get(
            f"http://{host}/api/v1/data",
            timeout=ClientTimeout(total=8),
        ) as res:
            body = await res.text()
            if res.status != 200:
                raise RuntimeError(f"v1 data HTTP {res.status}: {body[:200]}")
            data = json.loads(body)
            if not isinstance(data, dict):
                raise RuntimeError("v1 data JSON not an object")
            return _flatten_measurement(data)


def hosts_from_ip_addr(text: str) -> List[str]:
    """Hosts to probe from `ip -4 -o addr` (Shelly-style /24 narrow)."""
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
