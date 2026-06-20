---
name: quad-cortex-preset-agent
description: "WIP (authored in Phase 1). Designs Quad Cortex (QC) guitar/bass preset recipes from a natural-language tone request — researches the real rig behind a tone, maps it to QC models, and outputs a structured, copy-ready preset recipe. Phase 0 seeds the knowledge base only."
---

# Quad Cortex Preset Design Agent

> **Status: Phase 0 stub.** This file is a placeholder. The agent's design methodology,
> tone-intake flow, and the canonical output format are authored in **Phase 1**.
> Phase 0 establishes the reference assets the agent stands on:

## Knowledge base (seeded in Phase 0, CorOS 4.0.0)

- `data/qc_models.yaml` — QC model catalog (every stock amp/cab/drive/effect → the real
  gear it emulates, CorOS-stamped) plus parameter schemas for the core block types.
- `references/qc-manual/qc-manual.md` — verbatim official QC owner's manual (ground truth
  for block names, parameters, routing, scenes/stomp, captures). See `SOURCE.md` for version.
- `references/gear-mapping.md` — real-world gear → QC model mapping notes and substitutions.

## Build/refresh tooling

- `scripts/seed_models.py` — regenerates `data/qc_models.yaml` from the official device list.
- `scripts/seed_manual.py` — re-extracts the manual to markdown.
- (Phase 2 will generalize these into a user-invoked reference-update command.)
