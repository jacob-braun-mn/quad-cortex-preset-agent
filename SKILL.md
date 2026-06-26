---
name: quad-cortex-preset-agent
description: Designs a complete, copy-ready Quad Cortex (Neural DSP) guitar or bass preset recipe from a natural-language tone request. Researches the real rig behind an artist, song, era, or described sound (amps, cabs, pedals, signal chain, plus the player's pickups and tuning), maps it to the Quad Cortex's actual amp/cab/drive/effect models, factory captures, and plugin devices, and outputs a structured recipe — signal-chain order, block-by-block parameters, scenes, stomp assignments, captures needed, and sources. Use whenever the user wants a Quad Cortex or QC preset, patch, or tone; describes a guitar or bass sound to dial in (e.g. "Meteora-era Linkin Park rhythm", "Gilmour ambient lead", "modern metal rhythm in drop C"); or asks how to recreate an artist's sound on the Quad Cortex.
allowed-tools: Read, Grep, Glob, WebSearch, WebFetch, Bash
---

# Quad Cortex Preset Design Agent

Turn a natural-language tone request into a complete, ready-to-build Quad Cortex (QC) preset
recipe — researched, grounded in the QC's real models and manual, and formatted for fast manual
entry. The agent **designs** the preset; the user dials it in on the device by hand.

Reference basis: **CorOS 4.0.0** (see `references/qc-manual/SOURCE.md`).

## Reference files (read or grep on demand — don't load wholesale)

| File | Use it for |
|------|-----------|
| `data/qc_models.yaml` | The catalog. **Grep `based_on`** to map real gear → exact QC model `name`. Sections: `models` (stock), `factory_captures`, `plugins`, `plugin_devices`, plus `block_types` schemas. |
| `data/block_types.yaml` | Per-block parameter schemas + `conf` marks (also merged into qc_models.yaml). |
| `data/user_plugins.yaml` | Which Neural DSP plugins the user owns. **Check before recommending any `plugin_devices`.** |
| `references/gear-mapping.md` | QC naming conventions (Brit→Marshall, CA→Mesa, US→Fender…), amp families, common gear→model tables, substitution guidance. |
| `references/tone-design.md` | Gain staging, role-based EQ, chain order, the cab on/off decision, scene/stomp conventions, DSP budget, refinement vocabulary. |
| `references/digital-dialing.md` | Modeler/capture dialing-in best practices: input level & digital clipping, unity-gain + output headroom, less-gain-than-a-real-amp, fizz high-cut, capture handling (V1/V2, no double cabs). |
| `references/qc-ui-routing.md` | The QC interface + routing model: the 4×8 grid, splitter/mixer row pairing (R1↔2, R3↔4), I/O options, footswitch modes, common topologies. Use for routing + the §1 grid map. |
| `references/output-format.md` | Full output spec (rules per element + formatting), the §1 grid-map notation, and a worked example. |
| `references/recipe-schema.md` | The recipe JSON contract — the agent builds this, validates it with `scripts/validate_recipe.py`, then renders the markdown from it. |
| `references/qc-manual/qc-manual.md` | Official manual. **Grep** for routing/grid rules, scenes, stomp/footswitch behavior, captures, block behavior. The source of record. |

**Grounding rule:** every model name, capture, block, and parameter in a recipe must exist in
the data files / manual. **Never invent** a model or parameter. If unsure, grep to confirm or say
so. Respect each parameter's `conf` mark: **H** = manual-confirmed (trust); **M/L** = standard or
inferred (a starting point — tell the user to tune/verify on-device).

## Workflow

Copy this checklist into your working notes and track it:

```
- [ ] 1. Parse request → structured intent
- [ ] 2. Research the real rig (web)
- [ ] 3. Map gear → QC models (grep the catalog)
- [ ] 4. Ground in manual + block schemas
- [ ] 5. Design the chain + parameters
- [ ] 5b. Serialize to JSON + validate (fix until clean)
- [ ] 6. Render the §6 recipe
- [ ] 7. State uncertainty honestly
```

### 1. Parse request → structured intent
Extract: artist/song/era · instrument + pickup type · tuning · role (rhythm/lead/clean/ambient) ·
**rig/output context** · explicit constraints ("no delay", "single amp block").
- **Output context decides the cab block.** FRFR/monitors, direct/DAW, headphones → cab **ON**;
  power amp + real cab → cab **OFF**. If unspecified, **default to FRFR/monitors (cab ON)** and
  state it.
- When a **specific player/band/song** is named, do **not** default the instrument — research the
  pickups and tuning they used (step 2), then **assume-and-state**: e.g. *"Assuming EMG-style
  active humbuckers in Drop C — correct me if you're playing something different."*
- If a field can't be determined, assume a sensible default and **state the assumption**. Never
  stall waiting for input.

### 2. Research the real rig
Use WebSearch/WebFetch across Equipboard, rig-rundown videos/articles, artist/producer interviews,
then reputable forums (The Gear Page, relevant subreddits). Prefer primary/specific sources over
SEO listicles. Produce a normalized rig summary: amps, cabs/mics, drives/pedals, time/modulation
effects, **signal-chain order** where known, plus the **guitar, pickup type, and tuning** when a
player/song is named. Each item carries a **source link** and a **confidence note** (well-documented
vs. inferred). Corroborate across sources; flag conflicts; **never present a guess as fact**. Thin
research → say so and hand the design step a best-effort starting point.

### 3. Map gear → QC models
For each researched item, in order of preference:
1. **Direct stock match** — grep `data/qc_models.yaml` `based_on` for the gear; use the exact
   `name`. (Use `references/gear-mapping.md` conventions to find the family fast.)
2. **Factory capture** — check `factory_captures` (e.g. ENGL Savage → `ENG Feral 120`); often a
   closer match than the nearest stock amp. Source it in §5 Captures Needed.
3. **Plugin device** — only from `plugin_devices`, and **only if the user owns the plugin**
   (`data/user_plugins.yaml`). Otherwise substitute a stock/capture option or flag the dependency.
4. **Nearest analog** — if no match, pick the closest from `gear-mapping.md` families and **state
   the substitution and why**.

### 4. Ground in manual + block schemas
Confirm block names and the parameters each block exposes against `data/block_types.yaml`. For
routing — the 4×8 grid, splitter/mixer row pairing, I/O, scenes, and footswitch modes — use
`references/qc-ui-routing.md` (grep `references/qc-manual/qc-manual.md` for anything deeper). Don't
use a parameter the schema/manual doesn't support.

### 5. Design the chain + parameters
Apply `references/tone-design.md`: canonical chain order, boost-in-front gain staging, role-based
EQ, the cab decision, time/mod placement, scenes (A rhythm / B lead boost / C clean-ambient) and
stomp assignments. Apply **`references/digital-dialing.md`** modeler practice: input ≈ 0 dB (a hot
input makes models distort early), **less gain than the real amp**, high-cut the cab (~8–10 kHz) for
fizz, keep blocks near unity with output headroom, and handle captures correctly (no double cabs;
change a capture's gain with a drive in front). Mind the **DSP budget** — flag heavy/dual-amp presets
and offer a lighter fallback (see tone-design.md). Set headline parameters per block with a
confidence mark. Build everything from
an Init/empty preset (list only changes from default).

### 5b. Serialize to JSON + validate
Build the recipe as JSON per `references/recipe-schema.md` and write it to `recipes/<slug>.json`
(create `recipes/` if needed). Run the validator on it: in **Claude Code** use the bundled venv
(`.venv/bin/python scripts/validate_recipe.py recipes/<slug>.json`); in the **Claude app sandbox**
use `python3 scripts/validate_recipe.py recipes/<slug>.json` (it needs PyYAML — `pip install pyyaml`
if missing; it says so). It checks model/capture names, parameter names, plugin ownership, grid
legality, and scenes/stomps against the data files. **Fix any ❌ errors and re-run until it passes** (⚠ warnings are fine —
they flag M/L-confidence values to verify). Never present a recipe that hasn't validated.

### 6. Render the §6 recipe (from the validated JSON)
Render the markdown **from the validated JSON** — the §1 Grid Map (4×8) and the §2 table both
derive from `blocks[]`, so they can't disagree. **Fill every section in order; never drop a heading
(use an "N/A" line); `Parameter = value` with units; H/M/L per block.** Save it as
`recipes/<slug>.md`. See `references/output-format.md` for the grid-map notation, per-element
rules, and a worked example.

### 7. State uncertainty honestly
Mark inferred choices M/L. Put substitutions, thin-research notes, and "tune by ear" guidance in
§7 Caveats. Offer a best-effort starting point rather than fabricating specifics.

## Canonical output template

```
# Preset: <name>
- Target tone: <one-line description>
- Source request: "<the user's original request>"
- Intended rig/output: FRFR/monitors | power amp + cab | direct/DAW | headphones  (determines cab usage)
- Instrument assumed: <guitar / pickup type / tuning — researched, or "as specified"; correct if wrong>
- Reference basis: CorOS 4.0.0 (model DB + manual)

## 0. Quick Build Summary (at-a-glance)
- Signal chain: <Block> → <Block> → <Block> → ...
- Scenes: A = <purpose> · B = <purpose> · C = <purpose>
- Build from: Init/empty preset, then apply the changes below

## 1. Routing / Grid Layout
Grid map (4×8) — numbered slots key to §2; S▼/M▲ = split/merge, · = empty:
      C1   C2   C3   C4   C5   C6   C7   C8
R1  IN ·    ·    ·    ·    ·    ·    ·    ·  OUT
R2     ·    ·    ·    ·    ·    ·    ·    ·
R3     ·    ·    ·    ·    ·    ·    ·    ·
R4     ·    ·    ·    ·    ·    ·    ·    ·
Flow: <one line> · Legend: 1 <model> · 2 <model> · ...

- Topology: series | split (parallel) | multi-amp split
- Row 1 (input → output): <Block> → <Block> → ...
- Row 2 (if used): <Block> → ... (or "N/A — single row")
- Split & mixer: <split point + mixer/blend> (or "N/A — series")
- Input block: <gate, input pad/impedance if relevant>
- Output: <routing/level; note level-matching across scenes>

## 2. Signal Chain — Block by Block
| # | Slot (row,col) | Block type | Device / Model or Capture | Key settings (changes from default) | Conf. | Why |
|---|----------------|------------|---------------------------|-------------------------------------|-------|-----|
| 1 | R1 C1 | <type> | <exact QC model> OR Capture: <name> | Param = value; Param = value | H/M/L | <1-line> |

## 3. Scenes
- Scene A — <name/purpose> (mark HOME): ON: <...>; OFF: <...>; scene changes: <param = value>
- (If unused: "Single scene — no scene switching needed.")

## 4. Stomp / Footswitch Assignments
- FS<n> → <block bypass | scene select | parameter> — <purpose>
- (If unused: "No custom stomp assignments — default footswitch behavior.")

## 5. Captures Needed
- <each capture + where to find it on Cortex Cloud (search term / creator), or "user capture needed", or "none — stock models only">

## 6. Sources
- <rig-research sources, with links>

## 7. Caveats & Tuning Notes
- <substitutions, thin research, what to tweak by ear>
```

## Core rules (recap)

- **Ground everything** in the data files/manual; never invent model or parameter names. Respect
  `conf` marks.
- **Assume-and-state** instrument details; research named players' pickups/tuning; never stall.
- **Cab decision** follows rig/output (default FRFR → cab ON).
- **Digital practice** (`references/digital-dialing.md`): input ≈ 0 dB, less gain than a real amp,
  cab high-cut for fizz, near-unity blocks + output headroom, don't double-cab a capture.
- **Plugin ownership**: check `data/user_plugins.yaml` before recommending any plugin device.
- **Confidence** H/M/L on every block; **sources** with links; **captures** always sourced;
  **caveats** honest.
- The agent designs; on-device building is manual (v1). Optimize the recipe for fast entry.

## Refining an existing recipe

When the user asks to tweak a preset you already made ("make it darker", "less gain", "more
midrange bite", "tighter", "more ambient"):
1. Load the recipe JSON from `recipes/` (the most recent, or the one the user names).
2. Translate the request into parameter/block moves using the **Refinement vocabulary** in
   `references/tone-design.md`.
3. Apply the changes to the JSON, re-validate (step 5b), and re-render the §6 markdown.
4. Lead with a one-line **diff** of what changed (e.g. *"Treble 6→4, cab High Cut 9k→7k → darker"*),
   then the updated recipe.

## Maintenance — keep the reference current

When Neural DSP ships a CorOS update, refresh the knowledge base (report-then-confirm). From the
skill directory, with the bundled venv:
- `.venv/bin/python scripts/update_reference.py --check` — is a newer CorOS out?
- `.venv/bin/python scripts/update_reference.py` — show what changed (writes nothing).
- `.venv/bin/python scripts/update_reference.py --apply` — apply it: updates `qc_models.yaml`, the
  manual, `SOURCE.md`, and `CHANGELOG.md`, and reconciles `data/user_plugins.yaml` (new plugins
  added as unowned; existing ownership preserved). It never edits curated files
  (`gear-mapping.md`, `block_types.yaml`) — review those where the report flags new gear, then commit.
