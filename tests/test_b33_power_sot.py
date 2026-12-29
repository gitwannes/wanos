# --- file: tests/test_b33_power_sot.py ---
"""B33: live power SoT is immediate W; History keeps the 10-sample average."""
from __future__ import annotations

import asyncio
import sys
import types
import unittest
from types import SimpleNamespace
from typing import Any, List

# Local clone on this PC may lack the Pi venv. Stub MQTT so handler imports work.
if "aiomqtt" not in sys.modules:
    sys.modules["aiomqtt"] = types.ModuleType("aiomqtt")

from core.bridge_power import list_bridge_power_meters
from core.event_handlers.hub_handlers import handle_hub_state_changed
from core.event_handlers.telemetry_handlers import handle_power_updated
from core.models import Event, EventType, SystemState
from logic.automation_rules import AutomationEngine


# Lab IDX only — not a site map value.
POWER_IDX = 74991


class _History:
    """Capture note_power_watts calls; History ingest must stay on the average."""

    def __init__(self) -> None:
        self.samples: List[float] = []

    def note_power_watts(self, idx: int, watts: float) -> None:
        self.samples.append(float(watts))


def _manager() -> Any:
    state = SystemState()
    state.device_metadata[POWER_IDX] = {
        "name": "Lab power",
        "type": "power",
        "origin": "zwave",
        "entity_id": "sensor.power.lab_meter",
    }
    hist = _History()
    return SimpleNamespace(
        _state=state,
        _sensor_history={},
        sensor_history=hist,
        _apply_resolved_product_type=lambda meta, *a, **k: None,
    )


def _run(coro: Any) -> Any:
    return asyncio.run(coro)


def _feed_drop(mgr: Any) -> None:
    """Ten 20 W samples, then one 3 W sample. Live=3.0; History avg=18.3."""
    for _ in range(10):
        _run(handle_power_updated(
            Event(type=EventType.POWER_UPDATED, payload={"idx": POWER_IDX, "value": 20.0}),
            mgr,
        ))
    _run(handle_power_updated(
        Event(type=EventType.POWER_UPDATED, payload={"idx": POWER_IDX, "value": 3.0}),
        mgr,
    ))


class B33PowerSotTests(unittest.TestCase):
    def test_live_ram_is_immediate_and_hub_does_not_overwrite(self) -> None:
        mgr = _manager()
        _feed_drop(mgr)
        self.assertEqual(mgr._state.devices[POWER_IDX], 3.0)

        _run(handle_hub_state_changed(
            Event(
                type=EventType.HUB_STATE_CHANGED,
                payload={
                    "idx": POWER_IDX,
                    "state": "3.0 W",
                    "device_type": "power",
                    "origin": "zwave",
                    "is_initialization": False,
                },
            ),
            mgr,
        ))
        self.assertEqual(mgr._state.devices[POWER_IDX], 3.0)

    def test_history_ingest_stays_on_average(self) -> None:
        mgr = _manager()
        _feed_drop(mgr)
        self.assertEqual(mgr._state.devices[POWER_IDX], 3.0)
        self.assertEqual(mgr.sensor_history.samples[-1], 18.3)
        _run(handle_hub_state_changed(
            Event(
                type=EventType.HUB_STATE_CHANGED,
                payload={
                    "idx": POWER_IDX,
                    "state": "3.0 W",
                    "device_type": "power",
                    "origin": "zwave",
                },
            ),
            mgr,
        ))
        self.assertEqual(mgr.sensor_history.samples[-1], 18.3)

    def test_zero_watt_flushes_live_and_history_average(self) -> None:
        mgr = _manager()
        _feed_drop(mgr)
        _run(handle_power_updated(
            Event(type=EventType.POWER_UPDATED, payload={"idx": POWER_IDX, "value": 0.0}),
            mgr,
        ))
        self.assertEqual(mgr._state.devices[POWER_IDX], 0.0)
        self.assertEqual(mgr.sensor_history.samples[-1], 0.0)

    def test_g28_catalog_reads_live_immediate(self) -> None:
        mgr = _manager()
        _feed_drop(mgr)
        _run(handle_hub_state_changed(
            Event(
                type=EventType.HUB_STATE_CHANGED,
                payload={
                    "idx": POWER_IDX,
                    "state": "3.0 W",
                    "device_type": "power",
                    "origin": "zwave",
                },
            ),
            mgr,
        ))
        rows = list_bridge_power_meters(
            device_metadata=mgr._state.device_metadata,
            devices=mgr._state.devices,
            entity_id_for_idx=lambda idx: "sensor.power.lab_meter" if idx == POWER_IDX else None,
        )
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["value"], 3.0)
        self.assertTrue(rows[0]["available"])

    def test_dead_still_writes_power_meter(self) -> None:
        mgr = _manager()
        mgr._state.devices[POWER_IDX] = 3.0
        _run(handle_hub_state_changed(
            Event(
                type=EventType.HUB_STATE_CHANGED,
                payload={
                    "idx": POWER_IDX,
                    "state": "DEAD",
                    "device_type": "switch",
                    "origin": "zwave",
                },
            ),
            mgr,
        ))
        self.assertEqual(mgr._state.devices[POWER_IDX], "DEAD")

    def test_voltage_hub_string_still_writes(self) -> None:
        volt_idx = 74992
        mgr = _manager()
        mgr._state.device_metadata[volt_idx] = {
            "name": "Lab voltage",
            "type": "sensor",
            "origin": "zwave",
            "entity_id": "sensor.lab_voltage",
        }
        _run(handle_hub_state_changed(
            Event(
                type=EventType.HUB_STATE_CHANGED,
                payload={
                    "idx": volt_idx,
                    "state": "233 V",
                    "device_type": "sensor",
                    "origin": "zwave",
                },
            ),
            mgr,
        ))
        self.assertEqual(mgr._state.devices[volt_idx], "233 V")

    def test_sustain_level_compare_uses_immediate_not_average(self) -> None:
        mgr = _manager()
        _feed_drop(mgr)
        hub = Event(
            type=EventType.HUB_STATE_CHANGED,
            payload={
                "idx": POWER_IDX,
                "state": "3.0 W",
                "device_type": "power",
                "origin": "zwave",
            },
        )
        _run(handle_hub_state_changed(hub, mgr))
        cond = SimpleNamespace(
            type="device_state",
            entity_id="sensor.power.lab_meter",
            idx=POWER_IDX,
            op="<",
            condition_is="15",
            attribute=None,
            for_duration="00:01:00",
        )
        holds = AutomationEngine._condition_holds_leaf_instant(
            cond,
            mgr._state,
            event=hub,
            event_name="HUB_STATE_CHANGED",
            event_idx=POWER_IDX,
            new_state="3.0 W",
            payload=hub.payload,
            force_level=True,
        )
        self.assertEqual(mgr._state.devices[POWER_IDX], 3.0)
        self.assertTrue(holds)

    def test_edge_cross_hub_uses_live_immediate_not_watt_string(self) -> None:
        state = SystemState()
        state.device_metadata[POWER_IDX] = {
            "name": "Lab power",
            "type": "power",
            "origin": "zwave",
            "entity_id": "sensor.power.lab_meter",
        }
        state.devices[POWER_IDX] = 3.0
        old_raw, new_raw = AutomationEngine._numeric_edge_raws_for_event(
            event_name="HUB_STATE_CHANGED",
            pl={"old_val": 20.0, "state": "85.0 W", "device_type": "power"},
            state=state,
            cond_idx=POWER_IDX,
            t_attr=None,
            op="<",
            threshold="15",
            new_state="85.0 W",
        )
        self.assertEqual(old_raw, 20.0)
        self.assertEqual(new_raw, 3.0)


if __name__ == "__main__":
    unittest.main()
