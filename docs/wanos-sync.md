# WanOS sync (PC ↔ Pi)

Day-to-day deploy and pull between the Windows workstation and the Pi. Transport: **rsync over SSH** (no Samba/`Z:` required for sync). The engine uses Scoop git **MSYS** `ssh.exe` with `rsync-msys2` — not Windows OpenSSH.

| File | Role |
|------|------|
| `helpers/wanos-sync.bat` | Windows wrapper |
| `helpers/wanos-sync.ps1` | Engine (normalize, mirror, stats pull, log pull) |
| `helpers/wanos-sync.config.txt` | Includes / excludes / `[PiSsh]` (no secrets) |
| `docs/wanos-sync.md` | This document |

Samba is **not used** (Ops7: do not install on fresh main Pi). Sync does not use it.

### WLW pair (with be90webserver)

| Side | Tool |
|------|------|
| PC → Pi live | This repo: `helpers\wanos-sync.bat … wlw` (repo word required) |
| Pi clone → Pi live | This repo: `helpers/wlw-sync.sh test\|run\|info wlw` — reads **`wanos-sync.config.txt`**. `-v` lists copy and delete paths; unchanged stays a count. The same script mirrors WanOS with `wanos`. |

be90webserver has **no** sync script — do not re-add `helpers/wlw-sync.sh` there.

Product locks: be90webserver `docs/wlw-sync.md`. Sync/deploy tools are **operator-only** (User Rule **Deploy / sync - operator only**). Keep PC + Pi tools matched when you change excludes/compare/LF rules; update both product docs together.

**Excludes SSoT:** `[MirrorExcludeDirs]` / `[MirrorExcludeFiles]` in `helpers/wanos-sync.config.txt` — **one list** for main + lcd + wlw + Pi `wlw-sync.sh`. Sync does **not** read `.gitignore`. No bare `bootstrap`; no AI Studio names. `LICENSE` deploys; `_lcd-agent` is mirrored on main if present.

**Compare:** PC and Pi mirrors for **wanos**, **lcd**, and **wlw** all use `--checksum --no-times` (content, not size+mtime).

**Line endings:** Pi live tree must be **LF**. PC `test` / `run` / `push` / `codeimport` CRLF→LF-normalize from one SSoT: `helpers/wanos-sync.config.txt` `[LfNormalizeExtensions]` + `[LfNormalizeBasenames]` (shared by wanos + lcd + wlw). Includes `.yaml` / `.yml` / `.bash` / `.webmanifest` and basenames `LICENSE` / `motd`; binaries left alone. Skips `[MirrorExcludeDirs]` / `[MirrorExcludeFiles]` (e.g. `docs/logs` session CSVs — logcopy-owned). `test` dry-runs preview (no write). Normal console: normalize **count** only; `verbose` lists each path. WanOS and be90 `.gitattributes` set `eol=lf` for the same extension set (+ `LICENSE` / `motd`).

---

## What it does

| Job | Direction | Behaviour |
|-----|-----------|-----------|
| Mirror | Local → Pi | `rsync --delete` + shared config `[MirrorExcludeDirs]` / `[MirrorExcludeFiles]` for **main + lcd + wlw** (P2) |
| Stats / repo pull | Pi → Local | YAML Pi-wins (`--ignore-times`); DBs/NVRAM → OneDrive (`-u`) — **main Pi only** |
| Log pull | Pi → Local | `/var/log/wanos/wanos*` → OneDrive `logs\` (main, flat) or `logs\lcd-agent\` (`lcd`); WLW: `/var/log/wlw/wlw*` + Nginx vhost logs → `logs\wlw\`; WLW state **pull** (not mirror) → `logs\wlw\state\` (`wlw.sqlite`; `budget*.sql`/`budget*.zip`; `budget/*.sqlite`; `budget/*.json` incl. `obio-credentials-*.json`; never `.env`; never push; no legacy `budget.sqlite`) |
| Sessionlog pull | Pi → Local | `{RemoteRoot}/sessionlog/*` → OneDrive `logs\` (flat) — **main WanOS only**; skip if remote dir missing |
| Logcopy | Local → git | `wanos*` (+ session CSVs/DB on main) → `docs\logs` or `_lcd-agent\docs\logs`; WLW: `wlw*` + `hofmans.synology.me.*` → `be90webserver\docs\logs` — **always** after `run`; also mode `logcopy` alone. Locked/in-use dest files: red warn, skip, continue |

### Split Hue config (maps vs presets)

| File | Owner | Mirror (Local→Pi) | StatsRepoPull (Pi→Local) |
|------|-------|-------------------|---------------------------|
| `config_hue.yaml` | PC | Yes | No |
| `config_hue_presets.auto.yaml` | Pi (Explorer CRUD) | **No** (MirrorExclude); **Bootstrap** if missing on Pi | **Yes** (Pi wins) |

Edit lights/groups locally → `run` pushes `config_hue.yaml`. Edit presets on Pi → next `run` pulls `config_hue_presets.auto.yaml` into git. On first deploy, bootstrap pushes `.auto` from git when the Pi file is missing.

Pi cutover for Hue presets is complete; `config_hue_presets.auto.yaml` is now the operational source of truth.

Also Pi-owned (UI on live tree): `config_shelly.auto.yaml` (Shelly include), `config_homewizard.auto.yaml` (HomeWizard include, G17), and `config_zwave.auto.yaml` (Z-Wave map). All are **MirrorExclude** + **StatsRepoPull** (same pattern as `automations.auto.yaml`). A clone-to-live mirror must not delete them.

Also: LF-normalize on `test` / `run` / `push` / `codeimport` from `[LfNormalize*]` in config (all repo words; see **WLW pair**). `test` previews only (no write when dry-run).

### Modes

**WanOS (main Pi `.30`)** — repo word `wanos` is required. A bare `test` or `run` is an error.

```text
helpers\wanos-sync.bat test wanos
helpers\wanos-sync.bat test wanos verbose
helpers\wanos-sync.bat test pull wanos
helpers\wanos-sync.bat test pull wanos logcopy
helpers\wanos-sync.bat test pull wanos logcopy verbose

helpers\wanos-sync.bat run wanos
helpers\wanos-sync.bat run wanos verbose

helpers\wanos-sync.bat logcopy wanos
helpers\wanos-sync.bat logcopy wanos verbose
```

**LCD (LCD Pi `.51`; `_lcd-agent` → `/home/wannes/wanos`)**

```text
helpers\wanos-sync.bat test lcd
helpers\wanos-sync.bat test lcd verbose
helpers\wanos-sync.bat test pull lcd
helpers\wanos-sync.bat test pull lcd logcopy
helpers\wanos-sync.bat test pull lcd logcopy verbose

helpers\wanos-sync.bat run lcd
helpers\wanos-sync.bat run lcd verbose

helpers\wanos-sync.bat logcopy lcd
helpers\wanos-sync.bat logcopy lcd verbose
```

**WLW (main Pi `.30`; sibling repo `be90webserver` → `/home/wannes/be90webserver`)**

Product locks: `C:\data\git\be90webserver\docs\wlw-sync.md`.

```text
helpers\wanos-sync.bat test wlw
helpers\wanos-sync.bat test wlw verbose
helpers\wanos-sync.bat test pull wlw
helpers\wanos-sync.bat test pull wlw logcopy
helpers\wanos-sync.bat test pull wlw logcopy verbose

helpers\wanos-sync.bat run wlw
helpers\wanos-sync.bat run wlw verbose

helpers\wanos-sync.bat logcopy wlw
helpers\wanos-sync.bat logcopy wlw verbose
```

**codeimport (local mirror only; no SSH)**

```text
helpers\wanos-sync.bat codeimport <windows-folder>
helpers\wanos-sync.bat codeimport <windows-folder> verbose
```

**diff (one file PC vs Pi; SSH only; no mirror / stats / logcopy)**

```text
helpers\wanos-sync.bat diff <repo-relative-file> wanos
helpers\wanos-sync.bat diff <repo-relative-file> wanos verbose
helpers\wanos-sync.bat diff <repo-relative-file> lcd
helpers\wanos-sync.bat diff <repo-relative-file> lcd verbose
helpers\wanos-sync.bat diff <repo-relative-file> wlw
helpers\wanos-sync.bat diff <repo-relative-file> wlw verbose
```

| Mode / flags | Behaviour |
|--------------|-----------|
| `test` | Dry-run **mirror only** (`rsync -n` Local→Pi). No stats / log / state / sessionlog pull. |
| `test pull` | Dry-run pull jobs only (stats/logs/sessionlog or WLW state/logs). No mirror. |
| `run` | Normalize + mirror + stats pull + log pull + sessionlog pull + **logcopy** (main WanOS) |
| `logcopy` | Log pull + sessionlog pull + copy `wanos*` / `sauna_session_*.csv` / `sauna_sessions.db` into git `docs\logs` only (no mirror / stats / normalize) |
| `diff <path>` | Compare one repo-relative file PC vs Pi (normalized text); binary = sizes only; missing-side info (exit 0) |
| `… lcd` | Same modes against **LCD Pi**: mirror `_lcd-agent/` → `10.32.251.51:/home/wannes/wanos` (no stats/YAML pull); logcopy → `_lcd-agent\docs\logs`; diff uses `_lcd-agent` as local root. Checksum compare + `[LfNormalize*]` like main. |
| `… wanos` | Main WanOS. Required word (no default). Checksum compare + `[LfNormalize*]` (`test` preview / `run` write). |
| `… wlw` | Same modes against **WLW**: mirror `C:\data\git\be90webserver` → `10.32.251.30:/home/wannes/be90webserver` (no stats/sessionlog); log pull `/var/log/wlw/wlw*` + Nginx vhost logs; logcopy → `be90webserver\docs\logs`; diff uses be90 tree as local root. Checksum + shared `[LfNormalize*]`. Mutually exclusive with `wanos` and `lcd`. |
| `test pull … logcopy` | Dry-run also previews the git `docs\logs` copy (requires `test pull`; default `test` is mirror-only) |
| `codeimport <path>` | Local mirror into folder only (path required; no SSH; not with `wanos` / `lcd` / `wlw` / `logcopy`) |

Modes are **mutually exclusive**. `wanos-sync.bat test run` (or any two of `test` / `run` / `logcopy` / `codeimport` / `diff`) exits with an error — do not combine them. Do not pass trailing `logcopy` with `run` — it is always included. Every mode except `codeimport` requires exactly one of `wanos`, `wlw`, or `lcd`. `diff` allows that repo word, the file path, and `verbose`.

### Pi clone → live

`helpers/wlw-sync.sh` is mirror-only (no log or state pull). Repo word is required. Compare is `--checksum --no-times` for both repos. Same exclude list.

```text
bash ~/wanos/helpers/wlw-sync.sh test wanos
bash ~/wanos/helpers/wlw-sync.sh run wanos
bash ~/wanos/helpers/wlw-sync.sh info wanos
bash ~/wanos/helpers/wlw-sync.sh test wlw
bash ~/wanos/helpers/wlw-sync.sh run wlw -v
bash ~/wanos/helpers/wlw-sync.sh info wlw
```

| Repo | Source | Dest |
|------|--------|------|
| `wanos` | `/home/wannes/git/wanos/` | `/home/wannes/wanos/` |
| `wlw` | `/home/wannes/git/be90webserver/` | `/home/wannes/be90webserver/` |

### Normal vs `verbose` (console)

| Output | Normal | `verbose` |
|--------|--------|-----------|
| Config load / full rsync command lines / path diagnostics | off | on |
| Mirror changed files; stats / repo / LOG / SESSIONLOG / WLW EXTRA LOG transfer names | on | on |
| LF-normalize paths (`Converted CRLF-->LF: …`) | off — print **count** only (`Would normalize N` / `Normalized N`) | on (each path + extension list banner) |
| LogCopy per-file (`LogCopy: …`) | off — print **count** + done only | on |
| WLW STATE per-path header / file names | only when something **actually transferred** (+ transfer **count** on done) | every path (incl. idle) |

`verbose` also keeps config counts and full rsync command lines.

### diff mode

Compare one **repo-relative** file between the PC and Pi over SSH. No rsync mirror, stats pull, or logcopy.

| Case | Output | Exit |
|------|--------|------|
| Both exist, text, normalized content same | `Same (normalized text): …` | 0 |
| Both exist, text, different | unified diff via `git diff --no-index` | 1 (not a batch error) |
| Both exist, binary (by extension or NUL byte) | `Binary - not diffed` + PC/Pi sizes | 0 if same bytes, 1 if different |
| Local only | `Only on PC: …` | 0 |
| Remote only | `Only on Pi: …` | 0 |
| Neither | `Missing from both: …` | 0 |

Normalization before text compare: UTF-8 decode, strip BOM, CRLF/CR → LF (same rules as `.sh` normalize, read-only). Mirror excludes do **not** block diff — Pi-owned files such as `automations.auto.yaml` are valid targets.

Allowed trailing flags: `lcd`, `wlw`, `verbose` only.

Exit code **1** means the files differ after normalization; the batch wrapper does not treat that as a failure. Exit **2+** indicates a script or SSH error.

### Paths (this machine)

| Name | Value | Where |
|------|--------|--------|
| Repo | `C:\data\git\wanos` | `.ps1` |
| WLW source | `C:\data\git\be90webserver` | `.ps1` (sibling repo) |
| Stats / logs | `C:\data\OneDrive\data\professional\wanos\logs` | `.ps1` |
| Main Pi | `wannes@10.32.251.30:/home/wannes/wanos` | `[PiSsh]` |
| LCD Pi | `wannes@10.32.251.51:/home/wannes/wanos` | `[LcdPiSsh]` |
| WLW app root | `wannes@10.32.251.30:/home/wannes/be90webserver` | `[WlwPiSsh]` |
| LCD log pull local | `…\wanos\logs\lcd-agent` | `[LcdPiSsh] LocalLogSubdir` |
| WLW log pull local | `…\wanos\logs\wlw` | `[WlwPiSsh] LocalLogSubdir` |
| App logs remote | `/var/log/wanos/wanos*` (main/LCD) or `/var/log/wlw/wlw*` (WLW) | SSH sections |
| WLW Nginx logs | `/var/log/nginx/hofmans.synology.me.*.log` (+ `.log.1`; skip `.gz`) | `[WlwExtraLogFiles]` |
| WLW state pull | `/var/lib/wlw/wlw.sqlite`; `budget*.sql` / `budget*.zip`; `budget/*.sqlite`; `budget/*.json` (incl. `obio-credentials-*.json`) → `logs\wlw\state\` (pull only, not mirror; not logcopied to git; no `.env`; no legacy `budget.sqlite`) | `[WlwSqlitePullFiles]` |
| Session CSVs remote | `{RemoteRoot}/sessionlog/*` (e.g. `sauna_session_YYYYMMDD_HHMMSS.csv`) | main WanOS only; mirror-excluded |

Edit `[PiSsh]` / `[LcdPiSsh]` / `[WlwPiSsh]` Host/User/RemoteRoot if your Pis differ. Secrets never go in the config — only SSH keys. Reuse the same `id_ed25519` for both Pis (install pubkey on `.51` once — see `_lcd-agent/helpers/bootstrap/wanos-install-lcd-agent.md`). WLW uses the same key as main Pi `.30`.

**SSH binary:** `helpers/wanos-sync.ps1` calls `%USERPROFILE%\scoop\apps\git\current\usr\bin\ssh.exe` (full path, and that dir prepended on PATH). MSYS `rsync` plus `C:\Windows\System32\OpenSSH\ssh.exe` resets the protocol stream (`safe_read` 4 bytes / `Connection reset` / `0 bytes received`). Both binaries read the same `%USERPROFILE%\.ssh\` keys. Windows OpenSSH is still fine for one-time `ssh-keygen` and pubkey install from a normal prompt.

Console colours: yellow = files changing, red = deletes, cyan = section, green = done.

---

## Fresh Windows workstation setup

Run once on a new PC. Safe to re-run (skips existing Scoop/key).

```powershell
# --- WanOS sync workstation bootstrap ---
$PiUser = "wannes"
$PiHost = "10.32.251.30"
$KeyPath = "$env:USERPROFILE\.ssh\id_ed25519"

# 1) OpenSSH Client (elevate if Add-WindowsCapability fails)
if (-not (Get-Command ssh -ErrorAction SilentlyContinue)) {
    Add-WindowsCapability -Online -Name OpenSSH.Client~~~~0.0.1.0
}
ssh -V

# 2) Scoop
if (-not (Get-Command scoop -ErrorAction SilentlyContinue)) {
    Set-ExecutionPolicy -Scope CurrentUser RemoteSigned -Force
    irm get.scoop.sh | iex
}
$env:Path = "$env:USERPROFILE\scoop\shims;$env:Path"

# 3) rsync (NOT "scoop install rsync" — use rsync-msys2)
scoop install git
scoop bucket add raisercostin https://github.com/raisercostin/raiser-scoop-bucket 2>$null
scoop install rsync-msys2

# MSYS DLLs from Scoop git must be on PATH (rsync.exe). Sync itself pins this ssh.exe;
# User PATH still often has Windows OpenSSH first after reboot.
$GitUsrBin = "$env:USERPROFILE\scoop\apps\git\current\usr\bin"
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
if ($userPath -notlike "*$GitUsrBin*") {
    [Environment]::SetEnvironmentVariable("Path", "$GitUsrBin;$userPath", "User")
}
$env:Path = "$env:USERPROFILE\scoop\shims;$GitUsrBin;$env:Path"
where.exe rsync
rsync --version
if ($LASTEXITCODE -ne 0) { throw "rsync --version failed; open a new PowerShell and retry" }

# 4) SSH key
New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.ssh" | Out-Null
if (-not (Test-Path -LiteralPath $KeyPath)) {
    ssh-keygen -t ed25519 -C "wanos-sync-pc" -f $KeyPath
}
Get-Content "$KeyPath.pub"

# 5) Install pubkey on Pi (password OK once)
Get-Content "$KeyPath.pub" | ssh "${PiUser}@${PiHost}" "mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

# 6) Verify
ssh -o BatchMode=yes -o ConnectTimeout=10 "${PiUser}@${PiHost}" "echo ok"
ssh -o BatchMode=yes "${PiUser}@${PiHost}" "rsync --version"
```

**Pi:** `rsync` is in `helpers/bootstrap/backend/apt-packages.txt` (Phase 1). If missing:

```bash
sudo apt update && sudo apt install -y rsync
```

### First sync

```text
helpers\wanos-sync.bat test wanos
helpers\wanos-sync.bat run wanos
```

---

## Config notes

`helpers/wanos-sync.config.txt`:

- `[MirrorExcludeDirs]` / `[MirrorExcludeFiles]` — shared for main + lcd + wlw + Pi `wlw-sync.sh`. Not copied / not deleted on dest when matched. **`bootstrap` is not excluded** (`helpers/bootstrap/**` deploys). **`_lcd-agent` is not excluded** (main may carry the LCD tree). **`sessionlog`** excluded (Pi-owned; pull only). `*.md` excluded; **`LICENSE` deploys**. `wanos-sync.config.txt` **deploys** (Pi sh needs it); `.bat`/`.ps1` stay PC-only. File excludes include `*.bak` / `*.bak-*`, WLW `db+credentials` / file `logs`, `_tmp*`, `_archive` (dir).
- `[LfNormalizeExtensions]` / `[LfNormalizeBasenames]` — PC-only CRLF→LF before `test`/`run`/`push`/`codeimport` (one set for wanos + lcd + wlw). Basenames include `LICENSE` and `motd`. Walk skips `[MirrorExclude*]` paths. Pi `wlw-sync.sh` ignores these sections. Keep `.gitattributes` in sync with the extension/basename set.
- **`.cursor`** — IDE rules; excluded dir segment (PC-only)
- `[StatsInclude]` / `[StatsRepoPull]` — pull rules (repo YAML always overwrite; missing remote file skipped with warning)
- `[PiSsh]` — Host, User, RemoteRoot, RemoteLogDir, LocalLogSubdir (empty = flat into StatsDest), RemoteGlob
- `[LcdPiSsh]` — LCD Pi (same keys); `LocalLogSubdir=lcd-agent` lands pulls under OneDrive `logs\lcd-agent`
- `[WlwPiSsh]` — WLW on main Pi `.30`; source `C:\data\git\be90webserver`; `LocalLogSubdir=wlw`
- `[WlwExtraLogFiles]` — absolute Nginx log paths pulled flat into `logs\wlw\` (+ `.log.1` when present; skip `.gz`)
- `[WlwSqlitePullFiles]` — listed `/var/lib/wlw` paths (exact + shell globs on Pi) → `logs\wlw\state\` (pull only; never mirror whole dir; never `.env`; never push; not logcopied to git). Locked set: `wlw.sqlite`; top-level `budget*.sql` / `budget*.zip`; `budget/*.sqlite` (incl. B74 archived backups); `budget/*.json` (per-user `obio-credentials-*.json`). Legacy root `budget.sqlite` **removed**. Engine allows `.sqlite` / `.sql` / `.zip` / `.json`.
- **Z-Wave JS UI store (Ops7):** Pi path **`/opt/zwave-js-ui`**. **Not** pulled by wanos-sync — **operator-manual** backup (`rsync`/`scp`) before flash and **operator restore** before `docker compose up`. See [`ops7-operator-checklist.md`](ops7-operator-checklist.md).

Never push Pi-owned YAML/DBs/NVRAM in the same workflow that pulls them. Always `test wanos` before the first `run wanos` on a new machine. First LCD deploy: `test lcd` then `run lcd` (install: `_lcd-agent/helpers/bootstrap/wanos-install-lcd-agent.md`). First WLW deploy: `test wlw` then `run wlw`, then on Pi `sudo bash /home/wannes/be90webserver/helpers/bootstrap/wlw_bootstrap.sh` (creates `/var/lib/wlw` + `/var/log/wlw`). Pi clone→live: `bash ~/wanos/helpers/wlw-sync.sh test|run wanos|wlw`. Product locks: be90webserver `docs/wlw-sync.md`.

---

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `rsync not found` / `--version` silent | Scoop shims + git `usr\bin` on PATH; new shell |
| `safe_read` 4 bytes / `Connection reset` / `0 bytes` `[Receiver]` | MSYS rsync used Windows OpenSSH (common after reboot: System32 `ssh` wins). Sync forces Scoop git `usr\bin\ssh.exe`; `verbose` must show that path |
| `Permission denied (publickey)` | Pubkey in Pi `authorized_keys`; BatchMode test |
| `Host key verification failed` | `ssh-keygen -R 10.32.251.30` then reconnect |
| Mass `deleting wanos_venv/...` | Excludes broken — stop; check config; dry-run only |
| `Unexpected remote arg` | MSYS glob — script uses `--exclude=*`; do not hand-split `*` |
| Local path as remote host | Use `/c/data/...` not `C:/...` (script converts) |
| `codeimport` without path | Path is required |
