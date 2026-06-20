# Quad Cortex Preset Design Agent — Project Brief

**Status:** Initial scope & technical framework
**Target dev environment:** Claude Code on macOS (MacBook)
**Author:** Project brief prepared in Claude chat, handed off to Claude Code

---

## 1. Overview

The goal is an agent that turns a natural-language tone request into a complete, ready-to-build Quad Cortex (QC) preset recipe.

A user describes a sound — for example *"Meteora-era Linkin Park rhythm guitar"* or *"Gilmour-style ambient lead"* — and the agent:

1. Researches the gear and signal chain behind that tone.
2. Maps that gear to the models actually available on the Quad Cortex (amps, cabs, drives, modulation, delay, reverb, etc.).
3. Outputs a structured, human-readable preset recipe: signal-chain order, block-by-block model selection, parameter values, and the reasoning behind each choice.

The agent designs the preset. Building it on the device is a separate, harder problem (see §7) and is **out of scope for v1**.

---

## 2. Background & Key Constraints (read before designing the build step)

We already researched the "automatically build the preset on the device" question in depth. Three avenues were investigated and the results should be treated as settled so we don't re-litigate them:

- **No standalone preset file format.** Neural DSP has deliberately not shipped a portable preset file for the QC. Sharing happens through Cortex Cloud accounts, not files on disk. There is no `.qcpreset` artifact the agent can write and import.
- **The format is encrypted and undocumented.** The most serious community reverse-engineering effort (OpenCortex) got deep — network root access, decrypting capture files, adding/removing presets remotely — but they have chosen not to publish the preset encoding to avoid infringing Neural DSP's IP. Their method also requires opening the unit and swapping the SD-card shadow file, may void the warranty, and was last validated pre-CorOS 3, so it may not work on current firmware.
- **MIDI is not a construction surface.** MIDI on the QC handles real-time control and preset/scene switching, not building a preset from scratch or selecting which amp model lives in a block. It cannot author presets.

**Conclusion:** there is no clean programmatic path to *write* a preset to the device. GUI automation of Cortex Control is the only theoretical build route, and it is fiddly and unreliable. Therefore v1 produces a recipe the user enters manually, and automated building is deferred (§7).

The **research + design layer**, by contrast, is fully viable today and is where essentially all of the value lives. This is the core product.

---

## 3. Scope

### In scope (v1)
- Accept a natural-language tone request, including rig/output context and instrument details.
- Look up the real rig behind the tone (Equipboard, rig rundowns, interviews, forums) for inspiration and accuracy.
- Map researched gear to QC-available models using a maintained knowledge base.
- Produce a complete, consistently formatted preset recipe optimized for fast on-device entry.
- Provide a user-invoked command to refresh the agent's CorOS/Cortex Control references.
- Run on the MacBook via Claude Code / the Claude app.

### Out of scope (v1)
- Writing presets directly to the device or to a file.
- GUI automation of Cortex Control.
- Real-time MIDI control.
- A graphical UI (text/markdown output is sufficient for v1).

### Stretch / later phases
- Cortex Control GUI automation as an experimental "build" step (§7).
- A preset-recipe library / history.
- Refinement loop ("make it darker," "less gain," "more midrange bite") that edits an existing recipe.

---

## 4. Functional Requirements

1. **Tone-request intake.** Parse a free-text request into a structured intent: artist/song/era, instrument and pickups, tuning, role (rhythm/lead/clean/ambient), intended rig/output context (FRFR or studio monitors, real power amp + cab, direct/DAW, or headphones — this determines whether a cab block belongs in the chain), and any explicit constraints (e.g., "no delay," "single amp block"). When the user names a specific player, band, or song, the agent does **not** fall back to a generic default for instrument details — it researches the pickups and tuning used in that scenario (see §4.2), then assumes-and-states them ("Assuming EMG-style active humbuckers in Drop C — correct me if you're playing something different") so the user can override. When a field genuinely can't be determined, it assumes a sensible default and states the assumption rather than stalling.
2. **Rig research.** Look up the real rig behind the tone using the rig-research module (§5.4) across Equipboard, rig-rundown videos/articles, artist and producer interviews, and gear forums. Gather amps, cabs, pedals, signal-chain order, and — when a specific player/band/song is named — the guitar, pickup type, and tuning used for that scenario. Keep source links for traceability and inspiration.
3. **Manual grounding.** Consult the official Quad Cortex owner's manual as the authoritative source for block parameters, signal routing rules, scene/stomp behavior, and capture handling. The agent uses it to verify that recommended parameters and routing are real and named correctly, rather than relying on memory or unofficial sources.
4. **Model mapping.** Cross-reference researched gear against the QC model knowledge base (§5.3) and select the closest available QC blocks. Where there is no direct match, choose the nearest analog and explain the substitution.
5. **Preset design.** Produce a full signal chain in order, with a block-by-block parameter recipe and a short rationale per block.
6. **Output.** Emit a clean, copy-ready recipe in the consistent format defined in §6 (markdown for humans; optionally a parallel structured JSON for future tooling). Include the source list and any caveats.
7. **Graceful uncertainty.** When research is thin or conflicting, say so and offer a best-effort starting point rather than fabricating specifics.
8. **Reference maintenance (user-invoked).** Provide a command the user can run to check for the latest CorOS and Cortex Control versions, fetch the current official documentation, and update the agent's reference files (model DB, manual, version stamps). See §5.5.

---

## 5. Technical Framework

### 5.1 Recommended architecture: build it as a Claude Skill

Because the end product should be usable from Claude on the MacBook (and stay in sync to other desktop logins), the cleanest target is a **Claude Skill** developed in Claude Code, rather than a standalone app. Skills sync automatically between Claude Web and Desktop, so a skill authored on the MacBook is available wherever you're signed in on desktop. (Note the current gaps: skills are not yet in the mobile app, and must be uploaded separately to the API / Claude Code as runtime environments. A companion Project can cover phone access for the conversational front end.)

A skill also keeps the QC knowledge base bundled *with* the agent's instructions, which is exactly the coupling this project needs.

**Alternative architecture (note, don't default to it):** a standalone Python agent that calls the Anthropic API directly, with its own search integration. More control and easier to schedule/automate, but it loses the in-Claude, cross-device convenience and you maintain the orchestration yourself. Reasonable if the skill format proves too constraining.

### 5.2 Skill package structure (proposed)

```
quad-cortex-preset-agent/
├── SKILL.md                 # Agent instructions + design methodology
├── data/
│   └── qc_models.yaml       # The QC model knowledge base (core asset)
├── references/
│   ├── tone-design.md       # Heuristics: gain staging, EQ, role-based defaults
│   ├── gear-mapping.md      # Notes on mapping real gear → QC models
│   └── qc-manual/           # Official QC owner's manual (authoritative reference)
│       ├── qc-manual.md     # Text-extracted, searchable manual
│       └── SOURCE.md        # Manual version/CorOS it covers + where it came from
└── scripts/                 # Optional Python helpers the skill can invoke
    ├── rig_research.py      # Look up real rigs (Equipboard, rundowns, interviews, forums)
    ├── manual_lookup.py     # Search/retrieve relevant manual sections on demand
    ├── update_reference.py  # User-run: check CorOS/Cortex Control versions, refresh docs + model DB
    └── validate_recipe.py   # Sanity-check a generated recipe against the model DB + manual
```

Use the built-in `skill-creator` skill in Claude Code to scaffold and iterate on this — it handles the SKILL.md frontmatter, packaging, and description tuning (the description is what makes the skill auto-trigger reliably).

### 5.3 The QC model knowledge base (the critical asset)

The agent is only as good as its map of what the Quad Cortex actually offers. This is the single most important thing to get right and to keep current.

- Maintain a structured file (`data/qc_models.yaml`) enumerating the QC's amp models, cab/IR options, drive/distortion blocks, modulation, delay, reverb, and utility blocks — each with the parameters that block exposes and, where known, the real-world gear it emulates.
- This list changes with CorOS updates, so treat it as a living file with a recorded "as-of CorOS version."
- The mapping notes (`references/gear-mapping.md`) translate common real gear into QC equivalents (e.g., a Mesa Rectifier → the QC's corresponding high-gain amp model), so the agent doesn't have to re-derive obvious mappings every run.

**Manual as the authoritative grounding source.** Bundle the official Quad Cortex owner's manual into the skill (`references/qc-manual/`) and treat it as ground truth. The model knowledge base is the agent's quick map; the manual is the source of record behind it. The agent should consult the manual to confirm exact block names, the parameters each block exposes, valid routing/grid rules, and how scenes and stomp assignments behave — never inventing a parameter or block name that the manual doesn't support. Extract the manual to searchable text/markdown so a helper (`scripts/manual_lookup.py`) can pull the relevant section on demand, and record which CorOS version the manual covers in `SOURCE.md` so it can be refreshed alongside the model DB. This could also be split into its own dedicated skill if you'd rather keep manual lookups reusable across other QC projects; bundled is simpler for v1.

**Day-1 task:** seed `qc_models.yaml` from the current CorOS model list, and ingest the matching version of the official manual. Even a partial, accurate version is more valuable than a complete but stale one.

### 5.4 Rig-research module

The "inspiration" half of the product. A dedicated capability (`scripts/rig_research.py` plus methodology in `references/`) that looks up the real-world rig behind a requested tone and returns a structured summary the design step can consume.

- **Sources, in rough priority:** Equipboard (gear-per-artist database), rig-rundown videos and write-ups, artist/producer interviews, then reputable gear forums and communities (e.g., The Gear Page, relevant subreddits). Prefer primary or specific sources over SEO listicles.
- **Output:** a normalized rig summary — amps, cabs/mics, drives and pedals, time/modulation effects, and signal-chain order where known — plus, when a specific player/band/song is named, the guitar, pickup type (e.g., active vs. passive humbuckers, single-coils), and tuning for that scenario. Each item carries a source link and a confidence note (well-documented vs. inferred).
- **Behavior:** corroborate across sources where possible, flag conflicts, and never present a guessed rig as fact. For instrument details, the agent assumes-and-states the researched pickups/tuning and explicitly invites correction, since these strongly shape gain and EQ choices downstream. Thin research is surfaced honestly and handed to the design step as a best-effort starting point.

### 5.5 Reference-update tool (user-invoked)

A maintenance command the user runs on demand to keep the agent current as Neural DSP ships updates.

- **What it does:** checks the latest CorOS firmware and Cortex Control versions, locates the current official documentation (manual / release notes), and updates the agent's files — `data/qc_models.yaml` (new or changed models and parameters), `references/qc-manual/` (refreshed manual plus the `SOURCE.md` version stamp), and a changelog.
- **How it behaves:** report-then-confirm. It shows what changed (e.g., "CorOS X.Y adds N amp models, renames parameter Z") and what it proposes to update, then applies changes on confirmation rather than silently overwriting curated notes. Keep a short `CHANGELOG.md` of reference updates.
- **Why it matters:** the model DB and manual are the agent's ground truth, so this is the mechanism that prevents slow drift into stale, inaccurate recommendations. Run it whenever a CorOS update lands.

### 5.6 Tech stack

- **Language:** Python 3.11+ for any helper scripts (best fit for agent tooling and macOS automation later). No heavy framework needed for v1.
- **Reasoning:** Claude itself (the skill runs in-Claude). For the standalone alternative, the Anthropic Python SDK.
- **Research/search:** a search API for controllable, scriptable results. A Tavily key (free tier) is already available from a previous project and pairs well with this; the in-Claude web tools are also an option during interactive runs.
- **Data format:** YAML for the human-maintained model DB; JSON for machine-readable recipe output.
- **Environment:** developed and run on macOS via Claude Code.

### 5.7 Development phases

- **Phase 0 — Knowledge base.** Build `qc_models.yaml` for the current CorOS version and ingest the matching official manual into `references/qc-manual/`. Establishes the foundation everything else depends on.
- **Phase 1 — Design pipeline.** SKILL.md + tone-intake + rig research + manual grounding + mapping + recipe output. End-to-end "request in, recipe out." This is the MVP and the bulk of the value.
- **Phase 2 — Quality & maintenance.** Recipe validation against the model DB and manual, the user-invoked reference-update tool, refinement commands ("darker," "less gain"), and source-citation polish.
- **Phase 3 (experimental) — Build automation.** Attempt Cortex Control GUI automation on macOS (§7), fully aware of its fragility. Optional and decoupled from the rest.

---

## 6. Output Format Specification

Every preset recipe the agent produces must follow this exact structure, in this order, so output is predictable and fast to enter on the device. The agent fills every section; if a section doesn't apply (e.g., no parallel routing, no stomp assignments), it states that explicitly rather than omitting the heading.

### 6.1 Required sections (canonical template)

```
# Preset: <preset name>
- Target tone: <one-line description of the sound>
- Source request: "<the user's original request>"
- Intended rig/output: FRFR/monitors | power amp + cab | direct/DAW | headphones  (determines cab usage)
- Instrument assumed: <guitar / pickup type / tuning — researched from the named player/song, or "as specified"; correct if wrong>
- Reference basis: CorOS <version> (model DB + manual)

## 0. Quick Build Summary (at-a-glance)
- Signal chain: <Block> → <Block> → <Block> → ...        (one line, in order)
- Scenes: A = <purpose> · B = <purpose> · C = <purpose>
- Build from: Init/empty preset, then apply the changes below
(This is the speed path — everything beneath it is the detail.)

## 1. Routing / Grid Layout
- Topology: series | split (parallel) | multi-amp split
- Row 1 (input → output): <Block> → <Block> → <Block> ...
- Row 2 (if used): <Block> → <Block> ...
- Split & mixer: <where the signal splits, and mixer/blend settings> (or "N/A — series")
- Input block: <gate, input pad/impedance if relevant>
- Output: <output routing and level; note level-matching across scenes>

## 2. Signal Chain — Block by Block
| # | Slot (row,col) | Block type | Device / Model or Capture | Key settings (changes from default) | Conf. | Why |
|---|----------------|------------|---------------------------|-------------------------------------|-------|-----|
| 1 | R1 C1 | <type> | <exact QC model name> OR Capture: <name> | Param = value; Param = value | H/M/L | <1-line rationale> |
| 2 | ... | ... | ... | ... | ... | ... |

## 3. Scenes
- Scene A — <name/purpose>: blocks ON: <...>; blocks OFF: <...>; scene-level changes: <param = value>
- Scene B — <name/purpose>: ...
- (Mark the default/home scene.)
(If scenes aren't used: "Single scene — no scene switching needed.")

## 4. Stomp / Footswitch Assignments
- FS <n> → <block bypass | scene select | parameter> — <purpose>
- ...
(If not used: "No custom stomp assignments — default footswitch behavior.")

## 5. Captures Needed
- <each capture the recipe relies on + where to find it on Cortex Cloud (search term / creator), or "user capture needed", or "none — stock models only">

## 6. Sources
- <rig-research sources, with links>

## 7. Caveats & Tuning Notes
- <substitutions made, where research was thin, what to tweak by ear>
```

### 6.2 Rules for each required element

- **Routing information.** Always state the topology and the explicit left-to-right block order per row. If the signal splits into parallel paths (e.g., two amps, or a wet/dry path), name the split point and the mixer/blend settings. Make the path unambiguous enough to recreate on the grid without guessing.
- **Specific device names.** Name the exact QC model as it appears in the device (amp model, cab model/IR). When a capture is the right call instead of a stock model, label it clearly as `Capture:` and list its sourcing in the Captures Needed section. Never use a generic descriptor where a real model or capture name exists.
- **Key settings per block.** For every amp, cab, and effect block, list the parameters to change from default and the notable values, as `Parameter = value` pairs. Don't dump every parameter — focus on what defines the tone — but always include the headline controls for that block type (e.g., amp gain/EQ/master; cab mic/position; drive level/tone; delay time/feedback/mix; reverb decay/mix). Parameter names must match the manual.
- **Scenes and stomp assignments.** Recommend a scene layout when the tone benefits from it (e.g., Scene A rhythm, Scene B lead boost, Scene C ambient) and say what changes between scenes. Recommend stomp footswitch assignments for blocks the player will want to toggle live (boost, delay, reverb, gate). If neither is needed, say so explicitly.
- **Build from a known starting point.** Assume the user begins from an Init/empty preset and list only changes from default, so untouched parameters are unambiguous and entry is fast. The Quick Build Summary (§0 of the template) exists so the user can lay down the whole chain first, then fill in details.
- **Capture sourcing.** Whenever a capture is recommended, tell the user how to obtain it: a Cortex Cloud search term or creator name, the Neural Capture Library entry, or "user capture needed" if it must be made from real gear. Collect these in the Captures Needed section so nothing is a dead end at build time.
- **Confidence marking.** Mark each block H/M/L for how well-supported the choice is (documented in research vs. inferred/best-guess), so the user knows where to trust the recipe and where to experiment by ear.

### 6.3 Formatting conventions (keep every writeup identical)

Consistency is a feature here — the faster the format becomes muscle memory, the faster on-device entry gets.

- Fixed section order, every time; never drop a heading — use the "N/A" line instead.
- Parameters as `Name = value`, with units where the device shows them (Hz, ms, dB, %); use the device's own control labels.
- On/off as `ON` / `OFF` (or `bypassed`); use a single value unless a range is genuinely needed.
- Blocks listed in signal-flow order; slots written as `R<row> C<column>`.
- Scenes labeled A–H; footswitches written as `FS<n>`.
- Keep each block's rationale to one line; put any longer discussion in Caveats.

### 6.4 Optional machine-readable companion

When JSON output is enabled (see §8 open questions / Day-1 decision), emit a parallel `.json` mirroring the same fields (routing, blocks with model/capture + parameters, scenes, stomp map). This sets up later validation (`scripts/validate_recipe.py`) and any future build automation without changing the human-facing markdown.

---

## 7. The Build Step — honest assessment

Given §2, there is no file or MIDI path to author presets. The only remaining route to *automatically* build a designed preset is GUI automation of Cortex Control on the Mac — screenshotting the editor and driving mouse/keyboard.

This is genuinely hard: Cortex Control is knob-, drag-, and dropdown-heavy, which is exactly the kind of UI that screen-driving handles poorly. Expect brittleness. Possible tooling if pursued in Phase 3: macOS automation via `pyautogui` / `cliclick` / the Accessibility API, or a computer-use agent loop. Treat it as a research spike, not a committed feature.

**v1 reality:** the agent outputs the recipe; the user dials it in on the device by hand. This is the pragmatic and reliable answer, and the recipe format should be optimized for fast manual entry (signal chain top-to-bottom, one block per section, parameters as clear name/value pairs).

---

## 8. Open Questions / Decisions for Day 1

1. **CorOS version** to target for the initial model knowledge base and manual?
2. **Official manual source** — which manual version/PDF to ingest, and bundle it inside the skill vs. split it into its own reusable manual-lookup skill?
3. **Output format** — adopt the §6 template as-is, or adjust any section before it's locked in? Markdown-only for v1, or markdown + parallel JSON from the start?
4. **Search backend** — reuse the existing Tavily key, or rely on in-Claude web tools during interactive runs?
5. **Refinement scope** — is the iterative "tweak this preset" loop a v1 expectation or a Phase 2 item?
6. **Skill vs standalone** — confirm the Claude Skill architecture (recommended) before scaffolding.
7. **Default rig/output context** — when the user doesn't specify, what should the agent assume (FRFR/monitors with cab vs. power amp + real cab with no cab block)? This single assumption changes the whole chain.
8. **Update cadence** — is the reference-update tool purely on-demand, or should it also prompt you when it detects a new CorOS release?

---

## 9. Getting Started (suggested first session in Claude Code)

1. Initialize the repo with the structure in §5.2.
2. Use `skill-creator` to scaffold `SKILL.md` with a precise, trigger-friendly description.
3. Seed `data/qc_models.yaml` with the current CorOS amp/cab/drive/effect models (start with the blocks you use most).
4. Ingest the matching official manual into `references/qc-manual/` (extract to searchable text) and record its version in `SOURCE.md`.
5. Bake the §6 output format into `SKILL.md` so every recipe comes out in the same structure.
6. Draft the design methodology in `references/tone-design.md` (gain staging, role-based EQ defaults, signal-chain conventions).
7. Wire a minimal rig-research helper (`rig_research.py`) and run one end-to-end request to validate the pipeline shape and output format before expanding the model DB.
