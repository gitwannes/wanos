# --- file: core/bridge_power.py ---
"""Typed instantaneous-W catalog and hi-res samples for the Power bridge (G28)."""
from __future__ import annotations

from typing import Any, Callable, Dict, List, Optional, Tuple

ResolveFn = Callable[[str], Optional[int]]
EntityForIdxFn = Callable[[int], Optional[str]]
LastSeenFn = Callable[[int], Optional[int]]
SamplesFn = Callable[[int, int, int], List[Tuple[int, float]]]

# Hi-res window cap: 8 days covers the 7-day WanOS hi-res buffer plus clock skew.
MAX_SAMPLE_SPAN_SECS = 8 * 24 * 3600
MAX_SAMPLES_RETURNED = 4000


def is_power_meter_entity(entity_id: str) -> bool:
    """True for instantaneous W meters Homepower W4 may map. Pulse 11001 is energy, not this set."""
    eid = (entity_id or "").strip()
    if not eid:
        return False
    if eid.startswith("sensor.power.shelly."):
        return True
    if eid.startswith("sensor.power.homewizard."):
        return True
    # Z-Wave / generic power: sensor.power.<slug>, not shelly/homewizard (already matched).
    if eid.startswith("sensor.power.") and eid.count(".") == 2:
        return True
    return False


def power_meter_kind(entity_id: str) -> str:
    """Catalog kind string for a power-meter entity_id."""
    eid = (entity_id or "").strip()
    if eid.startswith("sensor.power.shelly."):
        return "power_shelly"
    if eid.startswith("sensor.power.homewizard."):
        return "power_homewizard"
    return "power_zwave"


def _coerce_float(raw: Any) -> Optional[float]:
    if raw is None:
        return None
    if isinstance(raw, (int, float)):
        return float(raw)
    if isinstance(raw, dict):
        if "value" in raw:
            return _coerce_float(raw.get("value"))
        return None
    text = str(raw).strip().replace(",", ".")
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def _display_name(meta: Optional[Dict[str, Any]], fallback: str) -> str:
    if not meta:
        return fallback
    name = meta.get("name")
    if name is not None and str(name).strip() != "":
        return str(name).strip()
    return fallback


def list_bridge_power_meters(
    *,
    device_metadata: Dict[Any, Any],
    devices: Dict[Any, Any],
    entity_id_for_idx: EntityForIdxFn,
    last_seen_unix: Optional[LastSeenFn] = None,
) -> List[Dict[str, Any]]:
    """Live catalog rows for every mapped instantaneous-W meter."""
    out: List[Dict[str, Any]] = []
    seen: set[str] = set()
    for raw_idx, meta in (device_metadata or {}).items():
        if not isinstance(meta, dict):
            continue
        try:
            idx = int(raw_idx)
        except (TypeError, ValueError):
            continue
        eid = str(meta.get("entity_id") or "").strip()
        if not eid:
            ensured = entity_id_for_idx(idx)
            eid = str(ensured or "").strip()
        if not is_power_meter_entity(eid) or eid in seen:
            continue
        seen.add(eid)
        value = _coerce_float(devices.get(idx) if devices is not None else None)
        if value is None and devices is not None:
            value = _coerce_float(devices.get(raw_idx))
        updated: Optional[int] = None
        if last_seen_unix is not None:
            updated = last_seen_unix(idx)
        out.append(
            {
                "entity_id": eid,
                "kind": power_meter_kind(eid),
                "unit": "W",
                "name": _display_name(meta, eid),
                "value": value,
                "available": value is not None,
                "updated_unix": updated,
                "idx": idx,
            }
        )
    out.sort(key=lambda row: (str(row.get("name") or ""), str(row.get("entity_id") or "")))
    return out


def parse_sample_window(from_unix: Any, to_unix: Any) -> Tuple[Optional[int], Optional[int], Optional[str]]:
    """Validate [from, to) unix seconds. Returns (from, to, error)."""
    try:
        start = int(from_unix)
        end = int(to_unix)
    except (TypeError, ValueError):
        return None, None, "from_unix and to_unix must be integers."
    if start <= 0 or end <= 0:
        return None, None, "from_unix and to_unix must be positive."
    if end <= start:
        return None, None, "to_unix must be greater than from_unix."
    if (end - start) > MAX_SAMPLE_SPAN_SECS:
        return None, None, "Window longer than 8 days is not allowed."
    return start, end, None


def samples_payload(
    *,
    entity_id: str,
    resolve_idx: ResolveFn,
    samples_in_range: SamplesFn,
    from_unix: int,
    to_unix: int,
) -> Dict[str, Any]:
    """Hi-res W samples for one catalog meter in [from_unix, to_unix)."""
    eid = (entity_id or "").strip()
    if not is_power_meter_entity(eid):
        return {"ok": False, "error": "entity_id is not a catalog power meter."}
    idx = resolve_idx(eid)
    if idx is None:
        return {"ok": False, "error": "entity_id is not mapped on this WanOS host."}
    rows = samples_in_range(int(idx), int(from_unix), int(to_unix))
    samples: List[Dict[str, Any]] = []
    for ts, watts in rows[:MAX_SAMPLES_RETURNED]:
        samples.append({"ts": int(ts), "w": float(watts)})
    return {
        "ok": True,
        "entity_id": eid,
        "idx": int(idx),
        "from_unix": int(from_unix),
        "to_unix": int(to_unix),
        "samples": samples,
        "truncated": len(rows) > MAX_SAMPLES_RETURNED,
    }
