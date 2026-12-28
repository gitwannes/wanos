# ⚡ WanOS Phase C — Operator shell

Explorer / Admin / system UX polish **outside** Blocky, plus Admin force tools, HTML entrypoint renames, and Explorer History chart polish.

**Status:** Spec **LOCKED**. **C46** triaged + kickoff **2026-11-30** (open Qs, not locked). **C1 / C2 / C5 ✅ DONE** (Pi smoke **2026-08-09**). **C6–C9 ✅ DONE** (combined Pi smoke **2026-08-10**). **C10 ✅ DONE** (Pi smoke **2026-08-11**). **C18** / **C23** / **C22** / **C19** ✅ **DONE** (**2026-08-16**). **C27 ✅ DONE** (Pi smoke **2026-08-22**; shipped with **G15**). **C12 ✅ DONE** (Pi smoke **2026-08-23**). **C16 + C24 ✅ DONE** (**Pi smoke 2026-08-23**). **C29 ✅ DONE** (**Pi smoke 2026-08-27**). **C31 + C32 ✅ DONE** (**Pi smoke 2026-08-30** — combined ship). **C25 ✅ DONE** (**Pi smoke 2026-09-01**). **C34 + L3 ✅ DONE** (**close-out 2026-09-02**). **C35 ✅ DONE** (**Pi smoke 2026-09-03**). **C20 / C21 ✅ DONE** (**Pi smoke 2026-09-05**). **C38 + L4 ✅ DONE** (**close-out 2026-09-08**). **C39 ✅ DONE** (**close-out 2026-09-08**). **C41 ✅ DONE** (**close-out 2026-09-09**). **C37 ✅ DONE** (**OnePlus 12 smoke 2026-09-09**). **C40 cancelled 2026-09-09** (PID v2 not open). **C45** ✅ **Done 2026-11-14**. **C44** ✅ **Done 2026-11-14**. **C28** cancelled **2026-12-16**. **C47** ✅ **Done 2026-12-28** (operator smoke). **C47b** ✅ **Done 2026-12-28** (operator smoke). Queued: **C3 → C4 → C26 → C11 → C17 → C15 → C13 → C30 → C33 → C36**; **C42** ∥ **C33** / **G17** / **P1**; **C43** ∥ **C33** / **C36** / **C42**. See [`pipeline.md`](pipeline.md).

**Related:** Blocky → [`phaseB-blocky.md`](phaseB-blocky.md) (**B10A** / **B10C** / **B10B+D+E** / **B10F** ✅). Soft-hide → **B7**; auto-off → **B8** (both done). Device typing → [`_archive/phaseD-typing.md`](_archive/phaseD-typing.md) (archived). Sequence → [`pipeline.md`](pipeline.md).

**DoD convention:** every open subphase ends with **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** (see [`pipeline.md`](pipeline.md) § DoD / close-out).

**Moved to Blocky (B10A/B10B/B10C):** events catalog / scenes, rule enable, Hue Blockly bugs, toolbar Delete, dirty leave (~~multi-flow → **B11**~~ **B11** cancelled **2026-08-22**); soft-hide picker regression → **B10C** ✅.

---

## Size & subphases

| Subphase | Items | Character |
|---|---|---|
| **C1 — Explorer chrome** | Hidden + Favorites in presets pane; edit favorites | Frontend-only, fast |
| **C2 — Admin + system pages** | Planned Automations; bell; reboot; gear-only nav; leave-guards | Admin UI + one API |
| **C5 — History graphs** | Landscape filters; dew point; Y-axis snap; climate smooth (d/m/y) | Explorer History charts |
| **C6 — History flicker** | Soft auto-refresh without wipe/flicker (all chart families) | C5 soft-refresh follow-up · low |
| **C7 — Explorer follow-ups** | Favorites portrait; SSE filter restore; landscape chart chrome; legend dots | FE; C1/C5 leftovers · low |
| **C8 — Alert dismiss logs** | Banner + bell dismiss → `wanos.log` info (UX unchanged) | C2 dismiss follow-up · low |
| **C9 — Device-ref app logs** | All device-ref lines in `wanos.log` → `entity_id (name, idx N)` | Every integration · mid |
| **C10 — Explorer / History polish** | Plural Nodes; Planned past gone; Hue hex text; chart colors; binary/hits charts; omit scenes; filter+blinds | FE · mid |
| **C11 — Control vs History lists** | Re-assess Explorer Control vs History list membership (post–C10 scene omit) | Assess → decide · low |
| **C12 — Post-C10 polish** | Hue bri int; binary/Hue/audio duration ON; alert `produced_at`; Z-Wave `-term`; scene favorites; shutter lock; frost/dew; Hidden preset — ✅ **Pi smoke 2026-08-23** | FE + log · mid |
| **C17 — Alert dismiss persist** | Banner dismiss vs reload — **assess at kickoff** | Admin alerts · low |
| **C18 — Sensor live lag** | Explorer Control live lag after toggle — ✅ **Done 2026-08-16** | SSE / Q4–Q5 · mid |
| **C19 — History auto-refresh blank** | Auto-refresh black / title-only; keep settings + window — ✅ **Done 2026-08-16** | History charts · low |
| **C29 — Timers/Hidden NameError** | ✅ **Done 2026-08-27** — restored dropped `main.py` imports | Admin YAML APIs · low |
| **C20 — Bell Clear All** | ✅ **Done 2026-09-05** — Clear All = dismiss every visible bell row | Admin alerts · low |
| **C21 — AUTO OFF while OFF** | ✅ **Done 2026-09-05** — UI hide countdown when OFF | Explorer live · low |
| **C27 — Sunrise/sunset chrome** | ✅ **Done 2026-08-22** — Admin first row + Explorer ℹ popover; Pi smoke with **G15** |
| **C22 — Host “(no history)”** | Host CPU temp on history allowlist; load 5m/15m live-only — ✅ **Done 2026-08-16** | Host / History · low |
| **C23 — SSE SseClient unhashable** | EventSource dies ~25 ms — ✅ **Done 2026-08-16** (with **C18**) | SSE hub · low |
| **C16 — Day chart sliding 24 h window** | Fixed 24 h viewport; pan over `hires_days` hi-res; zoom-in only — ✅ **Pi smoke 2026-08-23** | History charts · mid |
| **C24 — Temp/hum day fullscreen** | Tab overlay; AH + Feels-like; 5 checkboxes; 3rd y-axis; CSV — ✅ **Pi smoke 2026-08-23** | History charts · mid |
| **C25 — Overlay dew likelihood + compare** | ✅ OWM dew%; compare; Admin **Outside weather** — **Pi smoke 2026-09-01** | History + Admin · mid |
| **C15 — Admin lab switch** | Move Enable lab controls → Debug Commands row; lab pane iff switch ON | Admin · low |
| **C13 — Merge hide + Timers & types** | Soft-hide as column on Timers & types; retire `hiddendevices`; page rename TBD | Assess → decide · mid |
| **C3 — Force ALL-OFF** | Admin reconciliation sweep | Admin tool + integrations |
| **C4 — HTML renames** | `commander`→`wisc`; `blocky`→`blockly`; login / post-auth links | Shell entrypoints |
| **C28 — LG TV skins** | ❌ **Cancelled 2026-12-16** — re-triage when wanted | Shell · TV · mid |
| **C26 — Frontend JS modularization** | Split `app.js` + `blockly.js`; shared helpers; `login.js`; **`reference.md` JS catalog** | FE maintainability · mid · after **C4** |
| **C30 — WISC douche session** | Live + last summary (liters hot/cold/total, €/min gas proxy, cost) | WISC · mid |
| **C31 + C32 — Sauna/IR analytics & power model** | ✅ **Done 2026-08-30** — combined ship; product SoT [`sauna-ir.md`](../sauna-ir.md) §4–5 | WISC + Admin + `power_analytics` · mid |
| **C34 + L3 — Sauna/IR polish + LCD logging** | ✅ **Done 2026-09-02** — [`sauna-ir.md`](../sauna-ir.md) §3.7 + §4 | WISC + Admin + analytics + LCD · mid |
| **C35 — Live IR UX + learn refresh** | ✅ **Done 2026-09-03** — [`sauna-ir.md`](../sauna-ir.md) §4 | WISC + Admin · low |
| **C38 + L4 — Session telemetry + LCD WISC + Real W gate + Admin polish** | ✅ **Done 2026-09-08** — [`sauna-ir.md`](../sauna-ir.md) §3.7 / §4.1 / §5.1a | Sauna analytics + LCD + Admin · mid |
| **C39 — Admin Sauna/IR pane + R_th + WISC water** | ✅ **Done 2026-09-08** — [`sauna-ir.md`](../sauna-ir.md) §4 | Admin + WISC · mid |
| **C41 — Sauna analytics + Admin/WISC polish** | ✅ **Done 2026-09-09** — [`sauna-ir.md`](../sauna-ir.md) §3.7 / §4 / [`sensor_history.md`](../sensor_history.md) §3 | Sauna analytics + shell · mid |
| **C33 — Sauna/IR History + runtime + nameplates + kWh ranges** | Explorer: sauna/IR like Sonos; learned U/V/W/IR W@100%; sauna kWh (`11001`) day/7d/m/y UX; WISC rad runtime (Admin dual timer → **C39** ✅) | History + WISC · mid |
| **C42 — HomeWizard-style power graphs** | Explorer History power charts in HomeWizard Energy style (G10 `810xx`) | History · mid · ∥ **C33** / **G17** / **P1** |
| **C43 — Explorer view presets polish** | Presets store Control/History; clear selected preset when filter/mode drifts | Explorer FE · low · ∥ **C33** / **C36** / **C42** |
| **C36 — Device event history modal** | Right-click device → History → modal table (ON / OFF / set % / …) | Explorer Control · mid |
| **C37 — Android PWA resume black screen** | ✅ **Done 2026-09-09** — warm resume force-SSE + overlay no x-cloak; OnePlus 12 smoke | Shell / SSE resume · mid |
| **C40 — Sauna PID v2** | ❌ **Cancelled 2026-09-09** — not open; re-triage when wanted | Sauna PID · mid |
| **C44 — UI SSE reconnect / NOT CONNECTED** | ✅ **Done 2026-11-14** — snapshot-fail retry + reboot re-link (`app.js`) | Shell / SSE · mid |
| **C45 — Sauna PID cold-start bias** | ✅ **Done 2026-11-14** — outside→bias linear schedule; [`sauna-ir.md`](../sauna-ir.md) §3.8 | Sauna PID · mid |
| **C46 — SHT11 fault banner** | bugfix: Admin “Hardware Bus Exception” has no time and never clears (`20001` / `20002`) | Admin banner · low |
| **C47 — Admin PC WOL** | ✅ **Done 2026-12-28** — Admin **PC WOL** modal + phone Admin paint; [`reference.md`](../reference.md) § Admin PC WOL | Admin · mid |
| **C47b — PC WOL transition auto-ping** | ✅ **Done 2026-12-28** — modal-open 15 s auto-ping; [`reference.md`](../reference.md) § Admin PC WOL | Admin · low |

**C1 → C2 → C5** shipped. **C6–C9** ✅ **2026-08-10**. **C10** ✅ Pi smoke **2026-08-11**. **C18** / **C23** / **C22** / **C19** ✅ **2026-08-16**. **C27** ✅ **2026-08-22** (with **G15** ship). **C12** ✅ Pi smoke **2026-08-23**. **C16+C24** ✅ **Pi smoke 2026-08-23**. **C29** ✅ **Pi smoke 2026-08-27**. **C31+C32** ✅ **Pi smoke 2026-08-30**. **C25** ✅ **Pi smoke 2026-09-01**. **C20/C21** ✅ **Pi smoke 2026-09-05**. **C38+L4** ✅ **close-out 2026-09-08**. **C39** ✅ **close-out 2026-09-08**. **C41** ✅ **close-out 2026-09-09**. **C37** ✅ **OnePlus 12 smoke 2026-09-09**. **C40** cancelled (PID v2 not open). **C45** ✅ **close-out 2026-11-14**. **C44** ✅ **close-out 2026-11-14**. **C28** cancelled **2026-12-16**. **C47** ✅ **close-out 2026-12-28**. **C47b** ✅ **close-out 2026-12-28**. **C26** after **C4**; **C11** after **C26**. **C17** → **C15** → **C13** → **C30** → **C33** → **C36**. **C42** may run ∥ **C33** / **G17** / **P1**. **C43** may run ∥ **C33** / **C36** / **C42**. NOT CONNECTED + admin **`vNN`** → **B10G ✅** (**2026-08-12**); overlay copy **B10L ✅** (**2026-09-05**); SSE retry **C44 ✅**. **C3/C4** later unless needed sooner.

---

## 📋 C1 — Explorer chrome ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-09**).

### Hidden + Favorites in presets pane

* Keep **both** in the **presets** pane (not the sticky filter pane).
* Each control: **label + toggle on one line** (not split / stacked).

### Favorites edit + Favorites filter

* **Edit / Done** (industry pattern): control next to Favorites (pencil / “Edit”).
  * **Idle:** no row checkboxes, no stars / indicators.
  * **Edit:** checkboxes on rows; tap toggles favorite; **Done** exits.
* Hide Favorites **filter** when there are **no favorites** (not when view-presets empty).
* Filter: show only when `actuatorFavorites.length > 0`; last favorite removed → clear filter + hide toggle.
* View-presets may store `favoritesOnly`; apply with zero favorites → ignore that bit + force filter off.

**C1 DoD:** Hidden + Favorites in presets pane (one line each); Edit/Done favorites; Favorites filter iff favorites exist. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-10** (re-audit).

---

## 📋 C2 — Admin + system-command pages ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-09**).

### Planned Automations pane

* No IDX; single-line rows: clock · countdown · label.
* **Scene** timers: **`Scene: {name}`** (catalog / rule name — not “System Macro / execute scene”). **G15 ship** also widened pane + backend catalog names for env schedule timers.
* Device timers: **`{name} → {state}`** (e.g. auto-off).
* Keep relative countdown (`in N min` / `in Nh Nm`); drop past/done entries (**C10**).

### Critical alerts in bell

* Bell **Admin-only**; criticals also in bell.
* **Two independent dismiss states** per alert: banner dismiss ≠ bell dismiss.

### Admin Debug: “Reboot Wanos”

* Restart **WanOS service only** (not host). Confirm modal. `POST /api/admin/restart` → 202 on accept.
* **Locked ops path:** passwordless sudo for the exact restart unit command (same pattern as existing `wisc-kivy` NOPASSWD). Not a stored password/hash; not silent process-exit as primary.
* Backend invokes `systemctl restart wanos.service` via that NOPASSWD grant (or equivalent thin wrapper later if desired).
* On failure: **UI error message**.
* Client reconnect UX (~60–90s timeout) after accepted restart.

### System-command header nav

* Pages: **`hiddendevices`**, **`lightingautooff`** (Admin label **Timers & types** — **D** ✅ [`_archive/phaseD-typing.md`](_archive/phaseD-typing.md)), **`zwave`**.
* Gear → Admin only; **no** Explorer / WISC / History / Automation joins. Clear page title.

### Discard + leave-guard

* Same pattern as **Blocky**: dirty → Cancel / Discard / Save on gear/browser leave.
* Applies to: soft-hide, auto-off, **and Z-Wave**.

**C2 DoD:** Timeline polish; bell/criticals with dual dismiss; reboot works on Pi (after Ops); three system pages gear-only; discard + leave-guard on hide / auto-off / zwave. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-10** (re-audit).

### Ops — passwordless restart (prereq for reboot DoD)

**Best / locked option:** sudoers NOPASSWD for the single restart command (narrow). Alternatives (polkit, self-exit + `Restart=always`, root helper) rejected as primary for C2.

**Bootstrap / procedure (source of truth for installs):**

* Script: [`helpers/bootstrap/backend/wanos_bootstrap_phase1.sh`](../../helpers/bootstrap/backend/wanos_bootstrap_phase1.sh) → `/etc/sudoers.d/wannes_sudo_policy`
* Guide: [`helpers/bootstrap/backend/wanos-install-backend.md`](../../helpers/bootstrap/backend/wanos-install-backend.md) § **5.4**

```text
wannes ALL=(root) NOPASSWD: /usr/bin/systemctl restart wanos.service
```

Verify as `wannes` (must exit 0, no password prompt):

```bash
sudo -n systemctl restart wanos.service
echo "exit=$?"
```

Checked on Pi (`wannes`, 2026-08-09): was **missing** (only `wisc-kivy` / `log2ram` NOPASSWD). Apply via bootstrap or §5.4 upgrade steps before reboot DoD.

---

## 📋 C3 — Force ALL-OFF synchronization sweep 🔜 TODO

**Admin shell tool.** Spec locked; schedule after **C2** unless needed sooner.

### Core philosophy

Due to the simplex nature of RF hardware (RFX) and the mesh fragility of Z-Wave, WanOS can experience **state desynchronization** — software reports OFF while hardware remains ON.

The **Admin Force Sweep** bypasses idempotency checks and transmits physical OFF commands so hardware matches software.

### Execution architecture

* **Integration isolation (parallel):** spawn independent async tasks per integration (Z-Wave, RFX, Onkyo, …).
* **Internal queuing (sequential):** within each integration, devices one-by-one.
* **300ms pacing:** `await asyncio.sleep(0.3)` after each OFF payload.

### Exclusion filter (safety)

* Explicit exclusion tag on critical devices (e.g. `ignore_global_off: true` / `admin_sweep_exclude: true`).
* Skip read-only / system monitoring integrations entirely.

### Trigger & flow

1. Kiosk / Admin fires e.g. `ADMIN_FORCE_SWEEP`.
2. Handler scans controllable devices, groups by `integration_id`, strips excluded.
3. Dispatch paced OFF sequences per integration.

### UI/UX

* Confirmation (modal or long-press).
* Toast on start; toast on completion (~10–20s for large Z-Wave nets).

### Success metrics

* RFX sniffer: clean spaced TX, no overlap.
* Z-Wave JS: no Dropped Message / Queue Full from the sweep.
* Excluded criticals untouched.

### Implementation blueprint

* **`config.yaml` / metadata:** exclusion flag on router plugs, Pi power, sauna controllers, etc.
* **`core/models.py`:** `ADMIN_FORCE_SWEEP` (or equivalent) event type.
* **`core/event_handlers/admin_handlers.py`:** aggregate, filter, `asyncio.create_task` per integration.
* **Integrations / dispatcher:** 300ms pace after each OFF.
* **Frontend:** Admin/Kiosk button, confirm modal, start/complete toasts.

**C3 DoD:** Sweep runs on Pi with pacing; exclusions honored; Admin UX confirms + reports completion. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 C4 — Rename HTML entrypoints 🔜 TODO

* `commander.html` → `wisc.html`
* **`blocky` → `blockly` everywhere** — **locked 2026-08-12:** identifiers, text, **`blocky.html` → `blockly.html`**, **`blocky.js` → `blockly.js`**, nav/data attrs (`data-wanos-nav`, routes), shell label **Blockly**. **Do not** rename to **`automations.html`** / **`automations.js`** (prior C4 draft **withdrawn**).

#### Operator requests (verbatim)

> rename commander.html to wisc.html and check/change links
> login page as well - this is the landing
> put in triage
> *(2026-08-24)*

**to be checked:** All links, redirects, shell nav, **login** (`login.html` + `/api/auth/login` `redirect`), kiosk, nginx/static routes, bookmarks, cache-bust `?v=` query params. Shell chrome — not editor semantics (**B19**). Old `commander.html` → redirect or intentional 404 (document).

**Open (lock at kickoff):** Today post-auth landing for `admin`/`user` is `/deviceexplorer.html`. Operator called login “the landing” — confirm whether **`redirect` becomes `/wisc.html`**, stays Explorer, or only link text/paths update while default stay Explorer.

**C4 DoD:** `wisc.html` + `blockly` names live everywhere operators hit; login + auth redirect paths updated as locked; no remaining `commander` / `blocky` entrypoint paths (except git history / intentional redirect); no `automations.*` entrypoint names; old URLs redirect or 404 intentionally documented. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

**C26 follows C4:** split **`blockly.js`** (post-rename) into `blockly-*` siblings — no interim `blocky-*` pass.

---

## ❌ C28 — LG webOS TV skins — Cancelled 2026-12-16

**Letter:** **C28**. **Pipeline:** Done (cancelled). Size **mid**. **Not G16** (power bridge ✅).

### Operator request (verbatim, 2026-12-16)

> cancel C28

**Original intent (archived):** LG webOS UA gate → simplified `deviceexplorer-tv` / `wisc-tv`; no admin; no History graphs. Re-triage when wanted.

---

## 📋 C26 — Frontend JS modularization 🔜 TODO

**Letter:** **C26**. **Sequence** → [`pipeline.md`](pipeline.md). **Depends on:** **C4** shipped (`blocky` → `blockly` rename live). **Cross-ref:** Automations Blockly scope → [`phaseB-blocky.md`](phaseB-blocky.md).

**Problem (verified):** post-**C4** `frontend/blockly.js` (today `blocky.js`) ≈ **6000** lines; `frontend/app.js` ≈ **5200** lines. Not a runtime crisis (Pi static serve, no bundler); **maintainability + page-weight** cost (navigation, merge conflicts, duplicated helpers). `login.html` loads all of `app.js` but uses only `loginApp()`.

#### Operator requests (verbatim)

> blocky.js and app.js are both approx 6000 lines long - is that a problem? if it is, is there a way to split or shorten these? no code  
> *(2026-08-22)*

> triage into pipeline, I would go with your recommendations  
> *(2026-08-22)*

#### Locked approach (triage **2026-08-22** — operator confirmed recommendations)

**Delivery style:** **Classic scripts** (not ES modules) — multi-`<script>` load order (same pattern as `wanos-shell.js`); shared helpers as **explicit globals** (`wanosGetAuthHeaders`, …). **No bundler** unless a later phase finds concrete need. ES modules deferred (Alpine `x-data="wanosApp()"` + inline HTML globals like `xyToHex` stay simpler on classic scripts).

**Incremental ship order (one seam per patch; Pi smoke between steps where behaviour touches UI):**

| Step | What | Notes |
|---|---|---|
| **1** | **`login.js`** | Peel `loginApp()` off `app.js`; `login.html` loads `login.js` only |
| **2** | **`wanos-common.js`** | `wanosRedirectIfNarrow`, `WANOS_WIDE_MIN_PX`, `wanosGetAuthHeaders`, `wanosLogout` — dedupe **`app.js`**, **`blockly.js`**, **`hiddendevices.js`**, **`lightingautooff.js`**, **`zwave.js`** (Alpine apps may keep thin `this.getAuthHeaders()` → common) |
| **3** | **`wanos-hue.js`** | Pure xy↔hex / preset wheel helpers (no DOM) — shared by app, blockly, commander inline |
| **4** | **Split `blockly.js`** | See **Locked filenames** below |
| **5** | **Split `app.js`** | See **Locked filenames** below |

#### Locked filenames (kickoff **2026-08-22**)

**Naming:** shared → `wanos-*.js`; Blockly siblings → **`blockly-*.js`** (post-**C4** names). Page Alpine apps stay single-file unless they grow.

**Shared**

| File | Role |
|---|---|
| `wanos-common.js` | Viewport redirect, auth headers, logout |
| `wanos-hue.js` | Hue xy↔hex math (pure functions) |
| `wanos-charts.js` | ECharts stale/dispose/resize (from `app.js` top) |
| `login.js` | `loginApp()` only |

**Blockly** (Automations page — load after `wanos-shell.js`, before Alpine binds):

```text
wanos-common.js → wanos-hue.js →
blockly-constants.js → blockly-entity.js → blockly-condition.js → blockly-action.js →
blockly-blocks.js → blockly-yaml.js → blockly-app.js
```

| File | Role |
|---|---|
| `blockly-constants.js` | Role sets, `BLOCKY_*` constants, opaque bag helpers |
| `blockly-entity.js` | Entity meta, allowed-for-role, dropdown option builders |
| `blockly-condition.js` | Condition/trigger shape, numeric compare, wake/gate wording |
| `blockly-action.js` | Action rich fields, Hue modal, Sonos/blinds/volume |
| `blockly-blocks.js` | `Blockly.Blocks.*`, toolbox, workspace resize/scroll |
| `blockly-yaml.js` | Read/write YAML, legacy v2 projection, orphan assert |
| `blockly-app.js` | `blockyApp()` Alpine only |

No monolithic `blockly.js` stub — **HTML lists script order** (classic scripts cannot auto-chain).

**Explorer shell** (per-page subset; full explorer/admin/history stack):

```text
wanos-common.js → wanos-hue.js → wanos-charts.js → wanos-sse.js →
app-explorer.js → app-history.js → app-admin.js → app.js
```

| File | Role |
|---|---|
| `wanos-sse.js` | `connectSSE`, reconnect guards, snapshot freshness (B10G/H) |
| `app-explorer.js` | List/filter/presets, control dispatch, device rows, Hue preset UI |
| `app-history.js` | History charts, session history, dew/AH helpers |
| `app-admin.js` | Admin toggles, alerts bell, lab, reboot (pathname-gated methods) |
| `app.js` | Thin `wanosApp()` composer + `init*Page()` router |

**Other page scripts** (unchanged names; load `wanos-common.js`):

| File | Pages |
|---|---|
| `hiddendevices.js` | Hidden devices |
| `lightingautooff.js` | Timers & types |
| `zwave.js` | Z-Wave config |
| `wanos-shell.js` | Shared shell (existing) |
| `iro.min.js` | Third-party colour wheel (vendor; note in catalog, no split) |

**Explicitly out of scope for C26:**

* Big-bang rewrite or framework migration
* Splitting into many tiny files without clear ownership seams
* Changing Blockly/YAML semantics or Alpine/ECharts integration rules (ECharts instances stay **outside** Alpine reactive data — see `app.js` header comment)

**HTML / cache-bust:** each new script gets a `?v=` bump on every page that loads it; update `PAGE_VERSIONS` in `wanos-shell.js` where applicable.

#### Docs — `reference.md` frontend catalog (in scope)

**Every WanOS-authored `frontend/*.js` file** must appear in [`docs/reference.md`](../reference.md) § **frontend/** when C26 ships — not only the new splits.

For each file, document at minimum:

| Field | Content |
|---|---|
| **Path** | `frontend/<name>.js` |
| **One-line role** | What the file owns |
| **Loaded by** | Which HTML entrypoint(s) and relative script order when non-obvious |
| **Key globals** | Functions/objects other scripts or inline HTML depend on (e.g. `wanosApp`, `xyToHex`) |

Include **`wanos-shell.js`**, all **`blockly-*` / `app-*` / `wanos-*`**, page apps (`hiddendevices.js`, …), and **`login.js`**. **`iro.min.js`**: vendor bundle — one line (third-party, not maintained in-repo). Remove or rewrite stale entries (today `reference.md` lists only `app.js` under frontend).

Script load matrices may live in `reference.md` (preferred SoT for operators/devs) with a short pointer from this section.

**C26 DoD:** Steps 1–5 shipped; no duplicate redirect/auth/Hue xy helpers across app + blockly + page scripts; login page no longer loads explorer/admin JS; all shell pages smoke OK; **`docs/reference.md` § frontend lists every shipped `frontend/*.js` file** per table above; **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 C5 — History graphs ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-09**).

**Explorer → History** chart polish (`deviceexplorer` / climate + host + utility charts) — **not** `sensorhistory` (sauna/IR session table), not Blocky, not B9A.

### Landscape filters

* Smartphone **landscape**: when a **chart is open**, filter chrome must not consume ~half the viewport.
* Compact pattern (collapse / drawer / icon-only / overlay) so the **chart owns** the screen.
* When no chart open: leave filter layout as today.

### Dew point

* On **temp/hum** graphs only; **hide dew** when humidity is missing (temp-only).
* FE-derived series (no DB storage required for C5).
* Values rounded to **1 decimal**.
* **Locked:** Sonntag Magnus (\(T\) in °C, \(RH\) 0–100). Buck-style constants considered, not used.

\[
\gamma(T, RH) = \ln\left(\frac{RH}{100}\right) + \frac{b\, T}{c + T}
\qquad
T_{dp} = \frac{c \cdot \gamma}{b - \gamma}
\]

Constants: \(b = 17.62\), \(c = 243.12\) °C (\(a\) unused in this form; no \(d\)).

### Y-axis autoscale

* Min/max from series in the **dataZoom window** (not full loaded series / fixed full-scale).
* Snap bounds / ticks by unit:

| Series / unit | Snap |
|---|---|
| Temperature (°C) — climate + host CPU temp | **5°** |
| Humidity (%) | **10%** |
| Host % (CPU, mem free, disk, log2ram, load) | **10%** |
| Power (W) | **10 W** |
| Water (L) | **10 L** (day); **50 L** (month/year) |
| Mains (V) | **5 V** |
| DB size (MB) | **50 MB** |
| Actuator level (0–100) | **10** |
| Actuator event counts | integer / auto (no fixed snap) |

### Climate line smoothing (day / month / year) ✅

**Why:** Day temp / humidity / dew charts used ECharts `step: "end"` plus sparse deadband samples → stair-step “jumps”.

**Locked / shipped:**

* **Day / month / year** climate series (temp, humidity, dew min/max): ECharts **`smooth: true`** — no `step`.
* FE draw style only (no extra DB samples).
* Actuator day `step: "end"`: out of scope.

**C5 DoD:** Landscape + chart open → filters compact; dew on temp/hum (formula above, 1 decimal); Y-axis from dataZoom window with snaps in table; climate day/month/year with `smooth: true` (no step); smoke phone + desktop. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-10** (re-audit).

---

## 📋 C6 — History auto-refresh flicker ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-10**).

**Origin:** operator report **2026-08-09**. C5 soft-refresh follow-up — **not** reopening C5 DoD. **Inspect done 2026-08-10**; approach locked below. **Code + Pi smoke 2026-08-10.**

* Explorer → History: on **60s auto-refresh**, chart **flickers** (line appears to reset then redraw).
* Scope: **all** History graphs (climate / actuators / host / utility; day/month/year as applicable).
* **Success bar:** series update in place; axes / zoom / selection preserved; no blank or wipe flash.
* **Out of scope:** first paint, chart family / row switch, manual range change (hard path unchanged).

### Inspect findings (locked)

* Soft path already exists: `refreshExplorerHistory` → `reloadSelectedSensorDetail({ soft: true })` — keeps ECharts instances and restores dataZoom %.
* Happy path does **not** dispose / `x-if`-remount; flash is elsewhere.
* **Primary cause:** soft updates still call `chart.setOption(opt, true)` (**notMerge**) in `_setHistoryChartOption` (and water / actuator period paths) → full wipe then redraw; default animation amplifies it.
* **Amplifiers:** triple `resize()` on soft path; `_bindHistoryYSnap` re-bind + immediate Y `setOption` (second tick).

### Locked approach (soft === true only) — shipped

1. Merge-style `setOption` via `_setHistoryChartOption(..., { soft: true })` — `{ notMerge: false, replaceMerge: ['series'] }`; hard path keeps `notMerge: true`.
2. Soft opts set `animation: false` / `animationDurationUpdate: 0`.
3. Soft path skips per-chart resize in ensure/setOption; **one** resize pass after draw in `reloadSelectedSensorDetail`.
4. Water + actuator period charts use the same soft helper.
5. Hard open/switch unchanged.

**C19 amendment (2026-08-16, does not reopen this DoD):** soft `replaceMerge` is `['series', 'dataZoom']` (saved zoom copied onto the option first); ECharts rebinds when `getDom()` ≠ the live node. See § **C19**.

**C6 DoD:** Soft auto-refresh updates series without visible reset/flicker; axes/zoom/selection kept; Pi smoke all chart families. **Bundle Last DoD** with C7–C9: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior. — ✅ **2026-08-10** (Pi smoke + docs).

---

## 📋 C7 — Explorer follow-ups ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-10**).

**Origin:** operator reports **2026-08-10** (screenshots). C1/C5 leftovers — **not** reopening those DoDs. FE-only. **All four bullets in this ship.** **Code + Pi smoke 2026-08-10.**

### Favorites row — smartphone portrait

* **Smartphone portrait only** (`max-width: 640px` + `orientation: portrait`): two rows — (1) clear + chips **1–5** + pencil; (2) **Show Favorites** + Edit/Done + **Hidden devices** — row 2 **must not wrap**; **smaller** label/control chrome so the full labels fit.
* Labels: filter = **Show Favorites**; admin toggle = **Hidden devices**.
* **PC / landscape:** single row (chips left; Show Favorites + Edit + Hidden devices + pencil right) — unchanged from pre-portrait layout.

### Filters after SSE reconnect

* Bug: Device Explorer open; after **SSE drop/reconnect**, active filters (e.g. status **ON**) look inactive (not blue) and list not filtered; toggling away and back fixes it.
* Code today: `searchQuery` / `typeFilter` / `statusFilter` / `sortMode` saved in `sessionStorage` (`wanos_active_filters`); SSE `connectSSE` does **not** clear them — fix re-apply / select↔model sync after snapshot so **all four** restore with correct **blue active** styling.
* **Scope (locked):** Control **and** History — they share one Alpine app and the same four filter fields; one fix covers both. Smoke both after SSE drop/reconnect. No History-only filter feature.

### Landscape chart — full bleed (C5 follow-on)

* Smartphone **landscape + chart open** (same gate as C5 filter collapse): also hide **Control | History** picker and the **“Filter collapsed · …”** hint row so the graph owns the screen.
* Smartphone **landscape** (same gate): filter bar is **not sticky** — scrolls away with the list (vertical room too tight).
* Portrait / no chart / PC: sticky filters unchanged. Portrait / no chart: Control|History visible as before.

### History legend — no marker dots

* All Explorer History chart legends: show **line style/color only** — **remove** legend marker dots (graph series stay lines without point markers).

**C7 DoD:** Portrait favorites no overlap; SSE reconnect restores filters + blue active (Control + History); landscape+chart hides Control/History + collapsed hint; legends without dots; Pi smoke phone portrait/landscape. **Bundle Last DoD** with C6/C8/C9. — ✅ **2026-08-10** (Pi smoke + docs).

---

## 📋 C8 — Alert dismiss → app log ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-10**).

**Origin:** operator request **2026-08-10**. C2 dual-dismiss follow-up — **not** reopening C2 DoD. **Code + Pi smoke 2026-08-10.**

* When an operator dismisses a **UI banner alert** or a **bell alert**, write an **`info`** line to the WanOS app log (`/var/log/wanos/wanos.log`).
* Both dismiss paths (independent per C2).
* **Pure log only:** banner/bell dismiss **UX and FE-local dual-dismiss state unchanged**. Do **not** call server `ALERT_DISMISSED` / `AlertManager.dismiss_alert` for this (that removes the alert from shared state and fights dual dismiss). Fire-and-forget log write; log failure must not undo UI dismiss.
* **No alert id** in the log line (UI uuid only — not useful for ops).
* **`level=`** = UI alert severity already on the alert: `info` | `warning` | `error` | `critical` | `success` (not logger ERROR/WARNING). The log record itself is still **`info`**.
* Banner shows **`critical` only**. Integration connection transitions use UI `error` / `success` (bell only) and separately log ERROR / INFO to `wanos.log`.

**Locked line shape:**

```text
Alert dismissed (banner): level=<level> "…message text…"
Alert dismissed (bell): level=<level> "…message text…"
```

**Shipped mechanism:** FE `dismissBannerAlert` / `dismissBellAlert` → `publishEvent("ALERT_UI_DISMISSED", { surface, level, message })` → `handle_alert_ui_dismissed` logs `info` and returns no state change. Existing non-critical bell `ALERT_DISMISSED` clear path unchanged.

**C8 DoD:** Banner dismiss and bell dismiss each produce an `info` line as above in `wanos.log`; dismiss UX unchanged; Pi smoke both paths. **Bundle Last DoD** with C6/C7/C9. — ✅ **2026-08-10** (Pi smoke + docs).

---

## 📋 C9 — Device-ref lines in app log ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-10**).

**Origin:** operator inbox **2026-08-10** (started as Z-Wave Command Sent; **widened 2026-08-10**). Shell/ops visibility — **not** Blocky. Size **mid**. **Code + Pi smoke 2026-08-10.**

* **Target log:** `/var/log/wanos/wanos.log` (app / integrations).
* **Scope:** **every** app-log line that **references a device**, across **every integration** (Z-Wave, RFX, Hue, media/Onkyo, …) — not only Z-Wave Command Sent / FORCED.
* **Canonical shape** (same as automation `format_device_ref`): `entity_id (name, idx N)`  
  Example: `Set media_player.buro (buro, idx 60006) to OFF`  
  Z-Wave examples today that must gain the ref:  
  `⚡ [FORCED] Z-Wave Command Sent: 66/37/2 -> OFF` / `[Z-Wave] Command Sent: 31/37/1 -> ON`.
* **Automation log:** already uses `format_device_ref` — audit only for stragglers; main work is app/`wanos.log` integration lines.
* Fallbacks when name/entity_id missing: follow existing `format_device_ref` thin-meta rules (`entity_id (idx N)`, `idx N (name)`, `idx N`).
* **Shipped:** `format_device_ref` / `device_entity_id` live in `core/models.py`; integrations (Z-Wave, RFX, Hue, Onkyo, Sonos), hardware SHT11, sensor-failure handler, and automation sweeper/shower lines use it. `AutomationEngine.format_device_ref` delegates to the core helper.

**C9 DoD:** All device-ref lines in `wanos.log` use `entity_id (name, idx N)` (or thin fallbacks); every integration covered; Pi smoke representative paths (incl. Z-Wave forced + normal). **Bundle Last DoD** with C6–C8. — ✅ **2026-08-10** (Pi smoke + docs).

---

## 📋 C10 — Explorer / History polish ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-11**).

**Origin:** operator screenshots + inbox **2026-08-11**; decisions locked **2026-08-11**. Shell only — **not** Blocky (**B10F**), **not** G2 bri/bridge truth. **One ship.** Size **mid**. **Spec LOCKED**. **Code + Pi smoke ✅ 2026-08-11**.

| # | Item |
|---|---|
| 1 | **Plural** — Explorer count badge: `1 Node` / `N Nodes` (not `1 Nodes`) |
| 2 | **Planned Automations** — when a timer is **done** (will not run again / deadline past), **remove it from the list**. Must not stay visible as **`imminent`** (pre-fix: UI mapped `diff <= 0` → `imminent` while stale `active_timers` could linger). **Not** Automations SR/UR fire-status copy (`Will fire` / `Has fired` / …). Future relative labels (`in N sec` / `in N min` / …) **unchanged**. |
| 3 | **Hue detail** — remove **COLOR OUTPUT** hex **text** row only; **keep** color wheel + presets (match Hue app) |
| 4 | **Climate chart** — series line colors must match legend/tooltip (temp ↔ dew-point swap observed) |
| 5 | **History charts — Level / ON·OFF / hits** — see locked rules below |
| 6 | **History list** — omit **all** rows with `type === "scene"` (UE **and** SE synthetic catalog-event history, e.g. cinema). Keep real devices (incl. motion). Control vs History membership divergence → **C11** (not this ship). |
| 7 | **Search edge** — filter matching state text (e.g. `60` → 60% closed blinds): dragging the slider must not drop the row from the list mid-edit / lose the change |

### Item 5 — locked chart rules (shipped)

**A — Binary (ON/OFF on Y, not numeric Level)** — all History actuator charts **except** the non-binary set and motion: switches, non-Hue lights, door, Epson/projector, and any other actuator not listed in B/C.

**B — Non-binary (keep numeric / existing continuous charts)** — Hue; Sonos; Onkyo; blinds; temp; hum; host CPU temp; memory; disk; voltage; cpu; kWh/energy; load; DB size; Power (W); Water (L); log2ram.

**C — Motion = hits (not ON/OFF, not “Level”)**  
* **Day:** keep impulse/hit spikes; Y labels: **blank** at bottom (idle), **`hit`** at top; **no** series/axis name **Level**; **no** numeric **0** / **100** labels.  
* **Month / year:** **# hits** per bucket only (not binary); drop Level min/max for motion; axis/series = hits language.

### Out of scope

* G2 Hue bri/xy bridge truth; G5 ✅ cinema rolluik half; B10F Automations chrome; integration log prefixes → **G7**.
* Control vs History list membership product model → **C11**.
* Automations SR/UR fire-status timing strings (different surface).

**C10 DoD:** Items 1–7 fixed on Pi (phone + desktop where relevant); all `type === "scene"` gone from History list; binary charts read ON/OFF; motion day = hit Y-labels, month/year = hit counts; Planned past/done entries absent from list (not stuck `imminent`); Hue hex text gone, wheel remains; filter+blinds drag keeps row + applies command. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-11** (Pi smoke + docs).

---

## 📋 C11 — Control vs History list membership 🔜 TODO

**Origin:** C10 item 6 lock (**2026-08-11**). **Not** part of C10 ship.

**Problem:** Explorer **Control** membership (`dashboard_events` / devices) and Explorer **History** list membership (history DB idxs + metadata, incl. former `type === "scene"` catalog rows) are **not the same model**. C10 only omits all History `scene` rows; it does not unify the two lists.

**Scope (assess → decide → impl if needed):** document current divergence; decide whether Control and History should share one membership rule (and what happens to SE/UE event history, hidden devices, utilities, etc.); then implement or explicitly defer with rationale.

**Out of scope:** C10 polish items; Blocky Library UE/SE/SR; G2; **G5** ✅; Host history allowlist (**C22** ✅ — CPU temp recorded; load 5m/15m live-only).

**C11 DoD:** Written decision in this file + pipeline; if impl: Pi smoke for Control + History list parity rules; **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 C12 — Post-C10 polish ✅ DONE

**Origin:** operator inbox **2026-08-11**. **Kickoff locked 2026-08-23**. **Pi smoke:** ✅ **2026-08-23** (operator). **Last DoD docs audit:** ✅ **2026-08-23**.

### Shipped summary

| # | Shipped |
|---|---|
| 1 | Hue Explorer bri: integer **1–100** (`_clampHueBri`); display + slider |
| 2 | Binary month/year **duration ON** (`minutes_on` int / `hours_on` 1 decimal); clip; carry-in; open→now |
| 2′ | **Hue + audio** month/year: duration ON only (no Events / Level min/max); day stays Level. **Blinds:** Events + Level min/max unchanged |
| 2″ | Duration Y-axis: month snap ±10 min, year ±1 h; tick interval ~5 labels |
| 3 | Motion **75xxx** soft-hidden — docs only (`sensor_history.md`); hits model unchanged |
| 4 | Alert dismiss log: `produced_at=YYYY-MM-DD HH:MM:SS` (UI `timestamp` stays short) |
| 5 | Z-Wave config search: AND + `-term` (name / path / idx) |
| 6 | Scene favorites: UUID strings (not `Number(uuid)→NaN`) |
| 7 | Blinds FE ui-lock = hub formula; `system.blinds_default_travel_time_secs` + `blinds_travel_times` |
| 8 | Day frost (temp &lt; dew → red, width **4**); **dew off** month/year (RH stays) |
| 9 | Manage Presets **Hidden** row + chip: admin-only |

**Out of scope (unchanged):** G2 bridge; C11; C16/C24/C25.

**C12 DoD:** ✅ Items 1–9 + follow-ups on Pi; Last DoD docs audit **2026-08-23**.

*(Former **C14** folded into **B10G** ✅ **2026-08-12**.)*

---

## 📋 C15 — Admin lab switch relocation 🔜 TODO

**Origin:** operator inbox **2026-08-12**. Admin UI — **not** Blocky. Size **low**. Sequence: **after C12** (or with **C13** admin churn).

**Operator request (verbatim):**
> - move "enable lab controls" to system admin pane (the only one left on the admin page) under "debug commands" (no button, but a switch, sits in same row as buttons for other functions) - lab mode pane only opens / is visible when this switch is on

**Operator lock-in (2026-08-12):** Today the lab card **header is always visible** with the enable switch on the right. **Target:** move switch to **Debug Commands** row; **entire lab pane hidden by default** (no header, no simulator) until switch **ON**.

**Locked triage intent:**

* Move **Enable lab controls** from Lab card header → **System Commands** card, **Debug Commands** section — **toggle switch** on the right (same row pattern as Entity Registry Check / Test UI Alert; not a GO button).
* **Lab Mode Manual Simulator** (header + body) **`x-show` only when switch ON** — nothing lab-related visible when OFF.
* Disabled-when-hardware-live rules unchanged (SHT11/GPIO guard).

**C15 DoD:** Switch in Debug Commands row; **no lab UI when OFF**; full lab pane when ON; Pi smoke enable/disable + simulations guard. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 C17 — Alert banner dismiss vs reload 🔜 TODO (assess)

**Origin:** operator inbox **2026-08-13** (screenshot 1 — Admin critical banners). Extends **C2** / **C8**. Size **low**. Sequence: **after C12**.

**Covering operator request (verbatim):**
> - the modal after load for the automation page: don't display it after load but have a small button top-left (right of the page-version) that displays it
> - + 4 screenshots attached

**Operator request (verbatim from screenshot):**
> msgs re-appear after dismissal and page reload

**Fact (today):** Banner dismiss is **FE-session only** (C2 dual dismiss; C8 does not call server `ALERT_DISMISSED`). Reload restores still-active criticals.

**Assess at kickoff (not locked):**

* Persist dismiss across reload **while the fault is still true** vs only hide until that incident is gone / next new occurrence.
* Bell vs banner (C2 dual dismiss) — whether persist applies to both.
* Store: localStorage vs server instance id — pick with the semantics above.
* Do not reopen C8 log shape except as needed for an instance key.

**C17 DoD:** Assess decision recorded in this file; if impl: Pi smoke Admin dismiss + reload per that decision. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

**Out of scope:** Admin bell **Clear All** — ✅ **C20** (**2026-09-05**).

---

## 📋 C18 — Sensor live update lag ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-16**) — both locked repros (Hue OFF → wastafel Control; Hidden physical ON → Hue + Sonos). No NOT CONNECTED.

**Origin:** operator inbox **2026-08-15**. Size **mid**. Sequence: **∥ cluster** after **B10H** ✅ (needed live EventSource — **C23** ✅ same day).

**Operator request (verbatim):**
> did i already put this in the pipeline? sensors seems lagged since the "positivistic" fix (and the bug that came before that)? it seems that the sensors don't always update direcctly (they did before)

*(“positivistic” = **optimistic** UI lock — see below.)*

### Shipped (2026-08-16)

Live Control siblings follow RAM at **request success** or **0.5 s** (`core/command_commit.py`). Clicked row stays **t = 0** optimistic (`uiLocks`). Integrations **`create_task`** I/O (drain does not `await` Hue PUT). YAML follow-ups run in the **same drain**. Drain SSE snapshot **holds** in-flight idxs at `old_val` until apply; `c18_commit` applies/reverts (bypasses `uiLocks` on snap-back). Fail before reveal: siblings stay old. Fail after: snap RAM + UI + bell `ERROR: Command failed: {format_device_ref} → ON|OFF`.

**Why ~10 s (measured, not the kickoff Hue-PUT lock):** B10H `SseClient` in a `set` was unhashable (**C23**). EventSource died in ~25 ms; UI caught up on REST reconnect/watchdog. Pipe repair: `@dataclass(eq=False)`, immediate SSE `ping`, pure ASGI middleware, no HTTP/2 `Connection` header.

### Pipeline check (2026-08-15) — was **not** already queued

Checked Sequence, Inbox, and phase files: **no** existing item for sensor live-lag after the optimistic toggle fix. This subphase is the first record.

### Related shipped work (not this item)

| When | What | Where |
|---|---|---|
| **B10H** ✅ **2026-08-12** | Event-driven SSE replaced the **0.5 s poll**. Operator later described this as **the bug that came before**: stale **ON** echoes became visible on light toggles. Shipped as cold-load / flicker fix — **not** as remaining sensor lag. | [`phaseB-blocky.md`](phaseB-blocky.md) § B10H; [`pipeline.md`](pipeline.md) Done |
| **Optimistic UI + `uiLocks`** **2026-08-14** | Explorer light/switch toggle: mutate local `state.devices` immediately + short **`uiLocks`** so SSE cannot snap the checkbox back. Implemented **immediately** (not parked). Docs never mentioned a sensor-lag follow-up. | `frontend/app.js` `injectLabHubStateChange` + devices-domain SSE filter; chat [Item triage and adjustments](8196459f-b496-49cd-8ab9-181ed445571e) |

**B10H effect (from that triage):** device deltas hit the browser in tens of milliseconds. The same stale ON report arrived **before** the lamp had moved. Alpine rebound `:checked="item.is_on"` → OFF→ON flicker. Speakers/shutters already had optimistic local state + locks; lights/switches did not — until the 2026-08-14 fix.

### Kickoff Q&A (operator 2026-08-15) — surface / symptom **locked**

| # | Question | Answer |
|---|---|---|
| 1 | Surface | Explorer **Control** live numbers |
| 2 | Which sensors | **All** |
| 3 | What lag looks like | Value **does** update, but **(lots of) seconds later** |
| 4 | Correlate with toggle? | **Mostly after something is toggled** |

Quiet Explorer (no recent ON/OFF) is **not** the main repro. History **charts** stay **C19** ✅. History-tab live numbers and WISC/kiosk were **not** reported — out of C18 unless a later repro says otherwise.

### Pi repros (operator 2026-08-15) — **locked**

**Repro 1**

> example: I switch on "badk 1e Hue" and then switch on "badk 1e wastafel"
> all ok - then I switch off "badk 1e Hue", the automation immediately switches "badk 1e wastafel" off, but the UI lags quite a while
> no disconnetion appears, just the "OLD" state

Clicked: Hue `hue.group.badk_1e_hue` (optimistic OFF). Sibling: Z-Wave `zwave.badk_1e_wastafel` stays OLD ON in Control. Physical OFF is immediate. No overlay.

**Repro 2**

> another example: I switch on "badk 1e hue physical" (in "hidden devices",) then move immediately to the non-hidden devices view: "badk 1e hue" and "badk 1e sonos" should be ON, but they are not - only after a few seconds they seems to switch on
> this was not the case in the past - the switch was immediate

Clicked: Hidden-view Z-Wave `zwave.badk_1e_hue_physical` (Explorer **Hidden devices** toggle, `showHiddenNodes` — row is in `deviceexplorer_hide`). Then Hidden off. Hue group + Sonos (`media_player.badk_1e`) still show OFF for seconds. Used to be immediate (pre-B10H 0.5 s poll).

### Cause **locked** (2026-08-15) — **superseded at ship**

Kickoff lock: drain awaits Hue PUT before SSE. **Shipped finding (2026-08-16):** that was real drain hygiene (`create_task` kept) but the ~10 s UI lag was a **dead EventSource** (**C23**). Keep the Q4/Q5 contract below; do not treat Hue-PUT-await as the 10 s generator.

**DoD width locked:** Explorer **Control live rows** that were not the optimistic click — Hue, Z-Wave lights, Sonos, climate sensors, any sibling updated in the same drain. Not climate-only. Not History charts (**C19** ✅).

### UI timing contract (operator 2026-08-15) — **locked**

| # | Decision |
|---|---|
| **1** | **Clicked** row flips at **t = 0** (optimistic, as today). 0.5 s rule is for **other** Control rows. |
| **2** | Switch other rows to RAM at **0.5 s**, or **earlier** if the outbound command reports **success** before 0.5 s. |
| **3** | Same policy for **all** commandable devices (not Hue-only). |
| **4** | Success/fail = **request-level** (table below). Silent skip = **fail**. Not “device did it.” |
| **5** | Bell + log copy locked below. |

Fail **before** 0.5 s (and before any success): **do not** switch those rows. Fail **after** they already switched: **snap back** + error bell + app-log ERROR.

#### Q4 — success / fail (**locked** 2026-08-15)

Request-level only. Device echo is out of C18.

| Integration | **Success** | **Fail** |
|---|---|---|
| **Hue** | PUT **200** or **207** (207 body errors **not** parsed — today’s meaning) | HTTP not 200/207; network/exception; **no UUID / no session / empty payload** |
| **Z-Wave** | `publish()` returns without exception (MQTT connected) | MQTT down (publish skipped); `MqttError` |
| **Sonos** | OFF: `_pause_speaker` returns; ON: `_start_playback` is **true** | Exception; ON and playback did **not** start |
| **Onkyo** | `write` + `drain` complete | Exception; **no TCP writer** |
| **Epson** | `power()` returns **True** (includes today’s read-timeout → True) | `power()` returns **False** |
| **RFX** | `transport.write` completed | Port dead; parse/protocol error; write exception |

GPIO local PWM is not this confirm path. OWM is not a device command. Hue 207 and Epson timeout stay today’s meaning (not extra C18 scope).

#### Q5 — bell / log (**locked** 2026-08-15)

Bell **error** (not banner): `ERROR:` prefix so AlertManager stays bell-only.

* Bell: `ERROR: Command failed: {format_device_ref} → ON` (or `OFF` / the attempted state).
* App log ERROR: same + integration tag + reason (`HTTP 503`, `MQTT publish skipped`, exception text).

Example bell: `ERROR: Command failed: hue.group.badk_1e_hue (badk 1e Hue, idx 51001) → OFF`

### Out of scope

* **C12** item 7 shutter debounce / **C12** frost line.
* **C16** sliding 24 h History window.
* **C19** History auto-refresh blank chart — ✅ **2026-08-16** (points at **C6**; did not reopen C6).
* **G3** ✅ OWM outside poll cadence (**10′**; was 30′).
* **B10H** deferred list/v2 cache; **G8** boot autostart.
* Reopening the optimistic **light/switch** toggle on the **clicked** row (that path is working in these repros).

**C18 DoD:** ✅ **2026-08-16** — kickoff contract shipped; both Pi repros OK; live EventSource (**C23**); Last DoD docs audit this close-out.

---

## 📋 C19 — History auto-refresh blank chart ✅ DONE

**Operator smoke:** ✅ OK on Pi (**2026-08-16**) — leave-open >60s; series stay drawn.

**Origin:** operator inbox **2026-08-15**. Explorer History charts — **not** C18 live sensor lag, **not** C16 sliding window. Size **low**. **Regression of C6** (Done) — **did not reopen C6 DoD**. Soft-refresh intent: § **C6**.

**Operator request (verbatim):**
> bug: when graph updates automatically, shows nothing: black, only title, eg "Temperature / humidity last 24 hours" no graph at all - re-opening the graph: visible again // auto-refresh should keep ALL graph settings without flicker! also window

### Shipped (2026-08-16)

Explorer History 60s auto-refresh (`refreshExplorerHistory` → soft `reloadSelectedSensorDetail`) keeps series in the chart box (no title + dark-empty plot). Settings + titled windows (last 24h / month / year) and zoom/selection kept. Hard open/switch unchanged. **C16** keeps this no-wipe refresh.

Both 60s-path defects were patched (cause not isolated on Pi; combined fix smoked OK):

* **Stale instance:** `_ensureHistoryChart` / `_ensureActuatorChart` dispose + re-init when `getDom() !== el`; skip `setOption` / `resize` on detached nodes; `$nextTick` after list reload and before soft draw.
* **Soft merge:** `setOption` `{ notMerge: false, replaceMerge: ['series', 'dataZoom'] }` (saved zoom copied onto the option); series `id`s; if merge drops drawable series, full `notMerge` replace (no dispose).

### Kickoff Q&A (operator 2026-08-15) — **locked**

| # | Question | Answer |
|---|---|---|
| 1 | Which charts | **All** Explorer History charts (climate / host / utility / actuator; day / month / year as shown) |
| 2 | Cadence | **Every** auto-refresh (~**60s**), not intermittent |
| 3 | What “blank” looks like | Title stays; **dark empty chart box** (plot gone, box still there) |
| 4 | Zoom / pan needed? | **No** — default window; still **keep** window + settings on refresh (**C6**) |
| 5 | Which page | **Explorer History** only — not `sensorhistory.html` |

**Out of scope (unchanged):** Reopening **C6** as a Done phase; **C18** live Explorer numbers; **C12** frost line; **C16** sliding window; standalone **`sensorhistory.html`**.

**C19 DoD:** ✅ **2026-08-16** — Pi smoke leave-open >60s; series + window kept; Last DoD docs audit this close-out.

---

## 📋 C29 — Timers & types + Hidden NameError (missing imports) ✅ DONE

**Operator smoke:** ✅ **Pi smoke 2026-08-27** — Timers & types load/save; Hidden devices save.

**Origin:** operator screenshots + journal **2026-08-27**. Size **low**.

**Operator request (verbatim, 2026-08-27):**
> Failed /api/auto-off-timer (500)
>
> Save failed (500)
>
> NameError: name 'is_hard_deny_entity_id' is not defined
>
> NameError: name 'read_auto_off_config' is not defined

### Shipped summary

Two accidental import deletions in `main.py`:

| Drop | Commit | Symptom |
|---|---|---|
| `is_hard_deny_entity_id` | phase D `b3da8e4` | `PUT /api/soft-hide` 500 |
| `read_auto_off_config` / `write_auto_off_config` | B23 `d617b33` | `GET/PUT /api/auto-off-timer` 500 |

Restored both imports. API contracts unchanged — [`docs/reference.md`](../reference.md) § soft-hide / auto-off-timer.

**Out of scope (unchanged):** **C13** merge; **C21** countdown ✅ (**2026-09-05**); **G6** scoped reload.

**C29 DoD:** ✅ **2026-08-27** — Pi smoke + Last DoD docs audit this close-out.

---

## ✅ C20 — Admin bell “Clear All” — **Done 2026-09-05**

**Shipped summary:** **Clear All** dismisses every visible bell row (same as each ✕): C8 log per row; criticals local-dismiss only; non-criticals also `ALERT_DISMISSED`. Button when `bellAlerts.length > 0`. Pi smoke ✅ **2026-09-05**.

**Product:** Admin SYSTEM NOTIFICATIONS — `frontend/wanos-shell.js` + `app.js` `clearNonCriticalAlerts` / `dismissBellAlert`.

**C20 DoD:**

- [x] Clear All empties bell list; badge 0
- [x] Pi smoke — **2026-09-05**
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-09-05**

---

## ✅ C21 — AUTO OFF countdown while device is OFF — **Done 2026-09-05**

**Shipped summary:** Explorer Control shows `auto_off_countdown` only when `isOn === true` (UI-only; B8 engine not reopened). Pi smoke ✅ **2026-09-05**.

**Product:** Explorer Control row badge — `frontend/app.js` device list countdown modeler.

**C21 DoD:**

- [x] OFF device has no AUTO OFF countdown
- [x] Pi smoke Explorer — **2026-09-05**
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-09-05**

---

## ✅ C27 — Sunrise/sunset chrome — **Done 2026-08-22**

**Origin:** operator inbox **2026-08-22**. Admin **General Diagnostics** + Explorer shell title. Size **low**. **Pi smoke:** ✅ **2026-08-22**. **Deploy:** same ship as **G15** (see [`phaseG-integrations.md`](phaseG-integrations.md) § G15 scope expansion).

### Locked (kickoff **2026-08-22**)

| Topic | Lock |
|---|---|
| **Format** | **Local HH:MM + relative** — e.g. `06:42 (2h ago)` / `21:30 (in 3h)` via `formatSunDiagnosticLine()` |
| **Admin** | **First row** in General Diagnostics — always visible (↑ sunrise / ↓ sunset) |
| **Explorer** | **ℹ** beside **Device Explorer** title only; **tap popover** (Alpine `@click.outside` wrapper; fixed panel on mobile); **History mode** excluded |
| **Data** | Live `state.sensors.sunrise_unix` / `sunset_unix` from `/api/state` — no new backend |

### Shipped (code)

| File | Change |
|---|---|
| `frontend/app.js` | `sunriseDisplayText` / `sunsetDisplayText`; `formatSunDiagnosticLine()`; `sunCyclePopoverOpen` |
| `frontend/admin.html` | Sun cycle first row in General Diagnostics |
| `frontend/wanos-shell.js` | Explorer ℹ popover (right-aligned; mobile `fixed` below header) |

### C27 DoD

- [x] Admin General Diagnostics shows sunrise + sunset as **first** item
- [x] Explorer Device Explorer title has **ℹ** → popover (tap; not History title)
- [x] Values track live state (1 s tick via existing relative refresh)
- [x] Pi smoke Admin + Explorer (phone tap on ℹ) — **2026-08-22**
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 📋 C27 — spec archive (kickoff **2026-08-22**)

**Operator request (verbatim):**
> triage: add sunrise & -set to both sysadmin page (show as 1st item in general diagnostics pane) and explorer page as tooltip on the title "device explorer" (how is this tooltip visible on smartphones)?

### Verified (code)

* **`state.sensors.sunrise_unix`** / **`sunset_unix`** — already in `/api/state` (updated on schedule events).
* **`app.js`** — `sunriseRelativeText` / `sunsetRelativeText` computed each tick via **`getRelativeTime`** → `(in HH:MM:SS)` / `(HH:MM:SS ago)`; **not displayed** on Admin or Explorer today.
* **Admin** — `frontend/admin.html` **General Diagnostics** first rows today: OS Uptime, Engine Uptime (`~355`).
* **Explorer title** — `frontend/wanos-shell.js` explorer branch: **`⚡ WanOS // Device Explorer`** span (`~155`); no sunrise/sunset yet.

### Locked triage intent

| Surface | Placement |
|---|---|
| **Admin (sysadmin)** | **First row** in **General Diagnostics** (above OS Uptime). Label + value consistent with existing mono/uppercase rows. |
| **Explorer** | On **Device Explorer** title chrome only (not History mode title). Show sunrise + sunset in the same relative format as Admin. |

**Mobile / tooltip (operator lock-in 2026-08-22):** Native HTML **`title`** tooltips **do not work reliably on touch** — there is no hover on phones; iOS may show `title` only after a **long-press** (inconsistent); many Android browsers never show it. **Do not ship Explorer as `title`-only.**

**Explorer — locked:** Small **ℹ** control beside **Device Explorer** title; **tap** opens popover (or modal) with sunrise + sunset (same relative format as Admin). Optional **`title`** on desktop for hover is fine as secondary hint only.

**Admin — locked:** Always-visible **first row** in General Diagnostics (no popover needed).

**Format (locked kickoff 2026-08-22):** **Local HH:MM + relative** — reuse `getRelativeTime()` parenthetical after `formatUnixTime()` HH:MM slice.

### Out of scope

* Blockly / automation editor.
* New OWM or schedule backend (unless kickoff finds missing `sunrise_unix` / `sunset_unix` on Pi — then bugfix elsewhere).
* History mode title chrome (unless operator expands scope at kickoff).

**C27 DoD:** *(see § C27 Done above.)*

---

## 📋 C22 — Host gauges tagged “(no history)” ✅ DONE

**Operator smoke / close:** ✅ **2026-08-16** — operator close-out after allowlist ship.

**Origin:** operator screenshot **2026-08-15** (Explorer Host metrics). **Not** C11 (Control vs History **list membership**), **not** C19 (blank chart). Size **low**.

**Operator request (verbatim from screenshot):**
> how come these 3 have no history?

### Shipped summary

Cause was a **hardcoded allowlist** (`HOST_HISTORY_IDXS` in `logic/history_ids.py` + `SENSOR_META` / `note_gauge`), not a special UI flag. Explorer `(no history)` = idx missing from `/api/history/sensors`.

| IDX | Gauge | Decision |
|-----|--------|----------|
| `22001` | Host CPU Temperature | **Record** — added to `HOST_HISTORY_IDXS` + `SENSOR_META` (`kind: host`, `unit: °C`) |
| `22007` | Host Load Average (5m) | **Live only** — stay off allowlist |
| `22008` | Host Load Average (15m) | **Live only** — stay off allowlist |

Ingest unchanged: `HUB_STATE_CHANGED` → `note_gauge` when `idx in HOST_HISTORY_IDXS`. Detail → [`docs/sensor_history.md`](../sensor_history.md) §17.

**Out of scope (unchanged):** **C11** membership model; **C19** auto-refresh wipe ✅; **C5** / **C10** chart styling.

**C22 DoD:** ✅ **2026-08-16** — locked decision shipped; Last DoD docs audit this close-out.

---

## 📋 C23 — SSE `SseClient` unhashable ✅ DONE

**Operator smoke:** ✅ live EventSource **with C18** Pi smoke **2026-08-16** (Explorer: pending `sse` row, `ping` + domain frames, no `SSE stream broke` loop). Closed **with C18** — not a separate all-pages SSE tour.

**Origin:** operator inbox **2026-08-16** (Pi journal + log2ram 100%). Size **low**. Sequence: **∥ cluster**. Product contract is the EventSource **pipe**, not C18 Q4/Q5 / `command_commit`.

**Operator request (verbatim):**
> put these 3 "What actually prevents a repeat" in triage

Item 1 (verbatim from that turn):
> **Stop the flood** — fix `SseClient` in a `set` (and keep SSE up). That is the real generator.

Placement (verbatim **2026-08-16**):
> C23 bugfix

**Fact (Pi 2026-08-16):** `GET /api/state/sse` 200 then ASGI exception: `TypeError: unhashable type: 'SseClient'` at `core/sse_hub.py` `self._clients.add(client)`. Browser: EventSource ~25 ms, `SSE stream broke. Re-linking context in 3s...` loop. That reconnect storm filled rsyslog (`syslog`/`daemon.log`) → log2ram ENOSPC. `/var/log/wanos` stayed ~39M.

### Kickoff Q&A (operator 2026-08-16) — **locked**

| # | Question | Answer |
|---|---|---|
| 1 | Fix shape | Keep `_clients` as a **`set`**; `@dataclass(eq=False)` (identity hash). Not a `list`. Companion pipe (already in `main.py`): immediate first `ping`, pure ASGI, no `Connection: keep-alive`. |
| 2 | Smoke pages | **Explorer** with **C18**. Other SSE pages share the hub; Z-Wave config not required. |
| 3 | C18 | Closed **together**. C23 is the live EventSource, not Control lag. |
| 4 | Journal traceback | **Not** a C23 DoD item. Live EventSource implies `subscribe()` is not throwing. Rsyslog cap → **Ops1** (✅); uvicorn JWT → **Ops1 later** Item 3. |

### Shipped (2026-08-16)

* `@dataclass(eq=False)` on `SseClient` — identity hash in the hub `set`.
* SSE generator yields an immediate `ping` (B10H could return 200 with no first byte behind nginx).
* RBAC + static no-cache are **pure ASGI** (not `BaseHTTPMiddleware` around `StreamingResponse`).
* Do **not** send `Connection: keep-alive` (HTTP/2 protocol error on nginx `listen http2`).

Rsyslog cap **Ops1 ✅ Done 2026-08-16** (pipeline Done + Inbox detail): `daemon.log` off; rsyslog truncates `syslog` at 20 MiB; no `syslog` archives. **Ops1 later:** Item 3 (uvicorn access/JWT), ForwardToSyslog, log2ram SIZE, auth/kern no-archive.

**Out of scope (unchanged):** **C18** sibling RAM timing / `command_commit` (shipped separately, closed same day); **Ops1 later**; **B10H** reconnect overlay policy.

**C23 DoD:** ✅ **2026-08-16** — `subscribe()` does not raise; Explorer pending EventSource; EventStream `ping` then domain lines; no repeating `SSE stream broke`. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-08-16** (closed **with C18**).

---

## 📋 C16 — Day chart sliding 24 h window ✅ DONE

**Origin:** operator inbox **2026-08-12**. Explorer History day panels. Size **mid**. **Combined ship with C24**.

**Operator request (verbatim):**
> - can we change the rolling hi-res window to 1 week? what would that mean for code, for DB size?
> - on the daily chart: I want a windows of 24hrs (can be shortened to see more detail but not made bigger) - but I Want to slide this window up to the available hi-res data, so 1 week ago

**Shipped summary:** Day `range=day` returns **`hires_days`** buffer; FE default **24 h** viewport (zoom-out to full retention, zoom-in ~1 h); pan; soft-refresh pan/live pin; from/to subtitle when not live; water day = hourly bars over `hires_days` + same pan UX.

**Product reference:** [`docs/sensor_history.md`](../sensor_history.md) §§ day charts / retention / gap-break.

**Out of scope:** windowed API per pan; changing retention; month/year; `sensorhistory.html`; overlay extras → **C24**.

**C16 DoD:** ✅ **2026-08-23** — code + docs + **Pi smoke** (operator). Closed with **C24**. **Last DoD docs audit** this close-out.

---

## 📋 C24 — Temp/hum day fullscreen + extra climate lines ✅ DONE

**Origin:** operator inbox **2026-08-16**. Explorer History temp/hum. Size **mid**. **Combined ship with C16**. Kickoff locks **2026-08-16** / CI formula **2026-08-17**; residual locks **2026-08-23**.

**Operator reconfirm (verbatim, 2026-08-23):**
> keep the day graph as-is today, so with hum - clicking on a button opens the fullscreen with more graphs (potentially, via checkboxes)
> fullscreen = 24hr hi-res only (7-day sliding), no month/year
> other open Qs/items? no assumptions

**Shipped summary:** Button **Open detail in full screen** → tab overlay (not F11); AH + **Feels-like humidity**; 5 checkboxes; 3rd y-axis g/m³; CSV full `hires_days`; inherit inline pan; overlay frost; mobile chrome.

**Product reference (formulas + axes):** [`docs/sensor_history.md`](../sensor_history.md) § Day overlay (C24).

**Out of scope:** inline extras; month/year overlay; F11; xlsx; dew likelihood / compare → **C25**.

**C24 DoD:** ✅ **2026-08-23** — code + docs + **Pi smoke** (operator). Closed with **C16**. **Last DoD docs audit** this close-out.

---

## 📋 C25 — Overlay dew likelihood % + compare ✅ DONE

**Origin:** operator inbox **2026-08-16** (+ compare **2026-08-23**, Admin weather **2026-08-27**). Size **mid**. Sequence: **after C24**. Kickoff **2026-08-23**; implement + Admin panel locks **2026-08-27**. **Shipped 2026-08-27**; **Pi smoke 2026-09-01**.

**Operator requests (verbatim):**
> triage as new item: additional graph in the fullscreen day view -- get additional info from that 2.5 json (clouds/wind) and with your list (which i accept): plot another line "dew likelihood %"

> add to C25 pipeline: compare 1 temp/hum graph with another one (also only temp sensors are permitted for this)

> add current 'weather' (what is polled from OWM and needed for these calculations) to admin panel in "System Administration": new panel "weather" - move sun sycle also to that panel

**Shipped summary:** OWM every climate poll → `dew%` samples + RAM snapshot; day API `series.dew_likelihood`; overlay 6th checkbox **Dew likelihood %** + **Compare with** peer climate + CSV; Admin **Outside weather** panel (sun moved from General Diagnostics).

**Product reference:**
* Formula + rain/night rules: [`env-schedule-and-system-events.md`](../env-schedule-and-system-events.md) §9
* Charts + compare UX: [`sensor_history.md`](../sensor_history.md) § Day overlay extras (C25)
* OWM loop: [`reference.md`](../reference.md) (`open_weather.py`)

**C25 DoD:** ✅ **2026-09-01** — overlay dew%; compare; Admin Outside weather; `/api/state` last-poll snapshot; **Pi smoke** (operator). **Last DoD docs audit** this close-out.

---

## 📋 C13 — Merge Hidden devices into Timers & types 🔜 TODO (assess)

**Origin:** operator inbox **2026-08-11**. Admin system pages — **not** Blocky, **not** reopening **B7**/**B8**/**D** product model. Size **mid**. Sequence: **after C15** (or with C15 admin churn).

### Locked triage intent

* Keep **Timers & types** as the **single** Admin page for soft-hide + auto-off + product type.
* Add soft-hide as an **extra column** (Hidden) on that device list.
* **Retire** separate **Explorer hidden devices** page (`hiddendevices.html` + Admin nav entry). Soft-hide SoT stays **`deviceexplorer_hide`** (B7).
* **Page rename** required (Admin label / title; HTML filename may follow **C4** or C13 — **name TBD at assess/impl**, not this triage). Track as open todo under this phase.
* **Save model** (one Save vs two APIs under one UI) — **leave for assess**.

### Assess at kickoff

* Column UX (checkbox vs toggle; which rows editable; interaction with existing All/Hidden/Non-hidden filters).
* Dirty / leave-guard once hide + timers/types share a page.
* Whether rename lands in C13 or rides **C4** HTML rename wave.
* Docs consumers of “Explorer hidden devices” / `hiddendevices` links.

### Out of scope

* Changing soft-hide or auto-off YAML keys / engine semantics — auto-off SoT unification → **B28** ([`phaseB-blocky.md`](phaseB-blocky.md) § B28), not C13.
* Reopening **D1** product-type rules (still edited on Timers & types).
* Explorer Control **Hidden devices** toggle (C1/C7) — separate surface.

**C13 DoD:** Assess decision recorded; if impl: one Admin page with Hidden column; `hiddendevices` retired; page renamed (name chosen); save/dirty model as decided; Pi smoke hide + timers/types; **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## 🚦 Decisions locked (summary)

* **C1:** Hidden + Favorites stay in presets pane (one line each on landscape/desktop); Edit/Done favorites; idle = no indicators; filter iff favorites exist. **Portrait favorites layout → C7.**
* **C2:** Timeline name+type, strip “will”; dual banner/bell dismiss; service reboot via sudoers `NOPASSWD: systemctl restart wanos.service` + UI error on fail; gear-only on hide / auto-off / zwave; leave-guard on those three (Blocky-style). Types = today’s metadata until **D**.
* **C5:** Explorer History (not `sensorhistory`); compact filters only when chart open; dew via **Sonntag Magnus** (1 decimal) when temp+hum; Y from dataZoom; snaps per table (power **10 W**); climate day/month/year lines **`smooth: true`** (no `step`).
* **C6–C9 ship:** one code run / one deploy; combined Pi smoke ✅ **2026-08-10**; one Last Docs audit ✅.
* **C6:** Soft refresh — merge `setOption` (no notMerge wipe), no soft animation, ≤1 resize, water/actuator period via soft helper; hard path unchanged. Bar: in-place series update; axes/zoom/selection kept. **C19** ✅: `replaceMerge` also `dataZoom`; rebind stale ECharts nodes.
* **C19:** ✅ **Done 2026-08-16** — Explorer History 60s auto-refresh keeps series + window (stale instance rebind + soft `replaceMerge` series/dataZoom). Did not reopen **C6**.
* **C7:** All four: smartphone-portrait two-row presets only (chips+pencil / Show Favorites+Edit+Hidden devices, compact text, no wrap; PC/landscape single row); SSE filter restore (shared Control+History bindings, all four + blue); landscape phone filters **not sticky** + chart-open hide Control/History + hint; legend dots removed.
* **C8:** Log-only dismiss lines — `Alert dismissed (banner|bell): level=<ui-severity> "…text…"`; no alert id; no `ALERT_DISMISSED` state removal; UX unchanged.
* **C9:** All device-ref lines in `wanos.log`, every integration → `entity_id (name, idx N)` (automation-log parity / `format_device_ref`).
* **C10:** Plural Nodes; Planned past/done **removed** from list (not relabeled); Hue COLOR OUTPUT text-only remove; climate legend/line parity; binary ON/OFF vs non-binary set vs motion hits (day Y + month/year counts); History omit **all** `type === "scene"`; filter+blinds drag stable. ✅ **Done 2026-08-11**.
* **C11:** Assess/decide Control vs History list membership (queued; after C4 default).
* **C12:** ✅ **Pi smoke 2026-08-23** — Hue bri int; binary/Hue/audio month/year duration ON (+ Y snap); alert `produced_at` log stamp; Z-Wave `-term`; scene favorites UUID; blinds proportional ui-lock; day frost + dew off month/year; Hidden preset admin-only; motion 75xxx docs.
* **C17:** banner dismiss vs reload — **assess at kickoff** (not locked).
* **C20:** ✅ **Done 2026-09-05** — Clear All dismisses every visible bell row.
* **C21:** ✅ **Done 2026-09-05** — UI-only hide AUTO OFF countdown when OFF.
* **C27:** ✅ **Done 2026-08-22** — Admin General Diagnostics **first** row; Explorer **ℹ tap → popover** on Device Explorer title; format **HH:MM + relative**; History title out of scope; Pi smoke with **G15** deploy.
* **C22:** ✅ **Done 2026-08-16** — Host CPU temp (`22001`) on `HOST_HISTORY_IDXS`; load 5m/15m (`22007`/`22008`) live-only; not C11.
* **C16:** ✅ **Pi smoke 2026-08-23** — sliding 24 h over `hires_days`; water hourly×retention + pan; subtitle; combined with **C24**. Product: [`sensor_history.md`](../sensor_history.md).
* **C24:** ✅ **Pi smoke 2026-08-23** — tab overlay; AH / Feels-like; CSV; inherit pan; frost. Product: [`sensor_history.md`](../sensor_history.md) § Day overlay.
* **C25:** ✅ **Pi smoke 2026-09-01** — dew% storage; overlay compare + Admin **Outside weather**. Product: [`sensor_history.md`](../sensor_history.md) § Day overlay extras; [`env-schedule-and-system-events.md`](../env-schedule-and-system-events.md) §9.
* **C15:** lab switch in Debug Commands; entire lab pane hidden when OFF.
* **C13:** Merge hide into Timers & types …
* **C4:** **`blocky`→`blockly`** — **`blockly.html` / `blockly.js`**; shell label **Blockly**; **not** `automations.*`.
* **C30:** WISC douche live + last summary — triage **2026-08-27**; kickoff before code.
* **C31 + C32:** ✅ **Done 2026-08-30** — combined ship; see § C31 + C32 archive.
* **C39:** ✅ **Done 2026-09-08** — Admin Sauna/IR unified pane; R_th `0.000 °C/W` + tooltip; WISC water one-line; Admin live MOD + runtime/remaining (partial pull from **C33**).

## 📋 C30 — WISC douche session (live + last summary) 🔜 TODO

**Letter:** **C30**. **Sequence #22**. **Affinity:** Operator shell (WISC). Size **mid**.

**Operator request (verbatim, 2026-08-27):**

> douche
> - when does a douche start/end?
> 	check old code (hot water)
> - in WISC, display
> 	when douche running
> 		how long the douche is running already
> 		used liters of hot & cold water + total
> 		used gas for heating the water (how do we check this - check old code)
> 		total cost
> 	when douche NOT running
> 		summary of previous douche
> 		date (vandaag / gisteren / eergisteren / \<datum>
> 		time HH:MM
> 		used liters of hot & cold water + total
> 		used gas for heating the water (how do we check this - check old code)
> 		total cost
> old code in docs\_oldwisccode

**Follow-up (verbatim, 2026-08-27):**

> triage
> used gas: don't count, just minutes like wisc

### Placement notes (not full kickoff)

* **Old SoT:** `docs/_oldwisccode/wisc-kivy/wisckivymodules.py` (`Badkamer`) + `formatpastdatetime` in `wisclib.py`.
* **Start/end (old):** hot-water pulses only; end after **45 s** no hot flow; session recorded only if **> 5 L hot** and **> 60 s**; cold liters counted in totals but do not start/extend.
* **Gas (locked triage):** **no P1 m³** — same as old WISC: **€/min × duration** time proxy (+ water €/L) for total cost. Display “used gas” as **minutes** (or the €/min contribution), not meter gas.
* **Display:** WISC page — live while running; last-session summary when idle (`vandaag` / `gisteren` / `eergisteren` / date + `HH:MM`).
* **Current stubs:** `metrics.douche_*` in FE/commander exist but session start/end + hot/cold split + cost are incomplete.

**Out of scope (this triage):** shower vent watchdog (**B** / existing automation); real gas metering (**G10** P1); LCD line text (**L**).

**Open until kickoff:** exact WISC UI chrome; config keys for €/min gas + €/L water (site costs in config, not code literals); persist last session across restart (old: `wiscactionsactions.log` — WanOS home TBD).

**C30 DoD (stub):** Live + last douche on WISC with duration, hot/cold/total L, gas-as-minutes proxy, total cost; session gates match old WISC intent (lock numbers at kickoff); Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

## ✅ C35 — WISC/Admin live IR UX + learn refresh — **Done 2026-09-03**

**Letter:** **C35**. **Pi smoke ✅ 2026-09-03.**

**Product reference (canonical):** [`sauna-ir.md`](../sauna-ir.md) §4 (Admin live titles; WISC Real W/Energy under controls; `IR_ON` default mod; learn-count SSE refresh).

**Shipped (summary):**

| Area | Outcome |
|------|---------|
| **Admin** | Live panel title `Live IR session` / `Live Sauna session`; learn counts refresh when last session updates (no full reload) |
| **WISC** | No “Live session” heading; Real W + Energy under MOD (IR) / setpoint (sauna); full-width when only one active |
| **IR_ON** | Resets mod + freq to `config.ir.default_ir_modulation` (site 75%) |

**Out of scope (unchanged):** Real W ~5862 spike; **C33** History.

**C35 DoD:** [x] Locks shipped · [x] Pi smoke **2026-09-03** · [x] Last DoD docs audit (`sauna-ir.md` §4).

---

## ✅ C38 + L4 — Session telemetry + LCD WISC + Real W gate + Admin polish — **Done 2026-09-08**

**Letter:** **C38** (shipped with **L4**). **Combined ship** with [`phaseL-lcd.md`](phaseL-lcd.md) § L4. **Close-out 2026-09-08** (Pi smoke: session CSV + Admin/LCD checks same week).

**Product reference (canonical):**

| Topic | Doc |
|-------|-----|
| Session samples + CSV | [`sauna-ir.md`](../sauna-ir.md) §5.1a |
| MOD=0 Real W gate | [`sauna-ir.md`](../sauna-ir.md) §4.1 |
| LCD timer + door-closed | [`sauna-ir.md`](../sauna-ir.md) §3.7 · **L4** |
| SSE seed + Admin ticker | [`reference.md`](../reference.md) · [`architecture.md`](../architecture.md) |

**Shipped (summary):**

| Area | Outcome |
|------|---------|
| **Session telemetry** | RAM buffer → `sauna_session_samples` + `sessionlog/*.csv` on terminate; 5 s heartbeat; PID terms + integral reset |
| **Real W** | MOD=0 display gate; warn if meter &gt;500 W while commanded off (no auto cutoff) |
| **LCD (L4)** | WISC remaining (duration pre-arm); mm:ss only &lt;15 min; door-closed duration on line2 |
| **Admin** | Last poll + GPIO arm status on 1 Hz ticker; SSE subscribe seeds domains; ARM OUTPUTS modal middle + z-index |

**Out of scope (unchanged):** **C33** History charts; **L2** LCD on WanOS Pi; auto SSR cutoff on unexpected MOD=0 load. Sample-table rewrite drop / PID hold → not queued (**C40** cancelled).

**C38 DoD:** [x] Telemetry + Real W gate + Admin polish shipped · [x] Combined with **L4** · [x] Last DoD docs audit **2026-09-08**.

---

## ✅ C39 — Admin Sauna/IR unified pane + R_th + WISC water — **Done 2026-09-08**

**Letter:** **C39**. **Affinity:** Operator shell (Admin + WISC). Size **mid**. **Close-out 2026-09-08**.

**Operator request (verbatim, 2026-09-08):**

> when the sauna session is running
> also show on the admin page in "live session"
> the MOD% per heater element, next to the total MOD
> show both the sauna runtime and the time remaining (which starts only when the setpoint is reached? confirm this)
> on smartphone: in the wisc page: the water is not on 1 line: correct that
> how is R_Th calculated and what can I do with it?

> in the admin page: add units to this (°C/W) and give a 1-liner tooltip with info - during the previous session it was 2e-3: don't use scientific notation but 0.000 (3 digits)
>
> in the admin page: group all sauna & IR related info in 1 pane
> this pane gets more info when a session is running, that way, the MOD% per element is not in another pane as it is now

> Site health, LCD mirror, element@100%, Sauna Probes & Heater Relays, safety SSR relay
> all these are sauna/IR related: put in 1 pane - make sure the layout is effective but clear on both PC and smartphone

### Shipped summary

* **Admin:** one **Sauna / IR** card — Site info (formerly Site health), LCD mirror, Element @100%, Probes & SSR (moved out of General Diagnostics), live sub-panel expands when session runs (MOD total + U/V/W or IR MOD, runtime + remaining, Real/Calc W, energy).
* **R_th:** `0.000 °C/W` (3 decimals, not scientific) + tooltip on label.
* **WISC:** Cold/Hot water value + `L` stay on one line on phone.
* **Confirmed (product):** sauna remaining arms at `target − timer_offset_temp`, not exact setpoint.

**Product SoT:** [`sauna-ir.md`](../sauna-ir.md) §4 / §4.3; [`reference.md`](../reference.md) (`formatRthInsulation`).

**Pulled from C33 (partial):** Admin live remaining + runtime (C33 still owns History charts, nameplates ingest, WISC rad = runtime-only).

**Out of scope:** **C33** History; **C37** ✅ (PWA resume closed **2026-09-09**).

**C39 DoD:** [x] Unified Admin pane + live MOD/timers + R_th format + WISC water · [x] Last DoD docs audit **2026-09-08**.

---

## ✅ C34 + L3 — Sauna/IR analytics polish + LCD logging — **Done 2026-09-02**

**Letter:** **C34** (shipped with **L3**). **Combined ship** with [`phaseL-lcd.md`](phaseL-lcd.md) § L3.

**Product reference (canonical):** [`sauna-ir.md`](../sauna-ir.md) §3.7 (LCD log + compose), §4 (analytics, Admin/WISC session UX, GPIO arm gate).

**Shipped (summary):**

| Area | Outcome |
|------|---------|
| **Analytics** | Time-weighted segmented IR learn (mod plateaus); calc Wh gap fix (`_last_pulse_ts` reset + calc `delta_t` cap); `learn_count_*` from session audit rows |
| **Logging** | `KWH_PULSE` silent in `wanos.log`; LCD agent semantic dedupe (no countdown-only DEBUG); L3 log `§1` → `°C` |
| **LCD compose** | IR line1 @ 100% uses `right_align_timer` |
| **Admin** | VT323 LCD mirror; Calc W (V-adj) label; IR-only live energy Wh; GPIO arm status (`OFFLINE` … `READY` → `ARMED`); last session detail line; dropped `updated:` row |
| **WISC** | Hide setpoint/IR mod sliders when idle; last session = smart when only |
| **Sensors** | Wake poll + 2 s fast cadence until `sauna_calc_temp` after SHT11 arm |
| **Session when** | Dutch: `vandaag`/`gisteren`/`eergisteren` + `ochtend`/`middag`/`namiddag`/`avond`; older dates `nl-BE` month abbrev + `HH:MM` |

**Out of scope (unchanged):** **C33** History charts; **L2** LCD on WanOS Pi.

**C34 DoD:** [x] Shipped per locks · [x] Product docs updated (`sauna-ir.md`, `reference.md`) · [x] Last DoD docs audit **2026-09-02**.

---

## 📋 C33 — Sauna/IR History charts + runtime + nameplates + kWh ranges 🔜 TODO

**Letter:** **C33**. **Sequence** (see [`pipeline.md`](pipeline.md)). **Affinity:** Operator shell (Explorer History + WISC). Size **mid**. **Follow-up to C31+C32** (combined triage **2026-09-01**; expanded **2026-09-03**). **Admin dual timer + live MOD pane → shipped in C39** ✅.

**Operator request (verbatim, 2026-09-01):**

> add IR & Sauna to history: detail with % MOD, month & year with #hrs and #days, same as eg Sonos
>
> add runtime IR (& sauna) as well, not just time remaining - show only time on in rad button in wisc
> in admin panel: show both remaining time and runtime

**Operator request (verbatim, 2026-09-03) — triage into C33:**

> A/ Kwh: visible in history, but it seems only 24hrs, correct? why not 7 days + month/year?
> B/ 4 real W: I meant "learned nameplates @ 100% MOD" - this is what is visible in admin right bottom corner
> ingest: write every 10 minutes (same as temp/hum sensors) - not every Wh pulse
> there is already a pipeline to put IR & SAUNA in history - triage into that one

### Placement notes (not full kickoff)

* **History UX (sauna/IR actuators):** Explorer → History for sauna + IR — **same families as Sonos/Onkyo** ([`sensor_history.md`](../sensor_history.md) §14): day detail with **% MOD** level; month/year **duration ON** (#hrs / #days), not session-table-only view on `sensorhistory.html`.
* **WISC:** while sauna/IR active, round **rad** button shows **elapsed runtime** (time on) only — not countdown.
* **Admin:** ~~sauna/IR panels show both remaining time and elapsed runtime~~ → **C39** ✅ (unified Sauna/IR live pane).
* **Learned nameplates @ 100% (U/V/W/IR):** four History series from Admin element W panel (`element_power_w`); ingest **every 10 minutes** (climate/SHT cadence family — **not** per kWh pulse). Virtual IDXs + `SENSOR_META` + `note_gauge` (or equivalent) locked at kickoff.
* **Sauna kWh (`11001`):** already tracked in `sensor_history` (sauna-circuit pulse meter — **not** whole-house; whole-house → **G10**). Day UI uses **C16** default **24 h viewport** over **`hires_days`** (default 7) buffer — pan/zoom-out should expose the week. Month/year ranges should already exist for energy kind; **C33** assesses + fixes if Explorer only exposes day or month/year is empty/broken for sauna energy. Product intent: operator can see **7-day day buffer + month + year** (not day-only forever).
* **Depends on:** **C31+C32** ✅. Distinct from **C30** (douche); distinct from **C35** / **C39** (live WISC/Admin polish).
* **Out of scope:** session row schema changes; **B17** / **B18**; per-pulse element W ingest; Real W ~5862 spike (deferred).

### Assess notes (2026-09-03) — Sauna energy “only 24 h”

* **By design (C16):** day charts default to last **24 h**; API returns up to **`hires_days`** hi-res so the user can **zoom out / pan** across ~7 days.
* **Month / year:** backend summary already returns today/month/year kWh for `kind=energy`; if UI feels day-only, likely FE range picker / empty rollup / operator never switched range — verify at kickoff.
* **Not** the same as Admin Total kWh display offset (baseline); series SoT remains pulse IDX `11001` (sauna circuit).
* Whole-house energy is **out of C33** — **G10** HomeWizard P1 ingest; HomeWizard-style **power graphs** → **C42** (∥ this ship).

**Open until kickoff:** which IDX/entity_ids for sauna/IR actuator rows; MOD day source; one vs two History rows for sauna vs IR; virtual IDX map for U/V/W/IR nameplates; confirm sauna energy month/year UX gap vs education of C16 pan.

**C33 DoD (stub):** Explorer History day/month/year for sauna + IR per Sonos pattern; four learned-nameplate W@100% series @ 10 min; sauna energy (`11001`) usable across 7d day buffer + month + year; WISC rad = runtime-only when on; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

## 📋 C36 — Device event history modal (right-click) 🔜 TODO

**Letter:** **C36**. **Sequence #45**. **Affinity:** Operator shell (Explorer Control). Size **mid**.

**Operator request (verbatim, 2026-09-04):**

> add to history: button (right-click on device) which opens modal to show, in table format, when the switch is turned on, off, set to %, etc

**Placement intent (not locked):**

* Explorer **Control** device row: **right-click** → **History** (or equivalent) → **modal** with a **table** of state-change events (ON / OFF / set to % / similar).
* Distinct from Explorer **History** charts (**C5** family) and from **C33** (sauna/IR chart families + nameplates + kWh ranges).
* Device type scope, columns, retention/source API, and which surfaces (Explorer only vs WISC) → **kickoff**.

**Out of scope (this triage):** chart polish; sauna/IR History (**C33**); Blocky.

**C36 DoD (stub):** Right-click → History opens modal table of device state changes; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

## 📋 C42 — HomeWizard-style power graphs 🔜 TODO

**Letter:** **C42**. **Sequence** (see [`pipeline.md`](pipeline.md)). **Affinity:** Operator shell (Explorer History). Size **mid**. **Parallel:** may ship ∥ **C33** / **G17** / **P1** (operator **2026-09-11**).

**Operator request (verbatim, 2026-09-11):**

> triage: create power graphs "homewizard-style"

**Placement (verbatim, 2026-09-11):**

> letter C
> ship in parallel with C33, G17 AND P1

**Meaning of “HomeWizard-style” (verbatim, 2026-09-11):**

> meaning of "HomeWizard-style": graphs look the same as homewizard - i'll upload screenshots when we kickoff this

### Placement notes (not full kickoff)

* **Visual SoT:** Match HomeWizard Energy **look** (same as their graphs). Operator will **upload screenshots at kickoff** — those images lock layout / series / stacking / chrome; do not invent a WanOS reinterpretation before that.
* **Surface:** Explorer → History **power** charts (confirm entry / page at kickoff if screenshots imply otherwise).
* **Data:** HomeWizard P1/PV (`810xx`) already ingested by **G10** ✅ — this ship is **chart UX**, not a new bridge.
* **Distinct from:** **G17** (map UI / add devices); **P1** (configurable history series meta / `SENSOR_META`); **C33** (sauna/IR History + `11001`); **C5** family (generic History polish already Done).
* **Related product docs (pointers only until ship):** [`integration_homewizard.md`](../integration_homewizard.md); [`sensor_history.md`](../sensor_history.md).

**Out of scope (this triage):** G10 re-implement; Energy Socket switching; map UI (**G17**); series-config redesign (**P1**); sauna/IR History (**C33**).

**Open until kickoff:** screenshots + which WanOS surfaces/series map to each HW graph; any API gaps beyond existing history endpoints.

**C42 DoD (stub):** HomeWizard-style power graphs live in Explorer History; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

## 📋 C43 — Explorer view presets: Control/History + clear on filter drift 🔜 TODO

**Letter:** **C43**. **Sequence** (see [`pipeline.md`](pipeline.md)). **Affinity:** Operator shell (Explorer view presets). Size **low**. **Parallel:** may ship ∥ **C33** / **C36** / **C42**.

**Operator request (verbatim, 2026-09-14):**

> triage: presets in explorer:
> - should include control or history selection
> - when a preset is selected (a summary of the filter is displayed beneath the favorite) and I change the selection/filter the selected preset, it should be un-selected

### Placement notes (not full kickoff)

* **Surface:** Device Explorer **view presets** (numbered chips / save-apply) — not Hue color presets, not Manage Presets Hidden row.
* **Item 1:** Persist **Control vs History** mode in the preset payload; applying a preset restores that mode; filter summary under the active favorite/chip includes Control or History.
* **Item 2:** While a preset is **selected** (`appliedPresetIndex` / chip active + summary under it), any change to filters **or** Control/History that no longer matches the stored preset → **clear** the selected preset (chip unselected; summary gone). Saving still writes the current snapshot.
* **Builds on:** **C1** / **C7** / **C12** shipped preset + favorites chrome — this is incremental polish, not a reopen of those Done DoDs.
* **Distinct from:** **C11** (Control vs History *list membership* assess) — different problem.

**Out of scope (this triage):** Redesign of preset UI chrome; Hue presets; Hidden/Favorites filter semantics beyond drift clear.

**Open until kickoff:** Exact summary label wording; whether search text / sort / other chrome bits count as “filter” for deselect (operator to confirm if ambiguous).

**C43 DoD (stub):** View presets include Control/History; selected preset clears when live filters/mode diverge; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

## ✅ C37 — bugfix: Android PWA resume → black screen — **Done 2026-09-09**

**Letter:** **C37**. Affinity: Operator shell (installed PWA / SSE pages). Size **mid**. **bugfix**.

**Operator request (verbatim, 2026-09-04):**

> also add to triage: when I re-open the (installed) app on android, it shows , for a moment, an old status - then the screen goes either black and nothing happens or the re-connection screen appears - re-connect is ok of course: the black screen is not: check root cause and fix: kickoff now

**Product reference:** [`reference.md`](../reference.md) (`app.js` / SSE); [`architecture.md`](../architecture.md) § Sliding WATCHDOG / C37 resume.

**Shipped summary:** Warm resume left zombie EventSource + frozen timers; blank came from `x-cloak` on offline overlay when Alpine not bound. Fix: force SSE reconnect on `visibilitychange` / Page Lifecycle `resume` / bfcache `pageshow`; snapshot fetch AbortController + 20 s timeout; offline overlay **no** `x-cloak`; Z-Wave / Automations resume siblings. Distinct from **B10L** (copy/milestones).

**DoD:**

- [x] Root cause recorded (zombie SSE + `x-cloak` blank)
- [x] Blank hang fixed (live UI or NOT CONNECTED → recover)
- [x] OnePlus 12 smoke — all pages used; warm resume + cold start OK — **operator 2026-09-09**
- [x] **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.** — ✅ **2026-09-09**

**Out of scope (unchanged):** intentional reconnect polish beyond blank/stuck; iOS unless reported.

## ✅ C41 — Sauna analytics + Admin/WISC polish — **Done 2026-09-09**

**Letter:** **C41**. Affinity: Operator shell (sauna analytics + Admin/WISC). Size **mid**. Close-out covers **2026-09-08–09** ship after **C38** / **C39** (first-boot DB order, learn gate, UI polish, absolute sauna Wh on `11001`).

**Operator request (verbatim, close-out 2026-09-09):**

> remove helpers/reseed_house_kwh_nvram.py
> close this phase, the first-boot DB bug, PID analysis v1, UI changes - all what we did yesterday & today

**Product reference (canonical):** [`sauna-ir.md`](../sauna-ir.md) §3.7 (PWM), §4–5 (learn window, Admin/WISC, Rth, leak); [`sensor_history.md`](../sensor_history.md) §3 (absolute sauna Wh on `11001`); [`reference.md`](../reference.md) (`power_analytics`, sensor history).

**Shipped (summary):**

| Area | Outcome |
|------|---------|
| First-boot DB | `_init_sqlite()` before `load_row()` so first boot does not fail on missing tables |
| Sauna PWM | `pwm_freq` **0.5 Hz** (plant); IR ZC comments clarified |
| Learn gate | Contiguous U/V/W ≥95% window ≥30s (not session-wide phase mins); EMA from Wh in that window |
| LCD door | `plz close sdoor` only — no open duration |
| Water | WISC **today** cold/hot separate; Admin keeps lifetime totals |
| WISC Energy | real/calc on one line |
| Rth | Label `Rth`, display `°C/kW` 2 dp (stored °C/W ×1000) |
| MOD=0 warn | Threshold = leak-subtracted **> 1 W** (was 500 W) |
| Leak + vent | Freeze leak updates while `zwave.vent.sauna` ON |
| Element UI | Vertical @100% stack; last session runtime **HH:MM:SS** |
| WISC bathroom Main Light | Physical `71007` → Hue **`51001`** |
| Sauna kWh | Single absolute NVRAM **`11001`** Wh (sauna circuit — **not** whole-house); Admin **Total kWh** = `11001/1000`; dropped `energy:` dual-baseline config + Meter Wh row |
| Ops | Manual element EMA UPDATE from session CSVs (evening U/V/W); IR left as-is |
| Helper | `helpers/reseed_house_kwh_nvram.py` removed (operator reseeds Pi NVRAM offline) |

**Out of scope / still open:** **C33** History + nameplates + sauna kWh ranges; Pi NVRAM reseed to face reading (**1715500** Wh) after deploy. (**C40** PID v2 cancelled — not open.) Whole-house energy → **G10**.

**Last DoD:** Product docs audited for learn window, absolute Wh, Admin/WISC polish (2026-09-09).

## ❌ C40 — Sauna PID v2 — **Cancelled 2026-09-09**

**Letter:** **C40**. Affinity: Operator shell (sauna PID). **Not open** — cancelled on operator correction **2026-09-09** (PID v2 is not queued).

**Operator request (verbatim, triage 2026-09-09):**

> "Past data: on boot, the first usable sample values (skipping -- fireorder) are copied onto the parent session, then those columns are dropped from sauna_session_samples" -- make a note into pipeline for v2 to drop that temporary re-write code

**Operator correction (verbatim, 2026-09-09):**

> C40 is PID v2, that is not open
> C38, C41 can be closed

**Parked intent (re-triage when wanted):** drop one-shot sample-schema rewrite in `logic/sauna_session_telemetry.py` after Pi migration soak; later hold-at-setpoint PID product (I/D / bias). Product note today: [`sauna-ir.md`](../sauna-ir.md) §5.1a. Do **not** kickoff or implement until a new triage places work.

## ✅ C31 + C32 — Sauna/IR analytics & power model — **Done 2026-08-30**

**Combined ship** (kickoff **C31** 2026-08-29, **C32** 2026-08-30). **Pi smoke ✅ 2026-08-30.**

**Product reference (canonical):** [`sauna-ir.md`](../sauna-ir.md) §4–5 (Real vs Calc, element DB, Admin/WISC/History UX); [`sensor_history.md`](../sensor_history.md) (meter Wh baseline, leak NVRAM); [`reference.md`](../reference.md) (`element_power_store.py`, `power_analytics.py`).

**Shipped (summary):**

| Area | Outcome |
|------|---------|
| **C31** | IR calc energy; backend sauna/IR mutual exclusion; IR mod history fix; R_th N/A + retain; session history IR columns + avg W; admin session delete; WISC/kiosk banner cleanup (later refined in C32) |
| **C32** | IR hardware PWM (`lgpio.tx_pwm`); `element_power_w` DB + EMA learning + session audit; removed `effective_watts_*` config + Admin edit API; Admin Power & Thermal redesign; LCD line1 C32 format; IR default 7 min + `IR_TIMER_ADJUSTED`; Session History Wh/kWh + fixed ℹ popover; cumulative Total kWh (NVRAM 11001 + baseline); leak W NVRAM persist; sauna/IR learn counts + last-learn Admin; WISC live session + last-session one-liners |

**Out of scope (unchanged):** richer sauna session table columns; historical session row repair; B17/B18.

**Verbatim / kickoff detail:** archived in git history for this file pre-**2026-08-30** close-out.

## ❓ Residual Open Qs

* *(none for **C1 / C2 / C5 / C6 / C7 / C8 / C9 / C10 / C18 / C19 / C22 / C23** — **C18**/**C23**/**C19** Pi smoke **2026-08-16**; **C22** closed **2026-08-16**.)*
* **C11** assess open until kickoff (queued).
* **C12:** ✅ **Pi smoke 2026-08-23** — full items 1–9 + follow-ups (Hue/audio duration ON; Y-axis ticks). Extra climate lines / fullscreen / CSV → **C24**.
* **C17:** **assess at kickoff** — persist while fault still true vs new occurrence; bell vs banner; store.
* **C29:** ✅ **Done 2026-08-27** — Pi smoke; no open Qs.
* **C20:** ✅ **Done 2026-09-05** — Clear All = dismiss every visible bell row.
* **C21:** ✅ **Done 2026-09-05** — UI-only hide AUTO OFF countdown when OFF.
* **C27:** ✅ **Done 2026-08-22** — format **HH:MM + relative** locked; Explorer ℹ popover; History title out of scope; closed with **G15** Pi smoke.
* **C16 / C24:** ✅ **Pi smoke 2026-08-23** — closed. Sections archived in this file (pointers to product docs).
* **C25:** ✅ **Pi smoke 2026-09-01** — closed. Product pointers in § C25 archive.

### C16+C24 residual open Qs

*(none — closed **2026-08-23** incl. Pi smoke.)*
* **C15:** locked — switch in Debug Commands; **entire lab pane hidden when OFF**.
* **C26:** kickoff **locked 2026-08-22** — after **C4**; classic scripts; `blockly-*` siblings; page-script dedupe; **`reference.md` § frontend catalogs all `frontend/*.js`**.
* **C3 / C4** remain open as specified above (later in sequence).
* **C30:** triage placed **2026-08-27** — kickoff before code (UI chrome, cost config keys, last-session persist home).
* **C33:** triage **2026-09-01** + expand **2026-09-03** (nameplates @100% / 10 min; sauna kWh 7d+m/y UX) — kickoff before code. Admin live timers → **C39** ✅.
* **C39:** ✅ **Done 2026-09-08** — Admin Sauna/IR unified pane + R_th display + WISC water one-line.
* **C38 + L4:** ✅ **Done 2026-09-08** — session telemetry / PID analysis v1 + LCD WISC + Real W gate.
* **C41:** ✅ **Done 2026-09-09** — first-boot DB + learn window + Admin/WISC polish + absolute sauna Wh (`11001`).
* **C36:** triage **2026-09-04** — right-click device → History modal (event table); kickoff before code.
* **C37:** ✅ **Done 2026-09-09** — OnePlus 12 smoke; resume force-SSE + overlay no x-cloak.
* **C40:** ❌ **Cancelled 2026-09-09** — PID v2 not open; re-triage when wanted.
* **C44:** ✅ **Done 2026-11-14** — snapshot-fail / reboot retry; product [`reference.md`](../reference.md) / [`architecture.md`](../architecture.md).
* **C45:** ✅ **Done 2026-11-14** — outside adaptive bias; product [`sauna-ir.md`](../sauna-ir.md) §3.8.
* **C46:** kickoff **locked 2026-11-30** — banner and bell, idx and name, **×N** on repeats, good read keeps both lines, fail-after-good is a new line, restart clears RAM. Distinct from **C17**.
* **C31 + C32:** ✅ **Done 2026-08-30** — combined ship; Pi smoke; product SoT [`sauna-ir.md`](../sauna-ir.md) §4–5.
* **Ops — cinema rule merge:** confirm pickable state = **`switch.epson`** (or other) before YAML rewrite.
* NOT CONNECTED + admin **`vNN`** → **B10G** ✅ (**2026-08-12**); overlay copy/milestones → **B10L** ✅ (**2026-09-05**).

## ✅ C44 — bugfix: UI SSE reconnect / NOT CONNECTED loop — **Done 2026-11-14**

**Letter:** **C44**. Affinity: Operator shell (SSE / offline overlay / Explorer). Size **mid**. **bugfix**. **Close-out 2026-11-14** (operator).

**Product reference (canonical):** [`reference.md`](../reference.md) (`app.js`, `GET /api/state/sse`) · [`architecture.md`](../architecture.md) § Sliding WATCHDOG / C44 retry.

### Operator requests (verbatim)

**2026-09-15:**

> why does Wanos UI not re-connect when backend is rebooted?

**2026-11-14** (Android fold + kickoff; OnePlus 12 Chrome Explorer; backend was up; hard reload fixed; trigger unknown / occasional):

> sometimes, I get this: screenshot: find possible causes
> … Waiting for snapshot… cycle …
> fold into C44
> 1: chrome · 2: untested · 3: include backend reboot re-link · 4: yes (self-heal) · 5: can't replay

### Shipped summary

| Area | Outcome |
|---|---|
| Retry | `_scheduleSseConnectRetry` / `_cancelSseConnectRetry` — single-flight **3 s** |
| Snapshot fail | Schedules retry (no hard-reload dead-end); 401/403 → login, no retry spam |
| SSE drop / watchdog | Same scheduler; B10H fresh-snapshot quiet reconnect unchanged |
| Scope | Explorer / `app.js` surfaces; Z-Wave / Automations clients out |
| Docs | [`reference.md`](../reference.md) · [`architecture.md`](../architecture.md) |

**Out of scope (unchanged):** reopen **C37**; iOS; Admin restart UX; separate Z-Wave/Automations SSE clients; deterministic Android repro.

**Last DoD:** Product docs audited against shipped C44 behaviour (**2026-11-14**). `phaseC-shell.md` stays active (other C items open) — no `_archive/` move for this subphase.

## ✅ C45 — Sauna PID cold-start adaptive bias — **Done 2026-11-14**

**Letter:** **C45**. Affinity: Operator shell (sauna PID). Size **mid**. **Close-out 2026-11-14** (operator). Not a reopen of cancelled **C40** (PID v2).

**Product reference (canonical):** [`sauna-ir.md`](../sauna-ir.md) §3.8 · [`reference.md`](../reference.md) (`sauna_controller.py`, `sauna_handlers.py`) · `config.yaml` `sauna.setpoint_bias*`.

### Operator request (verbatim, 2026-11-14)

> check the latest sauna sessions: the last one was 1% modulation when the mod rised again: it could not reach the setpoint "in 1 go" -- probably because the starting temp (november) was colder than the starting temp during summer (check sessions) -- is it an idea to rise the P component of the PID when the starting temp is lower, so that it CAN reach the setpoint "in 1 go"?

### Shipped summary

| Area | Outcome |
|------|---------|
| Schedule | At `SAUNA_ON`, freeze PID bias from `outside_temp`: linear **19 °C → −1**, **0 °C → +1**, clamp; missing outside → **0** |
| Modes | Same frozen bias for **autohold** and **nohold**; hold/pause dump unchanged |
| Config | `sauna.setpoint_bias` (+ warm/cold outside anchors, cold bias, missing fallback) |
| State / telemetry | `sauna.session_setpoint_bias`; sample rows keep applied `setpoint_bias` |
| Docs | [`sauna-ir.md`](../sauna-ir.md) §3.8 + reference catalog |

**Out of scope (unchanged):** **C40** PID v2; global `kp` retune; vent plant.

**Last DoD:** Product docs audited against shipped C45 behaviour (**2026-11-14**). `phaseC-shell.md` stays active (other C items open) — no `_archive/` move for this subphase.

---

## 📋 C46 — bugfix: SHT11 fault banner has no time and never clears 🔜 TODO

**Letter:** **C46**. **Sequence** #48 (parallel — no Ops7 prereq). **Affinity:** Operator shell (Admin hardware banner + bell). Size **low**. **bugfix**. **Kickoff locked 2026-11-30.** **Code landed 2026-11-30** — not closed (no Pi smoke).

**Operator request (verbatim, 2026-11-30):**

> 1/ Hardware Bus Exception Dropped! Faults logged on peripheral interfaces: 20002, 20001
> (no timestamp here - can you add this should it happen again)

> add those 2 to the to-do list; triage this as bugfix and kickoff

> C46: both banner & bell / idx + text / restart clears the list

> C46: like the other messages, add eg 10x if it repeated 10x - makes sense? a good: don't remove both - if failed after good again: new line

The second fix in that same “those 2” is **G25** (HomeWizard re-enable), not this section. An earlier note said a good read would drop the idx. **Superseded** by the lock below: a good read does not remove the banner line or the bell line.

### Locked 2026-11-30

| Topic | Lock |
|---|---|
| Surfaces | **Banner and bell** |
| Label | **idx and name** (e.g. `20002 sauna low`, `20001 sauna high`) |
| Restart | List clears with process RAM, same as today. Not written to NVM. |
| Repeat | One open episode per probe: each further failed read bumps **×N** and moves the timestamp to that read. Same rule as other bell rows (`AlertManager` refreshes time and increments `count`). |
| Good read | Does **not** remove the banner line or the bell line. It closes the episode. |
| Fail after good | Next failed read is a **new** banner line and a **new** bell line (count starts at 1). The previous lines stay. |

### Verified facts

* Banner is `frontend/admin.html`: shown while `hardware.sensor_errors` is non-empty. Copy is “Hardware Bus Exception Dropped!” plus the idx list. No timestamp field.
* `handle_sensor_error` (`core/event_handlers/hardware_handlers.py`) appends `idx` once. Nothing removes it. List is RAM-only (`HardwareState.sensor_errors`).
* `SENSOR_ERROR` is dispatched from `hardware/sensors.py` after **2** consecutive read exceptions on that probe, and only while `sht11_enabled` is true. A transition to dead also logs `SHT11 sensor DEAD` (that log line has a time; the banner does not).
* Site map (`config_hardware.yaml`): **20001** sauna high (pins 11/25), **20002** sauna low (pins 7/8), **20003** cinema, **20004** badk 1e. The reported list was **20002, 20001** only. Those two probes use separate pin pairs. Poll order in that file is 20004, 20003, 20001, 20002, so a single pass would append 20001 before 20002. The badge order means 20002 latched on an earlier pass than 20001.
* Bell rows from **20 Nov 09:21** were still present on **30 Nov**. Alerts live in RAM, so that process had been up since that boot. The banner can be days old.
* Sauna-active path already emergency-stops the heater when a sauna probe errors. That behaviour is separate from the banner.
* **C17** is dismiss-vs-reload. Do not merge.

**Open:** none.

**Out of scope:** diagnosing why those two probes failed; GPIO output arming; **G25**. **G26** cancelled.

**C46 DoD (stub):** Banner and bell each show idx + name, a timestamp, and **×N** when that episode repeated. A good read leaves both lines up and closes the episode. The next failure after that is a new line on both. Restart clears the list. Pi smoke: repeat, recover, fail again. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**

---

## ✅ C47 — Admin PC WOL modal — **Done 2026-12-28**

**Letter:** **C47**. Affinity: Operator shell (Admin General Diagnostics). Size **mid**. Feature. **Close-out 2026-12-28** (operator smoke).

**Product reference (canonical):** [`reference.md`](../reference.md) § Admin PC WOL (C47) · `config.yaml` `pc_wol` · `core/pc_wol.py` · Admin APIs `/api/admin/pc-wol`.

**Depends on:** none. **G30** (PC → `pc_power` 0 W link assess) is related plant telemetry; do not merge.

**Operator request (verbatim, 2026-12-28):**

> in the admin page, in the General Diagnostics pane, add a button "PC WOL" (Wake On Lan) - when pressing that button, a modal will open, which will have 2 entry fields: 1 is IP address (default 10.32.251.38) and a 'ping now' button - clicking that button tests if this IP is reachable - if it is NOT reachable: enable the 2nd button and field, with the MAC (default BC-FC-E7-19-DD-A6) - & when the MAC is a correct MAC, enable the "send WOL now" button - have a 'WOL sent' message
> no code yet, give insight & recommentations

> in the modal: add info on current power of PC and PC monitors
> icmp is operational on the PC, so I would like to keep that - give alternatives to check if the PC is "ON" or "OFF"
> ping and wol is indeed restricted to local LAN
> when modal opens:
> 1/ give info on current power (PC & PC monitors)
> 2/ IP field button is visible: with the default - when it is a valid IP, enable ping button (and/or alternative you give)
> 3/ when PC is deemed "OFF", show MAC field (with the default) & when the MAC is valid, enable the "send WOL now" button
> 4/ when sent: give msg "WOL sent" and automatically retry ping after 5 seconds
> plus your recommendations (allow ping & WOL only when PC rail is on)
> 1: yes
> 2: see above
> 3: what is a mac-test ?
> 4: lets have them display only - the MAC is fixed, IP is a DHCP reservation so it won't change, they are both in config.yaml
> 5: refuse WOL
> 6: see above
> give recommendation
> triage this, then kickoff

> when PC power < 10W: deemed OFF as well, PING button should still be there, but add a warning that the power is low and that the PC is probably off - give insight
> add ip neigh lookup as info:is a "last seen" also available?
> 10.32.251.38 dev eth0 lladdr bc:fc:e7:19:dd:a6 REACHABLE
> Auto-ping when the modal opens: yes, if power is ON
> after 5s ping fail: make that 10s and if fail: show warning and add message for manual retry, no auto-retry
> sequence top
> config keys ok
> what is a "mac test"?
> on the PC, ports 135, 139 and 445 are open - is this a possible additional test?
> is a test via python the currect WOL method?
> 'import socket; s=socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1); s.sendto(b"\xff"*6 + bytes.fromhex("BCFCE719DDA6")*16, ("255.255.255.255", 9)); s.close()' or are there better methods? 
> re-assess

> add ip -s neigh as additional info
> 10.32.251.38 dev eth0 lladdr bc:fc:e7:19:dd:a6 ref 1 used 1276/0/1276 probes 1 REACHABLE
> but transform this message to readable format, give proposal
> when doing IP ping, have the script check the MAC for that IP, if it doens't match what is configured for the MAC, give error (and since the ping is operational, wol is not active anyway)
> open Q:
> 1: deemed ON
> 2: skip
> 3: yes
> re-assess

> 1: ok
> 2: yes
> 3: ok

> 1: 2 pings, 1s timeout
> 2: give proposal
> 3: subnet .255 - 3 packets - give recommendation
> 4: treat as low
> 5: PI is on the same lan

> all confirmed, implement

**Operator request (verbatim, 2026-12-28) — phone UI, folded into C47:**

> works - but UI on smartphone is not ok - see screenshots
> 1/ remove the wide "lan mode manual" from smartphone screens
> the rest of the admin page shows correctly on smartphone
> but 2/ the PC WOL page is too wide
> assess
> fold into this phase and kickoff

**Operator answers (verbatim, 2026-12-28) — phone UI:**

> Hide the whole Lab Mode card on phone, including the enable toggle
> below 768
> stack PC WOL rows on phone
> a phone should always get the phone layout

**Operator request (verbatim, 2026-12-28) — phone overflow:**

> on phone, the layout is broken - sometimes it shows stuff, sometimes not, see screenshot
> lock and implement

**Operator request (verbatim, 2026-12-28) — phone paint:**

> not fixed see att @C:\data\downloads\Photos-1-001.zip
> implement

**Operator request (verbatim, 2026-12-28) — lab-hide paint:**

> v30 shows, same problem
> it was not before you removed the lab pane - check what you did and how to fix it
> implement

**Operator request (verbatim, 2026-12-28) — phone WOL one-line rows:**

> works now
> put the reslt of PC rail, pc power, monitor rail & power, IP & ping reply on the same line - there is room enough horitontally

**Operator answer (verbatim, 2026-12-28):** label left, after that a semicolon and then the value, don't right-align the value

**Operator request (verbatim, 2026-12-28) — post-WOL wait:**

> raise the auto-ping after wol to 15s, implement

**Operator request (verbatim, 2026-12-28) — close-out:**

> close phase
> all smokes done, close

### Shipped summary

| Area | Outcome |
|---|---|
| Modal | Admin General Diagnostics **PC WOL**: live PC/monitor rail + watts, display-only config IP/MAC, ICMP + neighbour MAC check, WOL when deemed OFF and rail ON |
| Ping / WOL | 2× ICMP / 1 s + RTT; neighbour on `pc_wol.iface` only; 3× `wakeonlan` to subnet broadcast; post-WOL wait **15 s** |
| Phone | Lab card hidden; WOL label+value one line; closed DaisyUI dialogs `display: none`; no root overflow clip |
| Docs | [`reference.md`](../reference.md) § Admin PC WOL (C47) |

**Out of scope (unchanged):** Blockly / WISC / kiosk WOL; editing IP/MAC in the UI; waking with the PC rail OFF; changing **G30** / PC Master Power toggle; LG WOL; **C15** lab-switch relocation.

**Last DoD:** Product docs audited against shipped C47 behaviour (**2026-12-28**). `phaseC-shell.md` stays active (other C items open) — no `_archive/` move for this subphase.

---

## 📋 C47b — PC WOL transition auto-ping 🔜 TODO

**Letter:** **C47b**. **Sequence** #1 (placed 2026-12-28 as the current follow-up; operator did not name a slot). **Affinity:** Operator shell (Admin PC WOL modal). Size **low**. Feature (not a bugfix). **Triaged 2026-12-28.** **Kickoff locked 2026-12-28.** Operator: `lock confirmed - implement`.

**Depends on:** **C47** Done.

**Operator request (verbatim, 2026-12-28):**

> when there is a transition between "PC is reachable" to or from "PC power is low, PC is probably OFF": perform an auto-pint 15s after the transtion: the same 15s as the auto-ping after wol - assess and fold into C47: kickoff

**Operator answers (verbatim, 2026-12-28):**

> 1: ping-status flip should trigger ping again, only PC power or PC rail
> 2: yes
> 3: yes
> 4: no, only trigger if it falls below or rises above the "power low" edge
> 5: 1 shared timer
> 6: during wait: disable wol also
> 7: reuse
> 8: yes
> 9: if still agree: stop timer, do not rearm
> 10: indeed
> triage and kickoff as C47b

**Operator answers (verbatim, 2026-12-28, remaining Qs):**

> 1: re-arm
> 2: if that pair disagrees: start 15s timer to ping
> 3: if MAC mismatch: state error, clear PC ping status and give red error
> 4: only auto-ping when the modal is open
> 5: if is crosses again: restart timer
> 6: ping now is not disabled - if user clics that: check if re-arm is needed

**Operator answers (verbatim, 2026-12-28, last remaining Qs):**

> 1: yes, if the state is not "valid": arm wait
> 2: every PC rail change should arm timer
> 3: stopped: error msg only
> 4: yes
> 5: no

**Operator answers (verbatim, 2026-12-28, valid / rail OFF / open):**

> 1: missing ping, ping error is also not valid - rail off and ping rely
> 2: rail OFF: PC is not on, so doing a ping is nt usefull: remove ping results
> 3: yes

**Operator answers (verbatim, 2026-12-28, valid confirm / clear list):**

> 1: ok
> 2: typo
> 3: yes
> 4: all except errors : assess & confirm
> 5: yes

**Operator answers (verbatim, 2026-12-28, confirm):**

> 1: confirmed
> 2: confirm

**Operator answers (verbatim, 2026-12-28, overlap / offline-sync):**

> 1: don't restart the timer, this is expected
> 2: if rail offline or sync: treat as OFF but if offline or syncing: show error that device is not readable (same for all 4 devices)

**Operator answers (verbatim, 2026-12-28, not-readable follow-up):**

> 1: give proposal
> 2: ok
> 3: check what the Watt reading is if the rail is OFF (not offline)
> 4: ping path unchanged, only error on the monitor device
> 5: in adddition to

**Operator answers (verbatim, 2026-12-28, not-readable confirm):**

> 1 ok
> 2 ok

**Operator answers (verbatim, 2026-12-28, MAC clear / unread count):**

> 1: same ping-result clear list as rail OFF
> 2: if all are "unread" show 1 general error

**Operator answers (verbatim, 2026-12-28, unread line / MAC keep):**

> 1: list all error devices in 1 error-line, 1, 2, 3 or all 4
> 2: give proposal
> 3: keep MAC error also

**Operator answers (verbatim, 2026-12-28, unread confirm / MAC line):**

> 1 ok
> 2 MAC error on different line

**Operator answers (verbatim, 2026-12-28, rail-off line):**

> 1: diffent lines

### Scope (kickoff, not locked)

While the Admin **PC WOL** modal is open, a qualifying edge arms one shared **15 s** timer, then the same ping check as after WOL. Qualifying edges named so far: ping-status flip, PC power crossing the low-W edge (including `--`), and PC rail. Monitor rail/watts stay out. No product code until answers are confirmed and `implement`.

### Kickoff — verified facts

* C47 modal watts and rail are live from Admin state. Low-W warning is `pcWolLowWatts`: missing watts or PC W `< off_watts` (config default 10).
* Ping status (`PC is reachable.` / not reachable) changes only when a ping check finishes.
* C47 lock: low watts do **not** override a good ping. Both the reachable line and the low-W warning can show together.
* Post-WOL path already waits **15 s**, sets `pcWol.busy`, shows `Waiting 15 s, then ping.`, then runs the same ping check. Close resets state and clears `waitTimer`.
* **Ping now** and **Send WOL now** are already disabled while `pcWol.busy`.
* Rail not ON already refuses ping and WOL. C47 copy for OFF / OFFLINE / SYNCING is the same: `PC rail is off. Ping and WOL refused.`
* Modal live rows today: PC rail and monitors rail show `ON` / `OFF` / `OFFLINE` / `SYNCING`. PC power and monitors power show watts or `--`. Power rows do not currently print `OFFLINE` / `SYNCING`.
* **Q3 check (clone, not a live Pi snapshot):** when `zwave.pc` turns **OFF**, `hardware_links.power_meters` flushes `sensor.power.pc_power` to **0.0 W** (`state_manager` OFF interceptor). Same for monitors. Modal then shows `0.0 W`. That is a readable watt value, not `--`. **G30** may later retire that flush; until then C47b sees `0.0 W` on rail OFF.
* **B33** (locked, Sequence #2) later changes C47/C47b low-W to the 10-sample average SoT. C47b is first, so this kickoff still watches the live `pc_power` value the modal already shows.

### Operator answers — recorded, not locked

Mapped to the 2026-12-28 kickoff questions. Not locked until confirmed.

| # | Original question | Recorded answer |
|---|---|---|
| 1 | Watt edge only, or also ping-status flip? | Ping-status flip should trigger ping again. Watch only **PC power** or **PC rail** (not monitor). |
| 2 | Is the shipped low-W warning the “probably OFF” side? | Yes: `PC power is low. The PC is probably off.` |
| 3 | Do `--` transitions start the wait? | Yes. |
| 4 | Chatter: restart the timer, or ignore until the pending ping finishes? | No. Trigger only when PC W falls below or rises above the low-W edge. |
| 5 | One shared 15 s timer, or two? | One shared timer. |
| 6 | Disable Ping now / Send WOL now during the wait? | During wait: disable WOL also. |
| 7 | Wait copy | Reuse `Waiting 15 s, then ping.` |
| 8 | Cancel on modal close or rail OFF? | Yes. |
| 9 | If watts and ping still disagree, stop or rearm? | If still **agree**: stop timer, do not rearm. Later: if still disagree, **re-arm**. |
| 10 | Modal open only? | Indeed. |

**Operator answers — remaining Qs, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | After delayed ping, still disagree? | Re-arm. |
| 2 | What is disagree? | If that pair disagrees: start 15 s timer to ping. The named pair is `PC is reachable.` + low-W warning. |
| 3 | Ping-status flip vs MAC mismatch? | If MAC mismatch: state error, clear PC ping status, red error. |
| 4 | Which PC rail change arms the timer? | Operator: only auto-ping when the modal is open. Rail edge not named. |
| 5 | Recross during armed wait? | If it crosses again: restart timer. |
| 6 | Ping now during wait? | Ping now is not disabled. If the user clicks it: check if re-arm is needed. |

**Operator answers — last remaining Qs, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | Reverse pair / disagree? | Yes. If the state is not **valid**: arm wait. |
| 2 | Which PC rail change arms? | Every PC rail change should arm the timer. |
| 3 | After MAC mismatch? | Stopped: error msg only. |
| 4 | Ping now during wait? | Yes: cancel wait, ping now, then check re-arm. |
| 5 | Ping now during post-WOL wait? | No. C47 post-WOL wait still disables **Ping now**. |

**Operator answers — valid / rail OFF / open, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | What is not valid? | Missing ping and ping error are also not valid. Verbatim also: `rail off and ping rely`. |
| 2 | Rail ON→OFF? | Rail OFF: PC is not on, ping is not useful: remove ping results. |
| 3 | After modal-open auto-ping, already not valid? | Yes: arm the 15 s wait. |

**Operator answers — valid confirm / clear list, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | Valid pairs? | Ok. Valid is only: reachable + W at/above `off_watts`; not reachable + low-W / `--`. |
| 2 | `rail off and ping rely` | Typo. Means **ping reply**. |
| 3 | Rail OFF cancel + clear? | Yes. |
| 4 | Remove ping results? | All except errors. Assess and confirm. |
| 5 | Open auto-ping first? | Yes. Missing ping does not arm the 15 s wait until that first ping finishes. |

**Operator confirm (2026-12-28):** Q4 clear/keep list confirmed. All recorded C47b answers confirmed. Kickoff still not locked: one overlap question was dropped from the Q&A and never answered.

### Q4 assess — rail OFF clear list (confirmed 2026-12-28)

Ping-check / derived ping UI. Clear these:

* `pingDone`, `reachable`, `deemedOff`, `macMismatch`
* `status` line (`PC is reachable.` / not reachable / retry / WOL sent / waiting)
* Ping reply RTT (`pingMs` / `pingMsDisplay`; row hides when `pingDone` is false)
* Neighbour block → `LAN neighbour: none`
* `no WOL packet is to be sent, PC is live` (derived; hides when ping state is cleared)
* WOL MAC + **Send WOL now** (derived from ping/deemed-OFF; hide)

Keep, because they are not ping results:

* Red `pcWol.error` (including `PC rail is off. Ping and WOL refused.` and a prior MAC-mismatch error)
* Live rail, live watts, monitors, IP, low-W warning
* Config host / MAC / `off_watts`

**Operator answers — overlap / offline-sync, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | Post-WOL wait overlap | Do not restart the timer. This is expected. |
| 2 | Rail OFFLINE / SYNCING | Treat as OFF. If offline or syncing: show error that the device is not readable. Same for all 4 devices. |

**Operator answers — not-readable follow-up, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | Exact not-readable copy | Give proposal. |
| 2 | The 4 devices | Ok: PC rail, PC power, monitors rail, monitors power. |
| 3 | Power not readable vs rail OFF | Check watt reading when rail is OFF (not offline). |
| 4 | Monitor only offline/syncing | Ping path unchanged. Only error on the monitor device. |
| 5 | PC rail OFFLINE/SYNCING copy | Not-readable error **in addition to** `PC rail is off. Ping and WOL refused.` |

### Q3 finding — rail OFF watts (clone)

Rail **OFF** (device readable, value OFF): linked meter is flushed to **0.0 W**. Modal shows `0.0 W`. Low-W warning shows. This is **not** the not-readable case.

Not readable for a power row: missing/unparseable value, including `--` / `DEAD` (parse fails → `--`). Rail row not readable: `OFFLINE` or `SYNCING`.

**Operator confirm (2026-12-28):** not-readable strings ok. Power not readable = `--` / unparseable / `DEAD`. Rail OFF `0.0 W` is readable.

### Proposed not-readable copy (confirmed 2026-12-28)

One red line per unread device, same modal error style:

* `PC rail is not readable.`
* `PC power is not readable.`
* `Monitors rail is not readable.`
* `Monitors power is not readable.`

PC rail OFFLINE/SYNCING: also keep `PC rail is off. Ping and WOL refused.`

**Operator answers — MAC clear / unread count, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | MAC mismatch clear | Same ping-result clear list as rail OFF. |
| 2 | Several unread | If all are unread: show 1 general error. Later superseded: list all unread devices in 1 error-line, whether 1, 2, 3, or all 4. |

**Operator answers — unread line / MAC keep, recorded, not locked**

| # | Question | Recorded answer |
|---|---|---|
| 1 | Partial unread | List all error devices in 1 error-line, 1, 2, 3 or all 4. |
| 2 | General error copy | Give proposal. |
| 3 | MAC error | Keep MAC error also. |

**Operator confirm (2026-12-28):** `Not readable: …` line ok. MAC error on a different line.

### Proposed unread error line (confirmed 2026-12-28)

One red line. Device labels in modal order: `PC rail`, `PC power`, `Monitors rail`, `Monitors power`.

* 1 unread: `Not readable: PC rail.`
* 2 unread: `Not readable: PC rail, PC power.`
* 3 unread: `Not readable: PC rail, PC power, Monitors rail.`
* 4 unread: `Not readable: PC rail, PC power, Monitors rail, Monitors power.`

This replaces the earlier per-device sentences and the all-4 general string.

**Operator answer (2026-12-28):** rail-off copy and not-readable are on different lines. Typo `diffent` = different.

### Lock (confirmed 2026-12-28)

Modal open only. No background ping when closed.

On open: C47 auto-ping first. Missing ping does not arm the 15 s wait until that first ping finishes. If the state is then not **valid**, arm the wait.

**Valid** only:
* `PC is reachable.` and PC W at/above `off_watts`
* `PC is not reachable.` and low-W / `--`

Not valid (arm wait): the other ping/watt pairs; missing ping; missing ping reply; ping error. `--` counts as low-W. Rail OFF `0.0 W` is readable.

Watch PC power and PC rail only. Low-W trigger only on a fall below or rise above `off_watts`. Recross during a transition wait restarts that 15 s. During the C47 post-WOL wait, do **not** restart; that watt/rail change is expected.

One shared 15 s timer. Wait copy: `Waiting 15 s, then ping.` After the delayed ping: valid → stop, do not rearm; not valid → re-arm. Ping-status flip can make the state not valid and start another wait.

Transition wait: **Send WOL now** disabled; **Ping now** stays enabled. **Ping now** cancels the wait, pings now, then re-arms if still not valid. Post-WOL wait still disables **Ping now**.

Rail OFF / OFFLINE / SYNCING: treat as OFF. Cancel timer. No ping. Clear ping results except errors. Close also cancels.

MAC mismatch: same ping-result clear list; keep MAC error; stop timer; do not re-arm.

Unread devices, one red line: `Not readable: …` listing `PC rail`, `PC power`, `Monitors rail`, `Monitors power` in that order. Power unread = `--` / unparseable / `DEAD`. Rail unread = OFFLINE / SYNCING. Monitor unread does not change the ping path.

Red lines stay separate: not-readable, `PC rail is off. Ping and WOL refused.`, MAC error.

C47b ships on live `pc_power`. **B33** later moves low-W to the 10-sample average.

**Open:** none. Lock confirmed 2026-12-28.

**Out of scope (proposed):** monitor rail/watts; ping while the modal is closed; changing the 15 s value; changing C47 deemed-ON rules.

**C47b DoD (stub):** qualifying modal-open edges arm one shared 15 s wait, then the C47 ping check; WOL disabled during the wait; close/rail OFF cancels; Pi smoke. **Last DoD: audit & update ALL `docs/**/*.md` (and root README) against shipped behavior.**