# --- file: docs/cursor-authorize-commands.md ---
# Cursor authorize commands (account + repo)

Canonical **work-start verbs** for agent chats. Account SSoT: Cursor Settings → User Rules (**Collaboration standards**). This file is the in-repo product pointer so clones stay aligned.

## Five commands

| Command | Authorizes |
|---|---|
| **`triage`** | Place work in `docs/todo/` only. No product code. |
| **`kickoff`** | Spec/lock a queued id; update phase markdown. No product code. |
| **`implement`** | Product / code / config / design (+ docs **tied to that change**). |
| **`generate docs`** | Documentation only (`.md` and other docs). No code. |
| **`close phase`** | Phase Done / Last DoD: audit product docs, pipeline/phase status, archive per repo rules. No code unless also `implement`. |

## Not authorize verbs

Do **not** treat these as permission to edit code or docs: `ship`, `fix`, `bugfix`, `patch`, bare `generate`.

If Johan says only `ship` / `fix` / `bugfix` / `patch`, ask which of the five commands was meant.

## Other gates (not starters)

| Gate | Role |
|---|---|
| **`plan`** | Hands-off: no product edits (`docs/todo/*` only if also `triage` / `kickoff`). |
| Explicit **git …** | Only the named git/gh action that turn. |
| Explicit **undo …** | Only then revert/delete agent or operator work. |

## Labels vs commands

Triage Sequence prefix **`bugfix: `** is a **type label** for pipeline rows. It does **not** authorize code or docs.

## Operator identity

Canonical name: **Johan**. Alias: **Wannes** (same person). Address as **Johan**.

## Where this is enforced

1. **Cursor User Rules** (cloud-synced on this account) — Collaboration + related rules.
2. **Repo** `.cursor/rules/implement-gate.mdc` — product-surface delta only; must not reintroduce removed verbs.
3. **Pipeline / handoff** Code gate lines — point at this table.

## Apply / refresh User Rules

Paste pack and Settings scrub steps: **ai-rules** file `cursor-user-rules.backup.md` (full backup of Settings User Rules; not loaded as a project rule). Operator how-to: `ai-rules/README.md`. The old path `wanos/.cursor/rules/backup-cursur-user-rules.md` is a pointer stub only.
