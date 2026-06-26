# Tone design heuristics

Design conventions the agent applies when turning a researched rig into a QC signal chain and
parameter set. These are starting points to state with confidence marks, not laws — tell the
user what to tune by ear.

## Contents
- Signal-chain order & block placement
- The cab decision (rig/output → cab on/off)
- Gain staging
- Role-based defaults (rhythm / lead / clean / ambient)
- EQ heuristics
- Pickups & tuning implications
- Scenes & stomp conventions
- DSP / CPU budget
- Refinement vocabulary
- Using the data files (confidence, captures, plugins)

---

## Signal-chain order & block placement

Canonical series order (omit what isn't needed):

`Noise Gate → Wah → Comp → Drive/Boost → Amp → Cab → EQ → Modulation → Delay → Reverb → Out`

- **Gate** first (or use the per-input Input Gate); gate models live in `utility` (Simple Gate,
  Adaptive Gate, Utility Gate).
- **Boost/overdrive in front of the amp** to tighten and push it (classic TS808 → high-gain amp).
  Distortion/fuzz also pre-amp.
- **Comp** before drive/amp (pre) for feel/sustain; some clean tones prefer it early.
- **Modulation** usually post-amp/cab; chorus/phaser can sit pre for a different flavor (state it).
- **Time/ambience last**: delay then reverb, post-cab. For "wet" ambient, a parallel/dual path
  can keep the dry signal intact (see split routing).
- **EQ** post-cab to tighten (high-pass to de-mud, high-cut to tame fizz) or pre-amp to shape gain.

## The cab decision (rig/output → cab on/off)

| Output context | Cab block? |
|----------------|-----------|
| FRFR / studio monitors | **ON** (full mic'd-amp sound) — *default when unspecified* |
| Direct to DAW / interface | **ON** (cab/IR, studio-mic'd) |
| Headphones | **ON** |
| Power amp + real guitar cab | **OFF** — the physical cab provides speaker coloration |

When the cab is OFF (real cab), still recommend the amp + any pre-amp drives, and note the user's
real cab choice matters. A studio/IR-grade match may warrant the `IR loader` or a capture.

## Gain staging

> **Modeler/capture gain staging** — input level (start ~0 dB; a hot input makes models distort
> early), unity-gain blocks + output headroom, less gain than a real amp, and capture handling —
> is its own topic: see `digital-dialing.md`.

- Set **amp Gain** for the role, then use a **boost in front** (low gain, level up) to tighten
  rather than piling on amp gain — keeps high-gain rhythms articulate.
- **Master** sets power-amp feel/saturation; **Level** trims the block for gain-staging into later
  blocks. Keep blocks from clipping the input (watch the Input Gate / I/O).
- **Level-match scenes** so a lead boost is louder by intent, not by accident.
- More distortion ≠ tighter. Down-tuned/high-output rigs usually want *less* amp gain + a boost +
  a high-pass.

## Role-based defaults

- **Rhythm (high-gain):** boost in front (Gain low, Tone/Level up), moderate amp Gain, tame low
  end with cab Low Cut (~80–100 Hz) and de-mud ~400–500 Hz; keep enough mids to cut. Gate on.
- **Lead:** more mids/presence and often a touch more gain or a **boost scene**; add delay (+
  reverb) for sustain and space. A mid-hump EQ or boost helps solos cut.
- **Clean:** headroom (lower gain, higher master), optional comp, light chorus + reverb; watch for
  too much low end. Single-coils: mind noise (gate) and brightness.
- **Ambient:** lower gain, generous reverb (long decay) + delay (dotted/quarter), modulation
  (chorus/shimmer); consider a parallel wet path or volume swells; pad-like sustain.

## EQ heuristics

- **High-pass** 80–100 Hz on high-gain to remove flub; push higher for very low tunings.
- **Low-pass / cab High Cut** 8–10 kHz to tame digital fizz.
- **Mids are presence/cut:** scooping sounds big alone but disappears in a mix — keep some mids for
  rhythm, add mids for leads.
- Use `Parametric-*` for surgical cuts, `Graphic-9` for broad shaping, `Low-High Cut` for simple
  HPF/LPF.

## Pickups & tuning implications

- **Active / high-output humbuckers** (metal): more compression and low end → less amp gain, more
  boost + high-pass.
- **Passive humbuckers** (rock): balanced; classic crunch territory.
- **Single-coils** (clean/blues/Gilmour): less gain, brighter, noisier → gate + watch treble;
  great for edge-of-breakup and ambient cleans.
- **Lower tunings** (Drop C, B, A): raise Low Cut, favor tighter boosts, ease amp gain.
- These shape gain and EQ strongly — that's why the agent assumes-and-states pickups/tuning.

## Scenes & stomp conventions

- Typical scene layout: **A = rhythm (home)**, **B = lead boost**, **C = clean/ambient**.
  State exactly what changes between scenes (block on/off, param deltas) and mark the home scene.
- Footswitch toggles for live control: **boost**, **delay**, **reverb**, **gate**, and scene
  select. Don't assign switches with no live purpose.

## DSP / CPU budget

The QC has a finite DSP budget and a big preset can exceed it. There is no published per-block
cost, so judge by weight:

- **Amps and reverbs are the heaviest** blocks; cabs/IRs, pitch, and morph are moderate; gates,
  EQs, drives, and modulation are light.
- A **dual-amp** preset (two amps + two cabs + time FX) is the most likely to run hot.

Behavior:
- If a design is plausibly DSP-heavy (≥ 2 amps, or many heavy blocks), say so in §7 Caveats and
  tell the user to **watch the on-device CPU meter** (shown on The Grid).
- Offer a **lighter fallback** — single amp instead of dual, one reverb, or a capture in place of
  amp + cab — so there's a path if it won't fit.
- Never silently assume it fits; flag the risk honestly (this is a heuristic, not a measurement).

## Refinement vocabulary

Map a natural-language tweak to concrete moves on an existing recipe. Nudge a couple of steps at a
time, re-validate, and tell the user the diff. These are directions, not fixed amounts.

| Request | Moves |
|---------|-------|
| **darker** | Treble ↓, Presence ↓, cab High Cut ↓ (e.g. 9k→7k); drive Tone ↓ |
| **brighter** | Treble ↑, Presence ↑, cab High Cut ↑; drive Tone ↑ |
| **more gain / saturated** | amp Gain ↑ and/or add/push a boost in front; Master ↑ for feel |
| **less gain / cleaner** | amp Gain ↓; reduce or bypass the boost |
| **more midrange bite / cuts better** | Middle ↑; reduce any mid-scoop; slight EQ bump ~1–2.5 kHz |
| **scooped / less honky** | Middle ↓; EQ cut ~400–800 Hz |
| **tighter / less flubby** | Low Cut ↑ (e.g. 80→100 Hz); add/push the boost; Gain ↓ slightly |
| **thicker / fuller** | Low Cut ↓; low-mids ~200–400 Hz ↑; Bass ↑ |
| **thinner** | Bass ↓; Low Cut ↑ |
| **more ambient / bigger** | reverb Mix/Decay ↑; add/lengthen delay; consider a wet/dry split |
| **drier** | reverb Mix/Decay ↓; delay Mix ↓ |
| **warmer** | Treble ↓ slightly; low-mids ↑; High Cut ↓ |
| **fix harsh/fizzy** | cab High Cut ↓; Presence ↓; narrow EQ cut ~3–4 kHz |

Respect confidence and range: these shift the recipe's starting points (the user still tunes by
ear). If a move would exceed a control's range or fight the role, say so rather than forcing it.

## Using the data files (confidence, captures, plugins)

- Parameter schemas (`data/block_types.yaml`) carry `conf` marks: **H** = manual-confirmed (trust),
  **M/L** = standard/inferred (starting point — say "verify/tune"). Reflect this in the recipe's
  per-block Conf. column.
- Prefer a **factory capture** (`qc_models.yaml > factory_captures`) when it nails a specific rig
  better than the nearest stock amp; list it under "Captures Needed".
- **Never recommend a plugin device** (`qc_models.yaml > plugin_devices`) unless the user owns the
  plugin (`data/user_plugins.yaml`); otherwise substitute a stock/capture option or flag it.
