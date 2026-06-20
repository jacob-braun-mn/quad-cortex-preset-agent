# Changelog — QC Preset Agent reference data

Notable changes to the reference assets (model DB, manual, mappings). The Phase 2
reference-update tool appends entries here whenever a new CorOS release is ingested.

## 2026-06-19 — Phase 0 seed (CorOS 4.0.0)

- **Model DB** (`data/qc_models.yaml`) seeded from the official device list:
  - 310 stock models across 19 categories (83 guitar amps, 62 guitar cabs, 24 overdrives,
    23 modulation, 17 reverb, 14 compressor, 13 bass amps, …).
  - 164 factory captures (Neural Capture V1: 123, V2: 41).
  - 7 QC-compatible Neural DSP plugins → 73 plugin devices.
  - Parameter schemas for 12 block types (`data/block_types.yaml`).
- **Manual** extracted verbatim to `references/qc-manual/qc-manual.md` (CorOS 4.0.0,
  12 chapters / 64 sections) with provenance in `SOURCE.md`.
- **Gear mapping** seeded (`references/gear-mapping.md`): QC naming conventions, amp
  families, common amp/drive → model tables, substitution guidance.
- **User plugin tracking** added (`data/user_plugins.yaml`) — record of which
  QC-compatible plugins the user owns, so the agent only recommends devices they can load.
- Ingestion scripts: `scripts/seed_models.py`, `scripts/seed_manual.py`.
