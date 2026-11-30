# ⚡ WanOS Phase P — Other homes / portability

Make WanOS **usable for another house**: engine stays generic; **home-specific** facts live only in clearly marked config (and docs). Today much of Borsbeek is YAML **and** duplicated in Python/HTML.

**Status:** Spec **stub**. **Very low prio** — last in pipeline (after **F** / **B15–B18**). **Assess at kickoff** before any extraction ship. **P4** triaged **2026-11-30** — kickoff locked. Not the portability epic.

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

## 📋 P4 — sync: PC and Pi CLI require a repo; Pi CLI can mirror WanOS 🔜 TODO

**Letter:** **P4**. **Sequence** #50 (parallel — no Ops7 prereq). **Affinity:** Portability / deploy tooling (same tools as **P2** / **P3**). Size **mid**. **Not** a bugfix. **Triaged 2026-11-30.** **Kickoff locked 2026-11-30.** **Code landed 2026-11-30** — not closed (no operator smoke of `test` / `run`).

**Operator request (verbatim, 2026-11-30):**

> triage a change to the cli & pc sync tools: both should act the same: always provide repo sync, so no PC sync tool wanos default-sp wanos-sync.bat run wanos - also add to the cli tool the same swithes: test/run and wanos/wlw -- assess & kickoff

> ok, info requires repo as well, that is more clearly

### Prereqs

**P2** is Done (shared `[MirrorExclude*]` + Pi `helpers/wlw-sync.sh` in this repo only). No Ops7 dependency. Parallel to **C46** / **G25**.

### Verified facts

* PC launcher `helpers/wanos-sync.bat`: a bare `test` or `run` targets main WanOS (`C:\data\git\wanos` → `wannes@10.32.251.30:/home/wannes/wanos`). `wlw` and `lcd` are optional words. `lcd` and `wlw` cannot be combined. There is no `wanos` word today.
* PC `run` is not mirror-only. Main `run` also pulls stats, logs, and sessionlog, then logcopy. `run wlw` pulls WLW logs and state, then logcopy. Main mirror is `rsync -avz --delete` (mtime). WLW mirror adds `--checksum --no-times`.
* Pi tool `helpers/wlw-sync.sh` only mirrors `/home/wannes/git/be90webserver/` → `/home/wannes/be90webserver/`. Modes are `test`, `run`, and `info`, plus `-v`. Compare is `--checksum --no-times --delete`. It reads the same exclude lists. No SSH, no log pull, no state pull. There is no `wanos-sync.sh`.
* This container does not have `/home/wannes/git/wanos` or `/home/wannes/wanos`. The workspace copies are `/workspace/git/wanos` and `/workspace/wanos`. The host paths are the ones the existing WLW script hardcodes, not something this session listed on the host.

### Locked 2026-11-30

| # | Lock |
|---|---|
| 1 | **LCD** stays a PC-only target (`wanos-sync.bat test\|run lcd`). Not a Pi CLI switch. |
| 2 | Pi tool stays **mirror-only**. PC `run wanos` / `run wlw` keep today's pull + logcopy. |
| 3 | Bare `test` and bare `run` are errors on both tools. Repo word is required: `wanos` or `wlw` (PC also `lcd`). |
| 4 | Pi WanOS mirror uses `--checksum --no-times` (same as Pi WLW). PC WanOS mirror stays `rsync -avz` (mtime). |
| 5 | Pi `info` stays and **requires** a repo word: `info wanos` or `info wlw`. It prints that repo's clone and live paths (and the git commands to pull or check out). No bare `info`. Supersedes the same-day note that `info` could run without a repo. |
| 6 | `push`, `pull`, `logcopy`, `diff`, `verbose`, and `codeimport` stay **PC-only**. Not added to the Pi script. On the PC, `push` / `pull` / `logcopy` / `diff` require `wanos`, `wlw`, or `lcd` the same way `test` / `run` do (no WanOS default). `codeimport` takes a folder, not a repo word. `verbose` stays an optional flag. |
| 7 | Pi script name stays `helpers/wlw-sync.sh`. |

Pi `wanos` path, same excludes as today: `/home/wannes/git/wanos/` → `/home/wannes/wanos/`. No second script under be90webserver.

### Open

None.

**Out of scope:** renaming the script, a be90 copy of the script, Pi-side log/state pull, changing what PC `run` pulls, LCD-from-Pi, bare `info`.

**P4 DoD (stub):** Both tools error when the repo word is missing. `test` / `run` plus `wanos` / `wlw` work on both. Pi `wanos` mirrors the clone onto the live tree and does not delete excluded Pi-owned files. Docs (`docs/wanos-sync.md`, be90 `docs/wlw-sync.md`, both pair rules) match. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**  
