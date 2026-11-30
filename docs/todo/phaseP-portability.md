# ⚡ WanOS Phase P — Other homes / portability

Make WanOS **usable for another house**: engine stays generic; **home-specific** facts live only in clearly marked config (and docs). Today much of Borsbeek is YAML **and** duplicated in Python/HTML.

**Status:** Spec **stub**. **Very low prio** — last in pipeline (after **F** / **B15–B18**). **Assess at kickoff** before any extraction ship. **P4** triaged **2026-11-30** — kickoff locked; part1 code landed; **P5 folded into P4** (checksum/LF align locks **2026-11-30**). Not the portability epic.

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

## 📋 P4 — sync: repo word + Pi WanOS mirror; PC checksum/LF align 🔜 TODO

**Letter:** **P4**. **Sequence** #50 (parallel — no Ops7 prereq). **Affinity:** Portability / deploy tooling (same tools as **P2** / **P3**). Size **mid**. **Not** a bugfix. **Triaged 2026-11-30.** **Kickoff locked 2026-11-30** (repo-word) + **extended 2026-11-30** (checksum/LF; folded former **P5**). **Part1 + part2 code landed 2026-11-30**. Not closed — operator smoke (`test`/`run`) + live CRLF heal still open.

**Operator request (verbatim, 2026-11-30) — part1:**

> triage a change to the cli & pc sync tools: both should act the same: always provide repo sync, so no PC sync tool wanos default-sp wanos-sync.bat run wanos - also add to the cli tool the same swithes: test/run and wanos/wlw -- assess & kickoff

> ok, info requires repo as well, that is more clearly

**Operator request (verbatim, 2026-11-30) — part2 (was P5, folded):**

> check synctool - why would the cli synctool copy lots more files (all?) and the PC synctool only the changed ones:

> for wlw, both PC and pi cli synctool pushes the same changed files - what is different from wanos and what would need to change to align everything?

> triage & kickoff - give open Qs

**Kickoff answers (verbatim summary, 2026-11-30):** 1 LCD yes · 2 add WanOS types + match WLW to extended set; uniform config-set · 3 normalize LICENSE · 4 same as wlw on test · 5 operator heals live · 6 fold into P4.

**Confirmed on Pi (2026-11-30):** `~/git/wanos/main.py` is LF; `~/wanos/main.py` is CRLF.

### Prereqs

**P2** is Done (shared `[MirrorExclude*]` + Pi `helpers/wlw-sync.sh` in this repo only). No Ops7 dependency. Parallel to **C46** / **G25**.

### Verified facts

* Part1 (landed): bare `test`/`run` errors; repo word required; Pi `wlw-sync.sh` mirrors `wanos` and `wlw`; PC also `lcd`.
* Pre-part2: WLW PC checksum + broad LF; WanOS/LCD PC mtime + `*.sh` only → CRLF on live. Part2: all PC mirrors checksum; LF set in config.

### Locked 2026-11-30 (part1)

| # | Lock |
|---|---|
| 1 | **LCD** stays a PC-only target (`wanos-sync.bat test\|run lcd`). Not a Pi CLI switch. |
| 2 | Pi tool stays **mirror-only**. PC `run wanos` / `run wlw` keep today's pull + logcopy. |
| 3 | Bare `test` and bare `run` are errors on both tools. Repo word is required: `wanos` or `wlw` (PC also `lcd`). |
| 4 | *(superseded by lock 8)* |
| 5 | Pi `info` stays and **requires** a repo word: `info wanos` or `info wlw`. |
| 6 | `push`, `pull`, `logcopy`, `diff`, `verbose`, and `codeimport` stay **PC-only**. |
| 7 | Pi script name stays `helpers/wlw-sync.sh`. |

### Locked 2026-11-30 (part2 — former P5)

| # | Lock |
|---|---|
| 8 | PC mirrors for **`wanos`**, **`lcd`**, and **`wlw`** all use `--checksum --no-times` (same as Pi `wlw-sync.sh`). Supersedes part1 lock 4 (“PC WanOS stays mtime”). |
| 9 | **One uniform LF-normalize set** in `helpers/wanos-sync.config.txt` (PC-read; all three repo words). Drop the hardcoded `$WlwLfNormalizeExtensions`-only path. Pi `wlw-sync.sh` keeps reading excludes only (no normalize on Pi). |
| 10 | **Extensions (locked union):** current WLW set (`.sh`, `.php`, `.js`, `.css`, `.svg`, `.csv`, `.py`, `.txt`, `.conf`, `.inc`, `.service`, `.timer`, `.sudoers`, `.json`, `.html`, `.htm`) **plus** `.yaml`, `.yml`, `.bash`, `.webmanifest`. **Basenames:** `LICENSE`. No `*.md` (mirror-excluded). |
| 11 | PC `test` for **wanos** / **lcd** / **wlw** all LF-normalize-preview like today’s WLW `test` (dry-run: show what would convert; no write when dry-run). `run` / `push` / `codeimport` write. |
| 12 | **`.gitattributes`:** WanOS and be90 both `eol=lf` for the locked extension set (keep in sync with the config section). |
| 13 | **Docs / rules:** `docs/wanos-sync.md` + be90 `docs/wlw-sync.md` + both `wlw-sync-pair.mdc` copies updated for checksum on all PC mirrors + shared LF config. |
| 14 | **Live heal:** operator-owned after ship (not agent DoD). |

**Config shape (lock 9):** e.g. `[LfNormalizeExtensions]` (one ext per line, with or without dot) + `[LfNormalizeBasenames]` (`LICENSE`). Exact section names at implement — one SSoT file already used by PC + Pi excludes.

Pi `wanos` path unchanged: `/home/wannes/git/wanos/` → `/home/wannes/wanos/`.

### Open

Operator smoke: PC `test wanos` / `test wlw` (normalize preview + checksum dry-run); after heal, PC and Pi WanOS dry-runs agree. Live heal is operator-owned (lock 14).

**Out of scope:** renaming the script; be90 copy of Pi script; Pi-side log/state pull; changing what PC `run` pulls; LCD-from-Pi; bare `info`; agent-run live heal.

**P4 DoD:**

**Part1:** Both tools error when the repo word is missing. `test` / `run` plus `wanos` / `wlw` work on both. Pi `wanos` mirrors clone → live without deleting excluded Pi-owned files.

**Part2:** PC `wanos` / `lcd` / `wlw` use checksum compare. One config-backed LF set drives normalize for all three; WLW uses the extended set. `test` previews normalize like WLW. `.gitattributes` + product docs + pair rules match. After operator heal, PC and Pi WanOS dry-runs agree when bytes match.

**Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## P5 — folded into P4 (2026-11-30)

No separate Sequence row. Spec + locks live under **P4** part2 above. Do not re-open **P5**.

