# ⚡ WanOS Phase P — Other homes / portability

Make WanOS **usable for another house**: engine stays generic; **home-specific** facts live only in clearly marked config (and docs). Today much of Borsbeek is YAML **and** duplicated in Python/HTML.

**Status:** Spec **stub**. **Very low prio** — last in pipeline (after **F** / **B15–B18**). **Assess at kickoff** before any extraction ship. **P4** Done **2026-11-30**. **P5** code landed **2026-11-30** (smoke open). Not the portability epic.

**Related:** Cursor rule [`.cursor/rules/general-purpose-code.mdc`](../../.cursor/rules/general-purpose-code.mdc). Sauna/IR handlers vs automations → **B17** (subset; do not double-implement). Sequence → [`pipeline.md`](pipeline.md).

**DoD convention:** **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## Operator request (verbatim)

> create a pipeline item, very low prio, which goal is to make wanos useable for other homes as well, in which case it needs to be very clear which config is home-specific - lots of changes need to be made, put the list above, both what you suggested in previous answers and my list in the in-scope -

**Operator list (verbatim, 2026-08-14 Q4):**

> environment-specific = ip address of py, url, username, all idxs, hue key path, all credentials, sauna & ir: sht sensor use, number & config, sauna heater control, etc

**Process lock (2026-08-14 Q3):** when moving hardcoded site facts into config — **propose, ask, do not apply** until operator confirms. Collaboration-standards still win (no unsolicited patches).

---

## Goal

1. A second install can run the **same code** with **different home config**.
2. Operators can see **at a glance** which files/keys are home-specific vs engine.
3. No new hardcodes of the in-scope list (rule already always-on).

**Kickoff first:** inventory + docs (what is home vs engine). Code extraction is **many ships** — split only at kickoff (not this triage).

---

## In scope (home-specific — config **and** current code leaks)

### Operator list

* Pi **IP**, **URLs**, **usernames**
* **All IDX** numbers
* **Hue key path**
* **All credentials**
* **Sauna / IR:** SHT11 use, sensor **count** and wiring/config, **heater control**, and similar plant-specific control

### Config files (correct place today — must stay clearly “home”)

| File | Home content |
|---|---|
| `config.yaml` | `10.32.251.x` (Epson, Sonos, Onkyo), RFX names/hex, OWM `Borsbeek,BE`, MQTT user, kWh/water/PC power links, sauna/IR/bathroom1 PID & times, blinds travel, env schedule clocks, IDX **band** comments |
| `config_hardware.yaml` | GPIO pins, SHT11 count/wiring (sauna high/low, cinema, badk 1e), 3-phase sauna + IR + safety relays, doors, `indicator_lights` Hue IDXs |
| `config_hue.yaml` | Bridge IP, Hue group/device UUIDs |
| `config_zwave.auto.yaml` | Z-Wave node map (Pi-owned) |
| `entity_registry.auto.yaml` | entity_id ↔ idx |
| `automations.auto.yaml` | Rules, hide, auto-off, product types |
| `config_hue_presets.auto.yaml` | Colour presets |
| `config_lab.yaml` | Lab boot seeds keyed to this house’s IDXs |
| `helpers/wanos-sync.config.txt` | Pi host, `wannes`, remote root |
| Bootstrap / sudoers docs | Linux user, unit names |
| `.env` (not in git) | OWM, MQTT password, Hue application key, `SECRET_KEY` |

### Code that still assumes this house (extract or parameterize)

* `state_manager.py` — sauna composite **0.7×20001 + 0.3×20002**, hum from 20001, virtual **20101**; SHT locks `[20001, 20002]`; lab inject `[20001–20004]`
* `logic/history_ids.py` — `SAUNA_CALC_IDX = 20101`; **`HOST_HISTORY_IDXS`** allowlist
* `logic/sensor_history_manager.py` — **`SENSOR_META`** (idx → label/kind/unit) — see **P1**
* `hardware/actuators.py` — **topology** fixed: 3 sauna phases + IR + one safety GPIO (pins from config)
* `core/well_known_entities.py` — sauna door/probes, badk 1e vent/hum, Epson, SSR/WISC 5V
* `logic/automation_rules.py` — shower `WATER_PULSE` → badk 1e vent ON only; humidity band → Library rule **`Badk 1e ventilatie`** (Ship **B5** ✅ **2026-08-17**)
* `logic/history_manager.py` — doors **10001 / 10002**
* `core/entity_id_list.py` — IDX band → origin
* WISC / kiosk / Admin lab **HTML/JS** — hardcoded IDXs (`10001`, `51002`, `71036`, `72004`, `71038`, `20001`…, `72001`, …) and house copy
* Helpers: `hue_discovery.py` default IP; sync/bootstrap Pi identity

### Grey (call at kickoff)

* Auth tokens `user` / `kiosk` in `config.yaml`
* Timezone `Europe/Brussels`
* Overlap **B17** (sauna/IR hardcoded → automation assess)
* **G9–G13** new vendor bridges (IPs, tokens, device maps) — home pack when those ships land

---

## Out of scope (this triage)

* Implementing extraction now
* Inventing a second config system or settings UI unless operator asks at kickoff
* Changing Blockly cluster / F / G ships to wait on **P**
* Deleting working Borsbeek config

---

## Assess at kickoff

* Doc shape: which files are “home pack” vs engine (README / `docs/` inventory).
* Ship split (docs-only first vs code).
* Whether well-known eids stay as **names** in code (resolved via registry) vs all plant policy in YAML/rules.
* **B17** vs **P**: B17 may land first; **P** takes leftover plant-in-code.
* Sample `config.yaml` / hardware template without Borsbeek IPs (no secrets).
* **P1** first concrete extraction vs wait for full **P** inventory.

**P DoD (stub):** Kickoff assess recorded; home vs engine documented; extraction ships (if any) only after operator OK per item. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 P1 — Configurable sensor-history series 🔜 TODO

**Status:** open · size **high** · Sequence → [`pipeline.md`](pipeline.md)  
**Affinity:** Portability (hardcoded history contract → home config). Not Explorer chrome (**C**); not a new vendor bridge (**G**).

### Operator request (verbatim, 2026-09-10)

> triage this: we need to redesign this: now this is hardcoded, I need a configurable way of telling wanos which device to have history for and how

### Problem (today)

| Mechanism | Role | Pain |
|---|---|---|
| `SENSOR_META` in `logic/sensor_history_manager.py` | Hardcoded idx → `label` / `kind` / `unit` | Site IDXs + chart contract in Python |
| `HOST_HISTORY_IDXS` in `logic/history_ids.py` | Host/mains gauge allowlist | Same |
| `history.tracked_entities` in `config.yaml` | Opt-in entity_ids for utility ingest + History list | **Which** only — not **how** (kind/unit/ingest) |

Climate discovery and actuator `device_history` stay separate unless kickoff expands scope.

### Intent (delivery — lock at kickoff)

* One **config** place (prefer extend `history:` in `config.yaml`, not a second system / settings UI unless asked) that says **which** entity_ids get sensor-history **and how** (kind, unit, ingest mode: power W / absolute energy / fluid / host gauge / …).
* Remove (or shrink to engine defaults only) hardcoded `SENSOR_META` / `HOST_HISTORY_IDXS` site rows.
* Labels prefer live `device_metadata` / registry; config carries series contract, not house display names if avoidable.
* Product docs: [`docs/sensor_history.md`](../sensor_history.md).

### Out of scope (this triage)

* Implement / schema lock (needs **kickoff P1**)
* History UI redesign (**C**); HomeWizard-style power graphs (**C42**, ∥ this ship); actuator event history (**C36**); Sauna/IR History polish (**C33**)
* “Historize every device by default”

### P1 DoD (stub)

Kickoff locks config shape + migration of current Borsbeek rows; code reads config; `SENSOR_META` / host allowlist no longer site-hardcoded; docs match. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ✅ P2 — sync: shared `[MirrorExclude*]` + Pi `wlw-sync.sh` in wanos — Done 2026-11-14

**Status:** Done · size **mid** · Sequence → Done table in [`pipeline.md`](pipeline.md)

### Operator request (verbatim, 2026-09-15)

> put in triage for the sync-tool (in wanos repo) that the [MirrorExcludeFiles] section should be used for ALL three syncs

### Shipped

| Piece | Outcome |
|---|---|
| SSoT | `helpers/wanos-sync.config.txt` `[MirrorExcludeDirs]` / `[MirrorExcludeFiles]` for main + lcd + wlw |
| PC engine | `wanos-sync.ps1` — hardcoded lcd/wlw arrays removed |
| Pi tool | `helpers/wlw-sync.sh` in **wanos** reads same config |
| be90 | **No** `helpers/wlw-sync.sh` (stub removed on close-out; do not re-add) |
| bootstrap / LICENSE / `_lcd-agent` | Not excluded (deploy) |
| AI Studio | Names purged from sync/docs/pair rules; not in exclude list |
| Docs / rules | `docs/wanos-sync.md`, be90 `docs/wlw-sync.md`, both `wlw-sync-pair.mdc` |

**Product reference:** [`docs/wanos-sync.md`](../wanos-sync.md) · be90webserver `docs/wlw-sync.md`.

### P2 DoD

[x] Shared config for main / lcd / wlw  
[x] Pi `wlw-sync.sh` in wanos reads config; be90 script removed  
[x] AI Studio refs purged from sync/docs/rules  
[x] Pair docs + `wlw-sync-pair.mdc` both repos  
[x] **Last DoD:** audit docs against shipped behaviour (**2026-11-14**, incl. no-stub follow-up)  

---

## ✅ P3 — sync: quiet normal output (logs / sql / zip / LogCopy) — Done 2026-11-14

**Status:** Done · size **low** · Sequence → Done table in [`pipeline.md`](pipeline.md)  
**Affinity:** Portability / deploy tooling (`helpers/wanos-sync.*`).

### Operator request (verbatim, 2026-11-14)

> normal sync give too much info: I don't want to see a list of all logs or sqls or zips or whatever already copied - leave that for verbose (for both wanos and wlw):

### Kickoff locks (kept)

| # | Lock |
|---|---|
| 1–3 | Mirror / stats / log pulls still list in **normal** |
| 4 | WLW STATE: **normal** only when transferred; **verbose** every path |
| 5 | LogCopy / STATE **count** on done |
| 6 | `lcd` same as main / `wlw` |

### Shipped

| Area | Behaviour |
|---|---|
| LogCopy | Normal: `LOGCOPY: N files` + done; per-file only with `verbose` |
| WLW STATE | Normal: header/files only when rsync names the leaf + `(N transferred)`; verbose: every path |
| Docs | [`docs/wanos-sync.md`](../wanos-sync.md) § Normal vs `verbose` |

**Follow-up fix (2026-11-14):** duplicate rsync lines — `Invoke-Rsync` was returning the transfer array into the PS pipeline after `Write-SyncFileLine` (echo twice). Return only with `-CaptureOnly`; dedupe stdout/stderr; STATE counts only leaf-named transfers.

**Product reference:** [`docs/wanos-sync.md`](../wanos-sync.md). Code: `helpers/wanos-sync.ps1` (`Invoke-Rsync -CaptureOnly`, `Copy-WanosLogSnapshot`, `Invoke-WlwSqlitePullJob`).

### P3 DoD

[x] LogCopy quiet in normal (count + done); per-file only with `verbose` — main / lcd / wlw  
[x] WLW STATE: normal lists only actual transfers; no idle per-path spam  
[x] Mirror / stats / log pulls still list in normal  
[x] `docs/wanos-sync.md` matches  
[x] **Last DoD:** audit & update ALL `docs/**/*.md` (and root README) against shipped behavior (**2026-11-14**)

---

## P4 — sync: repo word + Pi WanOS mirror; PC checksum/LF align — Done 2026-11-30

**Letter:** **P4**. Size **mid**. **Close-out 2026-11-30.** (Former folded “P5 checksum/LF” lives here as part2.)

**Shipped summary:**

* PC + Pi sync require repo word (`wanos` / `wlw`; PC also `lcd`). Pi `helpers/wlw-sync.sh` mirrors WanOS and WLW clone → live.
* PC mirrors for **wanos** / **lcd** / **wlw** use `--checksum --no-times`.
* One LF-normalize SSoT: `helpers/wanos-sync.config.txt` `[LfNormalizeExtensions]` + `[LfNormalizeBasenames]`; normalize skips `[MirrorExclude*]`; `test` count (verbose = paths).
* Matching `.gitattributes` in wanos + be90; product docs + both `wlw-sync-pair.mdc` updated.

**Product reference:** [`../wanos-sync.md`](../wanos-sync.md) · be90 `docs/wlw-sync.md` · config `helpers/wanos-sync.config.txt`.

**DoD:** [x] Part1 + part2 code · [x] Docs/rules/gitattributes · [x] Last DoD audit sync docs vs shipped (**2026-11-30**). Live CRLF heal remains operator-owned (not a close blocker).

---

## 📋 P5 — startwanos.sh: bare invoke → service status 🔜 TODO

**Letter:** **P5**. **Sequence** #50 (parallel — no Ops7 prereq). **Affinity:** Portability / ops helpers (P track). Size **low**. **Not** a bugfix. **Triaged 2026-11-30.** **Kickoff locked 2026-11-30.** **Code landed 2026-11-30** — not closed (operator smoke).

**Operator request (verbatim, 2026-11-30):**

> close P4 and triage & kickoff this as P5: startwanos.sh:
> when no switches given: print the status of the wanos service (plural if applicable)

### Prereqs

None. Independent of Ops7 / sync.

### Verified facts (kickoff)

* Repo root `startwanos.sh`: elevates to root; switches `start` / `stop` / `restart` / `log` for **`wanos.service` only**. Bare / unknown → Usage + **exit 1**. No `status` switch.
* `_lcd-agent/startwanoslcd.sh`: same for `wanos-lcd-agent.service`, plus full `systemctl status --no-pager`. Bare still Usage + exit 1.
* **Units in this repo:** main app unit = `helpers/bootstrap/backend/wanos.service` → **`wanos.service`**. LCD = `wanos-lcd-agent.service` (other script). `firstboot.service` is panel one-shot, not day-to-day WanOS. Mosquitto/nginx/Z-Wave are host/Docker — **not** managed by `startwanos.sh`. → **only `wanos.service`** for this script (plural N/A).
* No dedicated product doc for `startwanos.sh` today.

### Locked 2026-11-30 (from answers)

| # | Lock |
|---|---|
| 1 | Bare (`$#` = 0 / empty `$1`) → **status** then **Usage** (incl. `status` in the brace list), exit **0**. Unknown words → Usage + exit **1**. |
| 2 | Explicit **`status`** → short status only (no Usage line), exit **0**. |
| 3 | **One unit only:** `wanos.service` in `startwanos.sh`; `wanos-lcd-agent.service` in `startwanoslcd.sh`. |
| 4 | Short one-liner: `unit: active (running), enabled since …` (omit since when not active). Missing: `unit: not-found`. Exit 0. |
| 5 | **Status path does not elevate** (no sudo). `start` / `stop` / `restart` / `log` keep sudo elevate. |
| 6 | **LCD:** same bare + `status` on `startwanoslcd.sh` (short status; replaces full `systemctl status`). |
| 7 | Docs: [`../bootstrap-main-pi.md`](../bootstrap-main-pi.md) day-to-day subsection; LCD install doc updated. No new standalone doc. |

### Open

Operator smoke on Pi: `./startwanos.sh` / `status` (no password); LCD same.

**Out of scope:** changing start/stop/restart/log (except no sudo on status); WLW helpers; Admin UI restart; managing mosquitto/nginx/zwave from this script.

**Shipped paths:** `startwanos.sh` · `_lcd-agent/startwanoslcd.sh` · product docs above.

**P5 DoD:** Bare + `status` short status without sudo; Usage for unknown; LCD parity; docs updated. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** (Code + docs landed; smoke open.)

