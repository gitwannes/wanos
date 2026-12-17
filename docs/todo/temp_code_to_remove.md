# --- file: docs/todo/temp_code_to_remove.md ---
# Temporary / one-shot / unused code inventory

Living list of migrators, TEMP helpers, and candidates for deletion after soak.
**P6** (after **G19**) hunts more entries and keeps this file current.
Do **not** mass-delete without operator confirm (close-out / migrator rules).

| # | Item | Where | Why temp | Status |
|---|---|---|---|---|
| 1 | HomeWizard legacy `device_map` migrator | `integrations/homewizard_map.py` → `maybe_migrate_legacy_device_map` (+ `_strip_device_map_from_config_yaml`, `legacy_map_to_devices`) | One-shot G17 cutover from `config.yaml` `homewizard.device_map` into `config_homewizard.auto.yaml`. Safe to remove after all sites migrated + soak. | **active** (G17 2026-12-17) |
