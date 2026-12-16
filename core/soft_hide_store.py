# --- file: core/soft_hide_store.py ---
"""Surgical read/write of deviceexplorer_hide + device_switch_readonly in automations.auto.yaml."""
from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from ruamel.yaml.comments import CommentedMap, CommentedSeq

from core.automations_store import _dump_root, load_automations_roundtrip
from core.switch_readonly_policy import map_from_entity_ids, readonly_entity_ids_from_map
from core.well_known_entities import is_hard_deny_entity_id

HIDE_KEY = "deviceexplorer_hide"
READONLY_KEY = "device_switch_readonly"
LEGACY_EXCLUDE_KEY = "deviceexplorer_exclude"


def _as_eid_list(raw: Any) -> List[str]:
    if not isinstance(raw, list):
        return []
    out: List[str] = []
    seen = set()
    for ref in raw:
        eid = str(ref).strip()
        if not eid or eid in seen:
            continue
        seen.add(eid)
        out.append(eid)
    return out


def read_soft_hide_entity_ids() -> List[str]:
    """Return current soft-hide list from disk."""
    root, _ = load_automations_roundtrip()
    if not isinstance(root, dict):
        return []
    return _as_eid_list(root.get(HIDE_KEY))


def read_switch_readonly_entity_ids() -> List[str]:
    """Return entity_ids marked switch read-only (D3)."""
    root, _ = load_automations_roundtrip()
    if not isinstance(root, dict):
        return []
    return readonly_entity_ids_from_map(root.get(READONLY_KEY))


def write_soft_hide_entity_ids(entity_ids: List[str]) -> List[str]:
    """
    Replace deviceexplorer_hide surgically; strip legacy deviceexplorer_exclude if present.
    Returns the sorted unique list written.
    """
    cleaned, _ = write_soft_hide_and_readonly(entity_ids, readonly_entity_ids=None)
    return cleaned


def write_soft_hide_and_readonly(
    entity_ids: List[str],
    *,
    readonly_entity_ids: Optional[List[str]],
) -> Tuple[List[str], List[str]]:
    """
    Replace deviceexplorer_hide; optionally replace device_switch_readonly.
    Returns (sorted hide list, sorted readonly list after write).
    """
    cleaned: List[str] = []
    seen = set()
    for ref in entity_ids:
        eid = str(ref).strip()
        if not eid or eid in seen:
            continue
        if is_hard_deny_entity_id(eid):
            raise ValueError(f"Hard-deny entity_id not allowed in soft-hide: {eid}")
        seen.add(eid)
        cleaned.append(eid)
    cleaned.sort()

    root, path = load_automations_roundtrip()
    if not isinstance(root, dict):
        raise ValueError("automations.auto.yaml root must be a mapping")

    seq = CommentedSeq(cleaned)
    if HIDE_KEY in root:
        root[HIDE_KEY] = seq
    else:
        new_root = CommentedMap()
        inserted = False
        for k, v in root.items():
            if not inserted and k in ("auto_off_devices", "automations", "device_product_types"):
                new_root[HIDE_KEY] = seq
                inserted = True
            if k == LEGACY_EXCLUDE_KEY:
                continue
            new_root[k] = v
        if not inserted:
            new_root[HIDE_KEY] = seq
        root = new_root

    if LEGACY_EXCLUDE_KEY in root:
        del root[LEGACY_EXCLUDE_KEY]

    readonly_written: List[str]
    if readonly_entity_ids is not None:
        ro_map = map_from_entity_ids(readonly_entity_ids)
        for eid in list(ro_map.keys()):
            if is_hard_deny_entity_id(eid):
                raise ValueError(f"Hard-deny entity_id not allowed in switch read-only: {eid}")
        cmap = CommentedMap()
        for eid in sorted(ro_map.keys()):
            cmap[eid] = True
        if READONLY_KEY in root:
            root[READONLY_KEY] = cmap
        else:
            # Prefer after hide / product types when inserting.
            new_root2 = CommentedMap()
            inserted_ro = False
            for k, v in root.items():
                new_root2[k] = v
                if not inserted_ro and k in (HIDE_KEY, "device_product_types"):
                    new_root2[READONLY_KEY] = cmap
                    inserted_ro = True
            if not inserted_ro:
                new_root2[READONLY_KEY] = cmap
            root = new_root2
        readonly_written = sorted(ro_map.keys())
    else:
        readonly_written = readonly_entity_ids_from_map(root.get(READONLY_KEY))

    _dump_root(root, path)
    return cleaned, readonly_written


def soft_hide_path() -> Path:
    return Path(__file__).resolve().parent.parent / "automations.auto.yaml"
