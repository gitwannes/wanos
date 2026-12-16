<!-- --- file: docs/todo/_archive/phaseD-typing.md -->
# WanOS Phase D — Device typing — ARCHIVED

Product **light** vs **switch** for binary actuators, origin-neutral **`entity_id`** rehome for Z-Wave / RFX, and **D3** WanOS outbound switch read-only.

**Status:** **Done** — track closed **2026-12-16** (**D1+D2** Pi smoke **2026-08-11**; **D3** operator close **2026-12-16**). Archived from `docs/todo/`.

**Product home:** [`docs/reference.md`](../../reference.md) (`device_product_types`, `device_switch_readonly`, `/api/soft-hide`, `/api/auto-off-timer`) · [`docs/integration_zwave.md`](../../integration_zwave.md) (restamp + D3 skip) · [`docs/integration_shelly.md`](../../integration_shelly.md) · [`docs/architecture.md`](../../architecture.md) (warm storage). Pipeline → [`../pipeline.md`](../pipeline.md).

---

## Sub-phases

| Id | What | Status |
|---|---|---|
| **D1** | Timers & types + resolved product type | ✅ **Done 2026-08-11** |
| **D2** | `zwave.*` / `rfx.*` / `zwave.vent.*` entity_id rehome | ✅ **Done 2026-08-11** |
| **D3** | Switch read-only on Hidden devices + outbound ban + `SHELLY_METRIC` → DEBUG | ✅ **Done 2026-12-16** |

---

## Core model (shipped)

| Concept | Meaning | Where |
|---|---|---|
| **Provisioning type** | Z-Wave idx band / endpoint class | Z-Wave Config |
| **Product type** | Operator `light` \| `switch` | Timers & types → `device_product_types` |
| **Switch read-only** | WanOS outbound command ban | Hidden devices → `device_switch_readonly` |

```text
resolvedType(eid) =
  if origin == hue          → light
  else if override[eid]   → override
  else                    → switch
```

---

## D1 / D2 — Shipped summary

* **Timers & types** (`lightingautooff.html`): product type + auto-off; SoT `device_product_types` + `auto_off_devices`.
* Explorer **HUE / LIGHT / SWITCH / SHUTTER** filters use `resolved_product_type`.
* Z-Wave / RFX actuators: **`zwave.*`** / **`rfx.*`** (vent motors **`zwave.vent.*`**); hard cutover migrators deleted after soak.
* Z-Wave bridge restamps `resolved_product_type` after atomic metadata seed.

---

## D3 — Shipped summary (2026-12-16)

* SoT: `device_switch_readonly:` map in `automations.auto.yaml` (`entity_id → true`).
* UI: **Hidden devices** — RO checkbox on WanOS-switchable (`switch`/`light`) only; filters **RO: all / RO only / Non-RO only**; clear RO only here.
* Outbound ban: silent drop of WanOS `HUB_STATE_CHANGED` (Explorer, automations action-only skip, auto-off, timed Set). Explorer toggle disabled, tooltip `Read Only`. Telemetry / inbound stay.
* Z-Wave: restamp `command_readonly` after map; bridge skips MQTT for RO idxs (silent).
* `SHELLY_METRIC` Event Received → DEBUG.

### Operator close

> close D3

### DoD

- [x] Hidden devices RO + filters
- [x] Outbound ban + Z-Wave restamp
- [x] `SHELLY_METRIC` DEBUG
- [x] Last DoD: product docs + pipeline archive **2026-12-16**

---

## Out of scope (unchanged)

**C13** Hidden→Timers merge; Shelly include (**G27**); Blocky editor chrome.
