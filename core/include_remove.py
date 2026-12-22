# --- file: core/include_remove.py ---
"""
G29: include-page uncheck removes the device on Save.

Checkbox click only stages. Boot and full CONFIG_RELOAD repair leftovers
that were already unincluded (ghost Explorer rows).
"""
from __future__ import annotations

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple
from zoneinfo import ZoneInfo

import yaml
from loguru import logger

from core.bridge_power import is_power_meter_entity

HW_LO, HW_HI = 81000, 81999
SHELLY_LO, SHELLY_HI = 83000, 83999
ZWAVE_LO, ZWAVE_HI = 71000, 76999

SENSOR_TABLES = (
    "sensor_samples",
    "sensor_hourly",
    "sensor_daily",
    "climate_hourly",
    "climate_daily",
)
DEVICE_TABLES = (
    "device_events",
    "device_hourly",
    "device_daily",
)


def is_include_page_idx(idx: int) -> bool:
    """True for HomeWizard, Shelly, and Z-Wave include-page idx bands."""
    n = int(idx)
    return (
        HW_LO <= n <= HW_HI
        or SHELLY_LO <= n <= SHELLY_HI
        or ZWAVE_LO <= n <= ZWAVE_HI
    )


def _root(manager: Any) -> Path:
    """WanOS root (registry lives there)."""
    reg = getattr(manager, "entity_registry", None)
    base = getattr(reg, "base_dir", None)
    if base is not None:
        return Path(base)
    return Path(__file__).resolve().parent.parent


def _as_int(value: Any) -> Optional[int]:
    if value is None or isinstance(value, bool):
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _devices_from_block(block: Any) -> Dict[str, Any]:
    """devices dict from a config object or raw include tree."""
    if block is None:
        return {}
    if isinstance(block, dict):
        devices = block.get("devices")
        if isinstance(devices, dict):
            return devices
        return {}
    devices = getattr(block, "devices", None)
    if isinstance(devices, dict):
        out: Dict[str, Any] = {}
        for key, val in devices.items():
            out[str(key)] = val.model_dump() if hasattr(val, "model_dump") else val
        return out
    return {}


def _mapping_devices(config: Any, attr: str) -> Dict[str, Any]:
    """Include-map devices from AppConfig, a vendor config object, or a save tree."""
    if config is None:
        return {}
    if isinstance(config, dict):
        if attr in config:
            return _devices_from_block(config.get(attr))
        if isinstance(config.get("devices"), dict):
            return config.get("devices") or {}
        return {}
    nested = getattr(config, attr, None)
    if nested is not None:
        return _devices_from_block(nested)
    return _devices_from_block(config)


def included_homewizard_idxs(config: Any) -> Set[int]:
    """Idxs currently included on the HomeWizard map."""
    found: Set[int] = set()
    for dev in _mapping_devices(config, "homewizard").values():
        if not isinstance(dev, dict):
            continue
        fields = dev.get("fields") or {}
        if not isinstance(fields, dict):
            continue
        for node in fields.values():
            if not isinstance(node, dict) or not node.get("included"):
                continue
            idx = _as_int(node.get("idx"))
            if idx is not None:
                found.add(idx)
    return found


def included_shelly_idxs(config: Any) -> Set[int]:
    """Idxs currently included on the Shelly map."""
    found: Set[int] = set()
    for dev in _mapping_devices(config, "shelly").values():
        if not isinstance(dev, dict):
            continue
        channels = dev.get("channels") or {}
        if not isinstance(channels, dict):
            continue
        for channel in channels.values():
            if not isinstance(channel, dict):
                continue
            signals = channel.get("signals") or {}
            if not isinstance(signals, dict):
                continue
            for node in signals.values():
                if not isinstance(node, dict) or not node.get("included"):
                    continue
                idx = _as_int(node.get("idx"))
                if idx is not None:
                    found.add(idx)
    return found


def included_zwave_idxs(config: Any) -> Set[int]:
    """Idxs currently mapped on the Z-Wave include page."""
    found: Set[int] = set()
    zwave = getattr(config, "zwave", None) if config is not None else None
    device_map = None
    if isinstance(zwave, dict):
        device_map = zwave.get("device_map")
    elif zwave is not None:
        device_map = getattr(zwave, "device_map", None)
    if not isinstance(device_map, dict):
        return found
    for key in device_map.keys():
        idx = _as_int(key)
        if idx is not None:
            found.add(idx)
    return found


def live_include_idxs(config: Any) -> Set[int]:
    """All idxs that the three include pages currently keep."""
    return (
        included_homewizard_idxs(config)
        | included_shelly_idxs(config)
        | included_zwave_idxs(config)
    )


def zwave_idxs_from_yaml(text: str) -> Set[int]:
    """device_map idxs from a Z-Wave YAML payload."""
    raw = yaml.safe_load(text) or {}
    block = raw.get("zwave") if isinstance(raw, dict) else None
    if not isinstance(block, dict):
        block = raw if isinstance(raw, dict) else {}
    device_map = block.get("device_map") if isinstance(block, dict) else None
    found: Set[int] = set()
    if not isinstance(device_map, dict):
        return found
    for key in device_map.keys():
        idx = _as_int(key)
        if idx is not None:
            found.add(idx)
    return found


def _walk_strings(node: Any, found: Set[str]) -> None:
    if isinstance(node, dict):
        for val in node.values():
            _walk_strings(val, found)
        return
    if isinstance(node, list):
        for val in node:
            _walk_strings(val, found)
        return
    if isinstance(node, str):
        text = node.strip()
        if text:
            found.add(text)


def automation_rule_names_using(entity_id: str) -> List[str]:
    """Rule names (including disabled) whose body mentions this entity_id."""
    from core.automations_store import read_automations

    eid = (entity_id or "").strip()
    if not eid:
        return []
    names: List[str] = []
    try:
        rules = read_automations()
    except Exception as exc:
        logger.warning(f"G29: could not read automations for uncheck block: {exc}")
        return []
    for rule in rules:
        if not isinstance(rule, dict):
            continue
        found: Set[str] = set()
        _walk_strings(rule, found)
        if eid not in found:
            continue
        name = str(rule.get("name") or "").strip() or "(unnamed rule)"
        names.append(name)
    return names


def _power_link_lines(config: Any, entity_id: str) -> List[str]:
    """Block lines when entity_id is a hardware_links.power_meters key or value."""
    links = getattr(config, "hardware_links", None) if config is not None else None
    meters = getattr(links, "power_meters", None) if links is not None else None
    if not isinstance(meters, dict) or not entity_id:
        return []
    lines: List[str] = []
    if entity_id in meters:
        meter = str(meters.get(entity_id) or "").strip()
        lines.append(f"It is still linked to power meter: {meter}")
        lines.append("Remove that link first.")
    owners = [str(k) for k, v in meters.items() if str(v).strip() == entity_id]
    if owners:
        lines.append("It is still linked as a power meter for: " + ", ".join(owners))
        lines.append("Remove that link first.")
    return lines


def block_reasons(manager: Any, entity_id: str, display_name: str) -> List[str]:
    """
    Every checkbox-click block reason for one included device.

    Empty list means the uncheck may continue to the History modal.
    """
    eid = (entity_id or "").strip()
    name = (display_name or "").strip() or eid or "this device"
    if not eid:
        return []
    reasons: List[str] = []
    rules = automation_rule_names_using(eid)
    if rules:
        reasons.append("It is still used in automation: " + ", ".join(rules))
        reasons.append("Remove it from those rules first." if len(rules) > 1 else "Remove it from that rule first.")
    reasons.extend(_power_link_lines(getattr(manager, "_config", None), eid))
    if is_power_meter_entity(eid):
        reasons.append("Homepower is allowed to pull this power meter.")
    if not reasons:
        return []
    return [f"Cannot remove {name}."] + reasons


def _tz(manager: Any) -> ZoneInfo:
    cfg = getattr(manager, "_config", None)
    hist = getattr(cfg, "history", None) if cfg is not None else None
    name = getattr(hist, "timezone", None) or getattr(cfg, "timezone", None) or "Europe/Brussels"
    try:
        return ZoneInfo(str(name))
    except Exception:
        return ZoneInfo("Europe/Brussels")


def _db_file(manager: Any, attr: str, fallback: str) -> Path:
    mgr = getattr(manager, attr, None)
    raw = getattr(mgr, "db_path", None) if mgr is not None else None
    path = Path(str(raw or fallback))
    if not path.is_absolute():
        path = _root(manager) / path
    return path


def _table_exists(conn: sqlite3.Connection, table: str) -> bool:
    row = conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?",
        (table,),
    ).fetchone()
    return row is not None


def _min_int(conn: sqlite3.Connection, sql: str, idx: int) -> Optional[int]:
    try:
        row = conn.execute(sql, (idx,)).fetchone()
    except sqlite3.Error:
        return None
    if not row or row[0] is None:
        return None
    try:
        return int(row[0])
    except (TypeError, ValueError):
        return None


def _min_text(conn: sqlite3.Connection, sql: str, idx: int) -> Optional[str]:
    try:
        row = conn.execute(sql, (idx,)).fetchone()
    except sqlite3.Error:
        return None
    if not row or row[0] is None:
        return None
    text = str(row[0]).strip()
    return text or None


def history_snapshot(manager: Any, idx: int) -> Dict[str, Any]:
    """Whether idx has History / actuator events, plus the oldest local timestamp."""
    oldest_unix: Optional[int] = None
    oldest_key: Optional[str] = None
    exists = False

    sensor_path = _db_file(manager, "sensor_history", "sensor_history.db")
    if sensor_path.is_file():
        conn = sqlite3.connect(str(sensor_path))
        try:
            if _table_exists(conn, "sensor_samples"):
                ts = _min_int(conn, "SELECT MIN(ts) FROM sensor_samples WHERE idx = ?", idx)
                if ts is not None:
                    exists = True
                    oldest_unix = ts if oldest_unix is None else min(oldest_unix, ts)
            for table, col in (
                ("sensor_hourly", "hour_key"),
                ("climate_hourly", "hour_key"),
                ("sensor_daily", "day_key"),
                ("climate_daily", "day_key"),
            ):
                if not _table_exists(conn, table):
                    continue
                key = _min_text(conn, f"SELECT MIN({col}) FROM {table} WHERE idx = ?", idx)
                if key:
                    exists = True
                    if oldest_key is None or key < oldest_key:
                        oldest_key = key
        finally:
            conn.close()

    device_path = _db_file(manager, "history_manager", "device_history.db")
    if device_path.is_file():
        conn = sqlite3.connect(str(device_path))
        try:
            if _table_exists(conn, "device_events"):
                ts = _min_int(
                    conn,
                    "SELECT MIN(timestamp) FROM device_events WHERE idx = ?",
                    idx,
                )
                if ts is not None:
                    exists = True
                    oldest_unix = ts if oldest_unix is None else min(oldest_unix, ts)
            for table, col in (("device_hourly", "hour_key"), ("device_daily", "day_key")):
                if not _table_exists(conn, table):
                    continue
                key = _min_text(conn, f"SELECT MIN({col}) FROM {table} WHERE idx = ?", idx)
                if key:
                    exists = True
                    if oldest_key is None or key < oldest_key:
                        oldest_key = key
        finally:
            conn.close()

    oldest_text = None
    if oldest_unix is not None:
        oldest_text = datetime.fromtimestamp(oldest_unix, _tz(manager)).strftime("%Y-%m-%d %H:%M:%S")
    elif oldest_key:
        oldest_text = oldest_key.replace("T", " ")
        if len(oldest_text) == 13:
            oldest_text = oldest_text + ":00:00"
        elif len(oldest_text) == 10:
            oldest_text = oldest_text + " 00:00:00"
    return {"exists": exists, "oldest": oldest_text}


def purge_idx_history(manager: Any, idx: int) -> None:
    """Delete sensor and actuator History rows for one idx."""
    sensor_path = _db_file(manager, "sensor_history", "sensor_history.db")
    if sensor_path.is_file():
        conn = sqlite3.connect(str(sensor_path))
        try:
            for table in SENSOR_TABLES:
                if _table_exists(conn, table):
                    conn.execute(f"DELETE FROM {table} WHERE idx = ?", (idx,))
            conn.commit()
        finally:
            conn.close()
    device_path = _db_file(manager, "history_manager", "device_history.db")
    if device_path.is_file():
        conn = sqlite3.connect(str(device_path))
        try:
            for table in DEVICE_TABLES:
                if _table_exists(conn, table):
                    conn.execute(f"DELETE FROM {table} WHERE idx = ?", (idx,))
            conn.commit()
        finally:
            conn.close()


def _strip_eid_from_automations(entity_id: str) -> bool:
    """Drop entity_id from hide, RO, auto-off, and product types. Returns True if written."""
    from core.automations_store import _dump_root, load_automations_roundtrip
    from ruamel.yaml.comments import CommentedSeq

    eid = (entity_id or "").strip()
    if not eid:
        return False
    try:
        root, path = load_automations_roundtrip()
    except FileNotFoundError:
        return False
    if not isinstance(root, dict):
        return False
    changed = False

    hide = root.get("deviceexplorer_hide")
    if isinstance(hide, list) and eid in [str(x).strip() for x in hide]:
        kept = [str(x).strip() for x in hide if str(x).strip() and str(x).strip() != eid]
        root["deviceexplorer_hide"] = CommentedSeq(kept)
        changed = True

    readonly = root.get("device_switch_readonly")
    if isinstance(readonly, dict) and eid in readonly:
        del readonly[eid]
        changed = True
    elif isinstance(readonly, list) and eid in [str(x).strip() for x in readonly]:
        root["device_switch_readonly"] = CommentedSeq(
            [str(x).strip() for x in readonly if str(x).strip() != eid]
        )
        changed = True

    auto_off = root.get("auto_off_devices")
    if isinstance(auto_off, dict):
        managed = auto_off.get("managed_auto_off")
        if isinstance(managed, list) and eid in [str(x).strip() for x in managed]:
            auto_off["managed_auto_off"] = CommentedSeq(
                [str(x).strip() for x in managed if str(x).strip() != eid]
            )
            changed = True
        delays = auto_off.get("auto_off_delays")
        if isinstance(delays, dict) and eid in delays:
            del delays[eid]
            changed = True

    product_types = root.get("device_product_types")
    if isinstance(product_types, dict) and eid in product_types:
        del product_types[eid]
        changed = True
        if not product_types:
            del root["device_product_types"]

    if changed:
        _dump_root(root, path)
    return changed


def _strip_eid_from_config_yaml(root: Path, entity_id: str) -> bool:
    """
    Drop entity_id from history.tracked_entities and blinds.travel_times.

    Line-based so config.yaml comments stay intact.
    """
    eid = (entity_id or "").strip()
    path = root / "config.yaml"
    if not eid or not path.is_file():
        return False
    lines = path.read_text(encoding="utf-8").splitlines(keepends=True)
    out: List[str] = []
    changed = False
    section = ""
    for line in lines:
        stripped = line.lstrip(" ")
        if stripped and not stripped.startswith("#") and not line.startswith(" ") and not line.startswith("\t"):
            section = stripped.split(":", 1)[0].strip()
        drop = False
        if section == "history" and stripped.startswith("- "):
            item = stripped[2:].split("#", 1)[0].strip().strip("'\"")
            if item == eid:
                drop = True
        if section == "blinds" and ":" in stripped and not stripped.startswith("- "):
            key = stripped.split(":", 1)[0].strip().strip("'\"")
            if key == eid:
                drop = True
        if drop:
            changed = True
            continue
        out.append(line)
    if changed:
        path.write_text("".join(out), encoding="utf-8")
    return changed


def _entity_for_idx(manager: Any, idx: int) -> Optional[str]:
    reg = getattr(manager, "entity_registry", None)
    if reg is None:
        return None
    eid = reg.entity_id_for(int(idx))
    if eid:
        return str(eid)
    return None


def remove_included_idx(manager: Any, idx: int) -> None:
    """
    Drop one include-page idx: History, refs, registry removed.

    Does not rewrite the include map; the caller already dropped idx/name.
    """
    idx = int(idx)
    eid = _entity_for_idx(manager, idx)
    purge_idx_history(manager, idx)
    if eid:
        _strip_eid_from_automations(eid)
        _strip_eid_from_config_yaml(_root(manager), eid)
    reg = getattr(manager, "entity_registry", None)
    if reg is not None:
        reg.mark_removed(idx)
        reg.save()
    logger.info(f"G29: removed include-page idx {idx} ({eid or 'no entity_id'}).")


def assert_idxs_removable(manager: Any, idxs: Iterable[int], names: Optional[Dict[int, str]] = None) -> None:
    """Raise ValueError with the block modal text if any idx cannot be removed."""
    labels = names or {}
    messages: List[str] = []
    for idx in idxs:
        eid = _entity_for_idx(manager, int(idx)) or ""
        name = labels.get(int(idx)) or eid or str(idx)
        reasons = block_reasons(manager, eid, name)
        if reasons:
            messages.append("\n".join(reasons))
    if messages:
        raise ValueError("\n\n".join(messages))


def cleanup_removed_idxs(manager: Any, idxs: Sequence[int]) -> None:
    """Save-time cleanup for idxs that left the include maps."""
    for idx in idxs:
        remove_included_idx(manager, int(idx))


def _clear_homewizard_leftovers(root: Path) -> Tuple[bool, List[int]]:
    """Clear idx/name on unincluded HomeWizard fields. Returns (changed, leftover idxs)."""
    from integrations.homewizard_map import config_path, dump_homewizard_yaml

    path = config_path(root)
    if not path.is_file():
        return False, []
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    block = raw.get("homewizard") if isinstance(raw, dict) else None
    if not isinstance(block, dict):
        return False, []
    devices = block.get("devices")
    if not isinstance(devices, dict):
        return False, []
    leftover: List[int] = []
    changed = False
    for dev in devices.values():
        if not isinstance(dev, dict):
            continue
        fields = dev.get("fields") or {}
        if not isinstance(fields, dict):
            continue
        for node in fields.values():
            if not isinstance(node, dict) or node.get("included"):
                continue
            idx = _as_int(node.get("idx"))
            name = str(node.get("name") or "")
            if idx is not None:
                leftover.append(idx)
            if idx is not None or name:
                node["idx"] = None
                node["name"] = ""
                changed = True
    if changed:
        tree = {
            "poll_secs": float(block.get("poll_secs") or 60.0),
            "devices": devices,
        }
        path.write_text(dump_homewizard_yaml(tree), encoding="utf-8")
    return changed, leftover


def _clear_shelly_leftovers(root: Path) -> Tuple[bool, List[int]]:
    """Clear idx/name on unincluded Shelly signals. Returns (changed, leftover idxs)."""
    from integrations.shelly import config_path, dump_shelly_yaml

    path = config_path(root)
    if not path.is_file():
        return False, []
    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    block = raw.get("shelly") if isinstance(raw, dict) else None
    if not isinstance(block, dict):
        block = raw if isinstance(raw, dict) else {}
    devices = block.get("devices") if isinstance(block, dict) else None
    if not isinstance(devices, dict):
        return False, []
    leftover: List[int] = []
    changed = False
    for dev in devices.values():
        if not isinstance(dev, dict):
            continue
        channels = dev.get("channels") or {}
        if not isinstance(channels, dict):
            continue
        for channel in channels.values():
            if not isinstance(channel, dict):
                continue
            signals = channel.get("signals") or {}
            if not isinstance(signals, dict):
                continue
            for node in signals.values():
                if not isinstance(node, dict) or node.get("included"):
                    continue
                idx = _as_int(node.get("idx"))
                name = str(node.get("name") or "")
                if idx is not None:
                    leftover.append(idx)
                if idx is not None or name:
                    node["idx"] = None
                    node["name"] = ""
                    changed = True
    if changed:
        tree = {
            "poll_secs": float(block.get("poll_secs") or 60.0),
            "devices": devices,
        }
        path.write_text(dump_shelly_yaml(tree), encoding="utf-8")
    return changed, leftover


def repair_unincluded_include_devices(manager: Any) -> bool:
    """
    Boot / full reload: finish already-unincluded include-page leftovers.

    No modal. Deletes leftover History. Returns True when disk changed.
    """
    config = getattr(manager, "_config", None)
    root = _root(manager)
    changed = False
    leftover_idxs: Set[int] = set()

    try:
        hw_changed, hw_idxs = _clear_homewizard_leftovers(root)
        sh_changed, sh_idxs = _clear_shelly_leftovers(root)
        changed = hw_changed or sh_changed
        leftover_idxs.update(hw_idxs)
        leftover_idxs.update(sh_idxs)
    except Exception as exc:
        logger.error(f"G29: include-map leftover clear failed: {exc}")

    live = live_include_idxs(config)
    reg = getattr(manager, "entity_registry", None)
    if reg is not None:
        reg.load()
        for idx, row in list(getattr(reg, "_by_idx", {}).items()):
            if not is_include_page_idx(int(idx)):
                continue
            if int(idx) in live:
                continue
            status = str((row or {}).get("status") or "active")
            if status == "removed":
                # Previous remove may have left History rows.
                if history_snapshot(manager, int(idx)).get("exists"):
                    leftover_idxs.add(int(idx))
                continue
            leftover_idxs.add(int(idx))

    # Hide-list ghosts: resolvable eid whose idx is an include-page leftover.
    hide_list = list(getattr(config, "deviceexplorer_hide", None) or [])
    retired_eids = set()
    if reg is not None:
        for row in list(getattr(reg, "_retired", []) or []):
            eid = str((row or {}).get("entity_id") or "").strip()
            if eid:
                retired_eids.add(eid)
        for idx, row in list(getattr(reg, "_by_idx", {}).items()):
            if str((row or {}).get("status") or "") == "removed":
                eid = str((row or {}).get("entity_id") or "").strip()
                if eid:
                    retired_eids.add(eid)
    if reg is not None and getattr(reg, "_by_idx", None):
        for ref in hide_list:
            eid = str(ref).strip()
            if not eid:
                continue
            idx = reg.resolve(eid)
            if idx is None:
                # Removed include-page id still on the hide list.
                if eid in retired_eids:
                    if _strip_eid_from_automations(eid):
                        changed = True
                    if _strip_eid_from_config_yaml(root, eid):
                        changed = True
                continue
            if is_include_page_idx(int(idx)) and int(idx) not in live:
                leftover_idxs.add(int(idx))

    for idx in sorted(leftover_idxs):
        if int(idx) in live:
            continue
        try:
            remove_included_idx(manager, int(idx))
            changed = True
        except Exception as exc:
            logger.error(f"G29: repair failed for idx {idx}: {exc}")

    if changed and reg is not None:
        reg.save()
    return changed


def preview_uncheck(manager: Any, idx: int, display_name: str) -> Dict[str, Any]:
    """Checkbox-click payload: blocks first, then History oldest timestamp."""
    eid = _entity_for_idx(manager, int(idx)) or ""
    name = (display_name or "").strip() or eid or str(idx)
    reasons = block_reasons(manager, eid, name)
    snap = history_snapshot(manager, int(idx))
    history_text = None
    if not reasons and snap.get("exists"):
        oldest = snap.get("oldest") or "unknown"
        history_text = (
            f"History for {name} will be removed when you Save.\n"
            f"Oldest entry: {oldest}\n"
            "OK stages removal. Cancel keeps the device included."
        )
    return {
        "idx": int(idx),
        "entity_id": eid or None,
        "blocked": bool(reasons),
        "block_text": "\n".join(reasons) if reasons else "",
        "history_exists": bool(snap.get("exists")),
        "history_text": history_text,
        "oldest": snap.get("oldest"),
    }
