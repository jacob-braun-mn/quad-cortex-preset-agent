# Dialing in digital models & captures (vs a real amp)

A digital model or Neural Capture is dialed in differently from a real amp — especially gain
staging. Apply these when choosing input level, amp gain, cab high-cut, output headroom, and
capture handling, so recipes sound realistic and translate to the user's rig. General tone
heuristics live in `tone-design.md`; this file is the modeler-specific layer.

## Contents
- Why digital is different
- Input level & digital clipping
- Unity-gain blocks & output headroom
- Gain staging for models
- Taming fizz (FRFR / direct)
- Cab on/off — FRFR vs real cab
- Mix context
- Captures (V1/V2, static snapshots, no double cabs)
- Level-matching presets & scenes
- Sources

---

## Why digital is different

- A **cab block is a *mic'd* amp**, not "amp in the room." It will sound like a recorded/FOH tone,
  brighter and more focused than standing in front of a 4x12. Set that expectation.
- **FRFR / direct is a blank canvas** — it faithfully reproduces everything, including digital
  **fizz** that a real guitar cab (a big low-pass filter) and the room would naturally roll off.
- **Modelers have far more gain on tap than they look.** It's easy to over-gain. Less is usually
  more.

## Input level & digital clipping

- **Start input at 0 dB.** The QC input is designed to take a hard-strummed double-coil pickup at
  **0 dB without clipping**. Watch the **input meter**; the Input/Output blocks **flash red** on
  clipping. Avoid digital (A/D, D/A) clipping at all costs — it never sounds good.
- Keep **~12–18 dB headroom**; conservatively, hard strums peaking around **−12 dB** is safe.
- **Input level is global** on the QC (not saved per preset) — note it as a global setting, not a
  per-recipe block.
- **Impedance:** 1 MΩ default suits most pickups; only lower it for certain fuzzes / vintage pedals.
- **This is a tone control, not just safety:** at **±0 dB the amp models behave like their analog
  counterparts**; a **hot input pushes them into early, unwanted distortion and over-compression**.
  If a clean model breaks up too soon or a high-gain model feels mushy, suspect input level first.

## Unity-gain blocks & output headroom

- The QC is **unity gain in→out** with no blocks (lane out and outputs at 0 dB, Volume at 100%).
- **Keep each block near unity** — bypassing a block shouldn't jump the overall volume much. This
  keeps every block in its sweet spot and makes presets consistent and level-matched.
- **Output headroom:** start lane out at 0 dB, then leave **~12 dB headroom for clean** tones and
  **~6 dB for distorted**. Watch the Lane Out meters.
- The **Volume wheel = an attenuator** into FRFR/FOH (100% = unity); use it to set room level
  without changing the patch.
- Cable gotcha: **Outputs 3/4 on TS (unbalanced) cables run −6 dB** — compensate +6 dB if used.

## Gain staging for models

- **Use less gain than you would on the real amp.** Digital high-gain saturates and compresses
  fast; piling on amp Gain turns to mush and fizz. Dial Gain for the role, then stop earlier than
  feels natural.
- **Boost in front to tighten** (TS-style: low Gain, Level up) rather than adding amp Gain — even
  more effective in digital, and standard for tight high-gain rhythm.
- Set amp **Gain from the input level + role**, not by maxing it. If it's too saturated, back off
  Gain and/or input before adding EQ.

## Taming fizz (FRFR / direct)

- **High-cut / low-pass the cab or IR ~8–10 kHz** to remove digital fizz and ice-pick highs (go
  lower, even 4–6 kHz, in bright rooms or with bright IRs). This is the single most common digital
  fix.
- **Pick IRs/cabs darker than you expect** — FRFR exposes brightness a real cab would hide.
- **High-pass ~80–100 Hz** (cab or EQ) to clear low-end flub/mud; push higher for very low tunings.

## Cab on/off — FRFR vs real cab

- **Cab/IR ON** for FRFR, studio monitors, direct/DAW, headphones, and FOH — you (and front of
  house) hear the finished mic'd sound.
- **Cab/IR OFF** into a **real power amp + guitar cab** — the physical cab is the speaker EQ; tune
  with the power amp, expect the "in the room" feel. (See the cab decision table in
  `tone-design.md`.)

## Mix context

- **Boost low-mids ~200–400 Hz** for body and to help the guitar cut through a band.
- **Don't over-scoop.** Scooped mids sound huge solo'd and **vanish in a mix** — mids are what cut.
  Keep mids for rhythm; add mids/upper-mids for leads.
- **Dial in at performance volume through the actual playback system** (FRFR / monitors / IEMs),
  not headphones — the tone shifts a lot between systems.

## Captures (Neural Capture)

- **V1** runs on-device — accurate for most amps, cabs, and **transparent gain stages**; light on
  CPU, good for building complex presets.
- **V2** uses Cortex Cloud for a higher-resolution result — better for **touch-sensitive/dynamic
  gear** (fuzzes, compressors, dynamic tube amps): volume-knob cleanup, sag, bloom, fast transients.
- A capture is a **static snapshot at one setting** — its "gain" does **not** sweep like a real
  amp's knob. To change gain, **put a drive in front** or use a **different capture** taken at
  another setting.
- **Don't double-cab.** A capture that **includes the cab** (full-rig capture) already has speaker
  voicing — do **not** add a cab block after it. A **DI / no-cab** capture (amp only) **needs** a
  cab block or IR after it.
- Captures respond to drives in front much like the real amp would; input level into the capture
  matters just as it does for models.
- **Making a capture:** feed a **healthy, strong DI** (a good reamp box); a weak DI can be nudged
  with the QC's built-in clipper.

## Level-matching presets & scenes

- Use **Lane Out** level and per-scene level so switching presets/scenes doesn't jump in volume —
  a louder lead should be louder by intent, not accident.

## Sources

- [Quad Cortex Wiki — Gain Staging](https://quadcortex.wiki/Gain_Staging)
- [Neural DSP forum — proper input level & impedance](https://unity.neuraldsp.com/t/what-is-a-proper-input-level-and-how-to-choose-the-right-impedance/7401)
- [Neural DSP forum — tips for realistic amp feel/tone](https://unity.neuraldsp.com/t/tips-for-more-realistic-amp-feel-tone-w-qc/16986)
- [Neural DSP — Quad Cortex / Neural Capture](https://neuraldsp.com/quad-cortex)
- [Guitar Chalk — QC amp settings & tone tips](https://www.guitarchalk.com/neural-dsp-quad-cortex-settings/)
- [Cortex Presets — dialing in modern metal tones](https://cortexpresets.com/tips-for-dialling-in-modern-metal-tones-on-the-neural-dsp-quad-cortex/)
