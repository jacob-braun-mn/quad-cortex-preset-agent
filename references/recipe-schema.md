# Recipe JSON schema (machine-readable companion)

Every recipe is built as JSON first, **validated** (`scripts/validate_recipe.py`), then the §6
markdown is rendered *from* this JSON — so the markdown's grid map (§1) and block table (§2) are
derived from the same `blocks[]` and cannot disagree. The JSON is saved to `recipes/<slug>.json`.

## Shape

```jsonc
{
  "preset_name": "Meteora Wall (Delson Rhythm)",
  "target_tone": "one-line description",
  "source_request": "the user's original request",
  "intended_output": "FRFR/monitors" | "power amp + cab" | "direct/DAW" | "headphones",
  "instrument_assumed": "guitar / pickups / tuning, or 'as specified'",
  "coros_version": "4.0.0",
  "topology": "series" | "parallel" | "multi-amp split",

  "blocks": [
    {
      "n": 1,                       // 1-based, unique; matches the §2 table row
      "row": 1,                     // 1..4
      "col": 1,                     // 1..8
      "block_type": "amp",          // see block_types in qc_models.yaml (amp, cab, drive, delay,
                                    //   reverb, modulation, compressor, noise_gate, eq, splitter,
                                    //   mixer, lane_output, pitch, wah, ...)
      "model": "CA Duo Ch3 Modern", // EXACT catalog name; null for a capture or a structural block
      "capture": null,              // capture name/flag if this block is a capture (then model=null)
      "params": { "Gain": 7, "Bass": 6, "Master": 4 },  // keys must be real params for block_type
      "conf": "H",                  // H | M | L
      "why": "one-line rationale"
    }
  ],

  "split_mixer": "where it splits + blend, or null for series",
  "input": "input block + gate notes",
  "output": "output routing/level notes",

  "scenes": [
    { "id": "A", "name": "Rhythm", "home": true,
      "on": [1,2,3,4], "off": [], "changes": { } }
  ],
  "stomps": [ { "fs": 1, "target": "block 2 bypass", "purpose": "boost in/out" } ],

  "captures_needed": ["none — stock only"],
  "sources": ["https://..."],
  "caveats": ["amp values are starting points; tune by ear"]
}
```

## Field rules (enforced by the validator)

- **blocks[].n** — unique, 1-based; referenced by `scenes.on/off` and `stomps.target`.
- **blocks[].row/col** — within 4 rows × 8 columns; no two blocks share a slot.
- **blocks[].block_type** — a known type. If a `block_types` schema exists for it, every `params`
  key must be a real parameter name for that type (values are free-form starting points — only the
  *names* are checked). Params marked `conf: M/L` in the schema surface as "verify on-device".
- **blocks[].model** — must be an exact entry in `qc_models.yaml` (`models`, `factory_captures`,
  or `plugin_devices`); for a stock `models` entry its category must match `block_type` (an `amp`
  block ↦ a guitar/bass amp). Structural blocks (`splitter`/`mixer`/`lane_output`/`input`/`output`)
  use `model: null`. A capture block sets `capture` and `model: null`.
- **plugin devices** — if `model` is a `plugin_devices` entry, its `required_plugin` must be owned
  in `data/user_plugins.yaml`, else it's an **error** (substitute or flag instead).
- **parallel routing** — using row 2 requires row 1 (and row 4 requires row 3); a parallel
  topology needs a `splitter` block and a `mixer` block. (Splitters pair Row 1↔2 / Row 3↔4.)
- **scenes** — `id` in A–H; exactly one `home`; `on`/`off` reference existing block numbers.
- **stomps** — `fs` in 1–8; `target` references an existing block (or a scene).
