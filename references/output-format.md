# Output format — the canonical preset recipe (full spec)

The agent emits **every** recipe in this exact structure. SKILL.md carries the condensed
template; this file is the authoritative spec (rules per element + formatting conventions) plus
a fully worked example. Consistency is a feature: the format becomes muscle memory for fast
on-device entry.

**Built from validated JSON (§6.4).** Each recipe is first constructed as a JSON object
(`references/recipe-schema.md`), checked by `scripts/validate_recipe.py` (model/param names exist,
plugin ownership, grid legality, scenes/stomps), and the markdown below is rendered *from* that
validated JSON — so the §1 grid map and §2 table can't drift apart, and no unverified model or
parameter reaches the user.

## Contents
- Canonical template (section order)
- Rules for each element
- Formatting conventions
- Worked example

---

## Canonical template (fill every section, in this order)

```
# Preset: <name>
- Target tone: <one-line description>
- Source request: "<the user's original request>"
- Intended rig/output: FRFR/monitors | power amp + cab | direct/DAW | headphones  (determines cab usage)
- Instrument assumed: <guitar / pickup type / tuning — researched from the player/song, or "as specified"; correct if wrong>
- Reference basis: CorOS 4.0.0 (model DB + manual)

## 0. Quick Build Summary (at-a-glance)
- Signal chain: <Block> → <Block> → <Block> → ...
- Scenes: A = <purpose> · B = <purpose> · C = <purpose>
- Build from: Init/empty preset, then apply the changes below

## 1. Routing / Grid Layout
Grid map (4×8) — numbered slots key to the §2 table; S▼/M▲ = split/merge, · = empty:
      C1   C2   C3   C4   C5   C6   C7   C8
R1  IN ·    ·    ·    ·    ·    ·    ·    ·  OUT
R2     ·    ·    ·    ·    ·    ·    ·    ·
R3     ·    ·    ·    ·    ·    ·    ·    ·
R4     ·    ·    ·    ·    ·    ·    ·    ·
Flow: <one line> · Legend: 1 <model> · 2 <model> · ...

- Topology: series | split (parallel) | multi-amp split
- Row 1 (input → output): <Block> → <Block> → ...
- Row 2 (if used): <Block> → ... (or "N/A — single row")
- Split & mixer: <where it splits + mixer/blend settings> (or "N/A — series")
- Input block: <gate, input pad/impedance if relevant>
- Output: <output routing/level; note level-matching across scenes>

## 2. Signal Chain — Block by Block
| # | Slot (row,col) | Block type | Device / Model or Capture | Key settings (changes from default) | Conf. | Why |
|---|----------------|------------|---------------------------|-------------------------------------|-------|-----|
| 1 | R1 C1 | <type> | <exact QC model> OR Capture: <name> | Param = value; Param = value | H/M/L | <1-line> |

## 3. Scenes
- Scene A — <name/purpose>: ON: <...>; OFF: <...>; scene changes: <param = value>   (mark the home scene)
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

## Rules for each element

- **Routing.** Always state topology + explicit left-to-right order per row. On a split, name
  the split point and mixer/blend. Make it recreatable on the grid without guessing.
- **Device names.** Use the **exact** QC model name as it appears on-device (verified against
  `data/qc_models.yaml`). For a capture, label it `Capture:` and source it in §5. Never use a
  generic descriptor where a real model/capture name exists.
- **Key settings.** List only changes from default as `Parameter = value`. Focus on what defines
  the tone, but always include the headline controls for the block type (amp gain/EQ/master; cab
  mic/distance/cuts; drive gain/tone/level; delay time/feedback/mix; reverb decay/mix). Parameter
  names must match `data/block_types.yaml` / the manual.
- **Scenes & stomps.** Recommend scenes when the tone benefits (A rhythm, B lead boost, C
  clean/ambient) and say what changes. Recommend stomp toggles for what the player toggles live
  (boost, delay, reverb, gate). If neither helps, say so explicitly.
- **Build from Init.** Assume an empty preset; list only changes from default.
- **Captures.** Always say how to obtain any capture (Cortex Cloud search term / creator, or
  "user capture needed"). Nothing should be a dead end at build time.
- **Confidence.** Mark each block H/M/L (documented in research / from manual = higher; inferred
  or `conf: L` params = lower) so the user knows where to trust vs. experiment.

## Formatting conventions

- Fixed section order, every time; never drop a heading — use an "N/A" line.
- Parameters as `Name = value`, units where the device shows them (Hz, ms, dB, %); device labels.
- On/off as `ON` / `OFF` (or `bypassed`); single value unless a range is genuinely needed.
- Blocks in signal-flow order; slots as `R<row> C<column>`; scenes A–H; footswitches `FS<n>`.
- One-line rationale per block; longer discussion goes in §7 Caveats.

## Grid-map notation (§1)

A small ASCII picture of the QC's **4 rows × 8 slots** so the layout reads at a glance. Rules:

- One row per QC row (`R1`–`R4`), eight columns (`C1`–`C8`). `IN` at the left of R1, `OUT` at the
  right of the active output row.
- Each occupied slot shows the **block's number from the §2 table** (not its name — names are too
  wide and overflow). Empty slots are `·`.
- Parallel paths: put the splitter as **`S▼`** (sends to the row below) and the mixer as **`M▲`**
  (merges back up); Path B blocks sit on the row directly beneath Path A. Series chains use only R1.
- Add a one-line **`Flow:`** description and a **`Legend:`** mapping each number to its model.
- The grid map is a quick visual; the bullet routing below it (and §2) remains authoritative for
  crossover/stereo/multi-split details the picture can't fully convey.

Parallel (dual-amp) example of the notation:
```
      C1   C2   C3   C4   C5   C6   C7   C8
R1  IN 1    2    S▼   3    4    M▲   7    ·  OUT
R2     ·    ·    ·    5    6    ·    ·    ·
R3     ·    ·    ·    ·    ·    ·    ·    ·
R4     ·    ·    ·    ·    ·    ·    ·    ·
Flow: IN→R1 L→R; S(R1C3) splits to R2; M(R1C6) merges R2 back → OUT
Legend: 1 Gate · 2 boost · 3 Amp A · 4 Cab A · 5 Amp B · 6 Cab B · 7 EQ
```

---

## Worked example

> Illustrative target. Model names are real catalog entries; parameter values are starting
> points (M confidence) to tune by ear.

```
# Preset: Modern Recto Rhythm
- Target tone: Tight, saturated modern high-gain rhythm with a scooped low-mid chug
- Source request: "modern metal rhythm tone, drop C, going into my interface"
- Intended rig/output: direct/DAW (cab ON — mic'd-amp voicing)
- Instrument assumed: humbucker-equipped (active-style) guitar, Drop C — correct if wrong
- Reference basis: CorOS 4.0.0 (model DB + manual)

## 0. Quick Build Summary (at-a-glance)
- Signal chain: Simple Gate → Green 808 → CA Duo Ch3 Modern → 212 CA Recto V30 ’98 → Parametric-8
- Scenes: A = Rhythm · B = Lead boost · C = N/A
- Build from: Init/empty preset, then apply the changes below

## 1. Routing / Grid Layout
      C1   C2   C3   C4   C5   C6   C7   C8
R1  IN 1    2    3    4    5    ·    ·    ·  OUT
R2     ·    ·    ·    ·    ·    ·    ·    ·
R3     ·    ·    ·    ·    ·    ·    ·    ·
R4     ·    ·    ·    ·    ·    ·    ·    ·
Flow: IN → R1 left-to-right → OUT (series, single row)
Legend: 1 Simple Gate · 2 Green 808 · 3 CA Duo Ch3 Modern · 4 212 CA Recto V30 ’98 · 5 Parametric-8

- Topology: series
- Row 1 (input → output): Simple Gate → Green 808 → CA Duo Ch3 Modern → 212 CA Recto V30 ’98 → Parametric-8 → Out
- Row 2: N/A — single row
- Split & mixer: N/A — series
- Input block: Input 1 (instrument); Input Gate engaged lightly (also using Simple Gate block)
- Output: Main L/R; level-match Scene B to Scene A by ear

## 2. Signal Chain — Block by Block
| # | Slot | Block type | Device / Model | Key settings (changes from default) | Conf. | Why |
|---|------|------------|----------------|--------------------------------------|-------|-----|
| 1 | R1 C1 | Utility (gate) | Simple Gate | Threshold = -55 dB | M | Kill palm-mute noise without choking sustain |
| 2 | R1 C2 | Overdrive | Green 808 | Gain = 0; Tone = 6; Level = 7 | M | TS-style boost: tighten lows, push the front end |
| 3 | R1 C3 | Amp | CA Duo Ch3 Modern | Gain = 6.5; Bass = 5; Middle = 4; Treble = 6; Presence = 6; Master = 4 | M | Recto Modern channel — saturated chug |
| 4 | R1 C4 | Cab | 212 CA Recto V30 ’98 | Mic = SM57; Distance = low; Low Cut = 90 Hz; High Cut = 9 kHz | M | Recto V30 cab; cuts tame mud + fizz |
| 5 | R1 C5 | EQ | Parametric-8 | High-pass = 85 Hz; slight cut at 450 Hz | L | Final tightening / de-mud (tune by ear) |

## 3. Scenes
- Scene A — Rhythm (HOME): ON: all; scene changes: none
- Scene B — Lead boost: ON: all; scene changes: Green 808 Level = 9; Parametric-8 +2 dB @ 1.5 kHz
- Scene C — N/A

## 4. Stomp / Footswitch Assignments
- FS1 → Green 808 bypass — kick the boost in/out
- FS2 → Scene A/B — rhythm ↔ lead

## 5. Captures Needed
- None — stock models only. (Optional: a Cortex Cloud "Rectifier" capture can swap in at block 3.)

## 6. Sources
- Generic modern-metal rhythm conventions (no specific artist requested).

## 7. Caveats & Tuning Notes
- Amp/cab/EQ values are M/L starting points — set Gain and Low Cut by ear for your pickups/tuning.
- If it's woofy in Drop C, raise the Green 808 Tone and the cab Low Cut a touch.
```
