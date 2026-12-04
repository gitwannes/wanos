# --- file: docs/cursor-user-rules-apply.md ---
# Apply Cursor User Rules (five-command gate)

Account User Rules sync with the Cursor login. Repo docs alone do **not** replace Settings.

## Locked commands

See [`cursor-authorize-commands.md`](cursor-authorize-commands.md).

## Paste pack (full rule bodies)

Canonical Settings backup + **APPLY IN SETTINGS** checklist:

- **wanos** [`.cursor/rules/backup-cursur-user-rules.md`](https://github.com/gitwannes/wanos/blob/main/.cursor/rules/backup-cursur-user-rules.md)

That file is a **backup** (`.md`, not loaded as a project rule). After you paste into Settings → Rules, keep the backup file in sync on the next `generate docs` that touches User Rules.

## Minimal operator checklist

1. Delete Untitled Johan duplicates (`19065139`, `19050942`).
2. Replace **Identity** + **Collaboration standards** bodies from the backup.
3. Rename/replace **Phase / ship docs close-out** → **Phase close-out (`close phase`)**.
4. Scrub `patch` / soft `ship` authorize wording in Live trees, Git, WLW UI, Phase kickoff, Documentation as-is, Triage (label note).
5. Confirm Settings has **no** authorize verb left except: `triage`, `kickoff`, `implement`, `generate docs`, `close phase`.

## Repos updated for this gate (project rules + pointers)

| Repo | Notes |
|---|---|
| **be90webserver** | `implement-gate.mdc`, phase-archive, pipeline/handoff/phase Code gates |
| **wanos** | Same + User Rules backup |
| **wanos-pcb** | `implement-gate.mdc`, phase-archive, authorize-commands doc |
| **homepower_dashboard** | `implement-gate.mdc`, pipeline / phaseA pointers |
| **hofmans.be** | `implement-gate.mdc`, phase-archive, `docs/pipeline.md` Code gate (docs pass under explicit operator exception; be90 still treats the live site as read-only reference for product work) |
