# --- file: core/switch_readonly_policy.py ---
"""D3: WanOS outbound switch read-only policy (device_switch_readonly)."""
from __future__ import annotations

from typing import Any, Dict, Iterable, List, Mapping, Optional, Set

from core.well_known_entities import is_hard_deny_entity_id

# Provisioning types that show an Explorer on/off toggle (switch + light).
SWITCHABLE_TYPES: frozenset[str] = frozenset({"switch", "light"})


def sanitize_switch_readonly_map(raw: Any) -> Dict[str, bool]:
    """
    Keep only entity_ids marked true. Omit / false / junk → not in map (commandable).
    """
    if not isinstance(raw, Mapping):
        return {}
    out: Dict[str, bool] = {}
    for key, val in raw.items():
        eid = str(key).strip()
        if not eid or is_hard_deny_entity_id(eid):
            continue
        if val is True or val == 1 or str(val).strip().lower() in ("true", "yes", "1", "on"):
            out[eid] = True
    return out


def readonly_entity_ids_from_map(raw: Any) -> List[str]:
    """Sorted entity_id list that are read-only."""
    return sorted(sanitize_switch_readonly_map(raw).keys())


def map_from_entity_ids(entity_ids: Iterable[str]) -> Dict[str, bool]:
    """Build SoT map from a list of read-only entity_ids."""
    out: Dict[str, bool] = {}
    seen: Set[str] = set()
    for ref in entity_ids:
        eid = str(ref).strip()
        if not eid or eid in seen or is_hard_deny_entity_id(eid):
            continue
        seen.add(eid)
        out[eid] = True
    return out


def is_wanos_switchable_type(device_type: Optional[str]) -> bool:
    """True when Explorer shows an on/off toggle for this provisioning type."""
    return str(device_type or "").strip().lower() in SWITCHABLE_TYPES


def is_switch_readonly_eid(
    eid: str,
    *,
    readonly_map: Optional[Mapping[str, bool]] = None,
) -> bool:
    """True when eid is marked read-only in the SoT map."""
    e = str(eid or "").strip()
    if not e:
        return False
    m = readonly_map or {}
    return bool(m.get(e))
