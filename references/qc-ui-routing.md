# Quad Cortex UI & routing model

How the QC interface and signal routing actually work, so recipes place blocks on the right
slots, route parallel paths correctly, and explain it in the device's own terms. Distilled from
the manual ("The Grid", "Quick Start → modes + I/O Settings"); that file is the source of record.

## Contents
- The Grid (4 × 8)
- Series vs parallel — Splitter & Mixer
- Input blocks & input settings
- Output blocks, lanes & Global EQ
- Footswitch modes (Preset / Scene / Stomp / Hybrid) + Gig View
- Scenes & stomps → how they map to a recipe
- Common topologies

## The Grid (4 × 8)

The Grid is **four rows, each with eight device-block slots** (slots written `R<row> C<col>`,
e.g. `R1 C3`). Signal flows **left → right** along a row. Tap an empty slot to load a block from
the Virtual Device List. Block categories: AMP, NEURAL CAPTURE, CAB, OVERDRIVE, DELAY, REVERB,
COMPRESSOR, PITCH, MODULATION, MORPH, SYNTH, FILTER, EQ, IR LOADER, WAH, FX LOOP, LOOPER, UTILITY,
PLUGINS, plus fixed INPUT/OUTPUT blocks at the row ends.

## Series vs parallel — Splitter & Mixer

- **Series:** one row, blocks left→right. The default and most common.
- **Parallel:** a **Splitter** creates two paths (A and B); a **Mixer** merges them back.
  - Splitters route **Row 1 (Path A) → Row 2 (Path B)** and **Row 3 (Path A) → Row 4 (Path B)**.
    So Rows 1+2 are one parallel pair and Rows 3+4 another. Path B lives on the row *below* Path A.
  - **Splitter `Type`:** `Balance` (distribute A↔B), `A/B` (independent `Level to A` / `Level to
    B`), `Crossover` (split by `Frequency` — lows to one path, highs to the other). `Stereo`
    sends L/R of the previous block to A/B.
  - **Mixer:** `Level A`, `Pan A`, `Level B`, `Pan B`, `Phase` (invert Path B), `Mixer Level`.
  - The `(S)` / `(M)` tokens are placed in slots like blocks; everything between them on the two
    rows is the parallel section. Use parallel for **dual-amp blends**, **wet/dry** (keep a dry
    path), and **crossover** (e.g. split bass to a clean path).

## Input blocks & input settings

- **Input blocks** (fixed, row start): assign instrument input, mic/XLR input, FX **Return**, or
  a **USB** input channel.
- **Input Gate** (per assigned input, tap-and-hold the input block): a noise gate plus an extra
  **Input Gain** control — the first line of noise defense before any block.
- **I/O Settings** (swipe down) → analog ports: `Level`, `Type` (Instrument / Mic), `Impedance`
  (1 MΩ default — affects feel with the combo input), `Phantom 48V`, `Ground Lift`, `Mute`. USB:
  16 channels (8 in / 8 out), `HP Source`, and `Dry/Wet` (USB outs carry clean DI vs processed —
  the re-amp/DI path).

## Output blocks, lanes & Global EQ

- **Output blocks** (fixed, row end): main outputs 1/2 or 3/4 (pairable), Sends, headphones, USB
  outs, or **route a row to another row**.
- **Lane Output** control (per output block): `Volume`, `Pan`, `Mute`, `Solo` — set per output/row.
- **Global EQ** (I/O Settings): a 5-band parametric EQ on one/both output pairs (−12/+12 dB,
  20 Hz–20 kHz, Q). It's **global/room correction**, *not* part of a preset — don't put preset tone
  shaping here; use an in-grid `EQ` block for that.

## Footswitch modes (Preset / Scene / Stomp / Hybrid) + Gig View

Eight footswitches **A–H** (two rows: **A–D** and **E–H**).
- **PRESET:** each FS loads a preset (banks of 8).
- **SCENE:** each FS loads a **Scene** within the current preset.
- **STOMP:** each FS toggles a block's bypass; one FS can toggle multiple blocks.
- **HYBRID:** assign different modes to the two FS rows (A–D vs E–H) — e.g. scenes on top, stomps
  on bottom.
- **Gig View:** a large performance read-out of the current footswitch layout.

## Scenes & stomps → how they map to a recipe

- A **Scene** stores per-scene values: which blocks are **bypassed** and any **parameter** values
  assigned to scenes (tap-and-hold a parameter to make it scene-dependent). Up to **8 scenes**
  (A–H); new presets start on **Scene A** (save on a scene to make it the default/home).
  → Use scenes for rhythm/lead/clean variations of one chain (recipe §3).
- A **Stomp** assignment toggles a block on/off live. → Use for boost, delay, reverb, gate (§4).
- Prefer **scenes** for multi-block changes at once (e.g. lead = boost on + delay on + level up);
  **stomps** for single on/off toggles.

## Common topologies

```
Series:        IN → Gate → Drive → Amp → Cab → EQ → Delay → Reverb → OUT     (one row)

Dual-amp:      IN → Gate → Drive → (S) → AmpA → CabA → (M) → EQ → OUT
                                    └──── AmpB → CabB ──┘                     (Path B on row below)

Wet/dry:       IN → Amp → Cab → (S) → [dry] ───────── (M) → OUT
                                 └──── [Delay+Reverb] ─┘                      (time FX off the dry path)

Crossover:     (S Crossover @ ~120 Hz) lows → clean path, highs → gain path → (M)
```

Keep the textual §1 routing as the source of truth when a topology (crossover, stereo, multiple
splits) is too detailed for the grid map to show fully.
