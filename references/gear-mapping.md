# Gear → Quad Cortex model mapping notes

Translate real-world gear (from rig research) into the QC's stock models. These are
curated heuristics; the **authoritative, exhaustive lookup is `data/qc_models.yaml`** —
search its `based_on` fields for the exact gear, then use the device's exact `name`.

**How the agent should use this file**
1. For a named piece of gear, first search `qc_models.yaml` (`models.*[].based_on`) for a
   direct emulation and use that model's exact `name`.
2. If there's no stock match, check `factory_captures` (official on-device captures — e.g.
   ENGL Savage) and `plugin_devices` (requires an owned plugin — see `data/user_plugins.yaml`).
3. If still nothing, pick the nearest analog from the families below and **state the
   substitution + why** (per the brief's "explain the substitution" rule).

---

## QC naming convention (the key insight)

The QC uses lightly-disguised brand names. Recognizing the prefix usually gets you to the
right family fast:

| QC prefix | Real brand | Example |
|-----------|-----------|---------|
| `Brit`     | Marshall            | `Brit 2203` ← JCM800 |
| `CA`       | Mesa/Boogie ("California") | `CA Duo Ch3 Modern` ← Dual Rectifier |
| `US`       | Fender              | `US DLX 65 Reissue` ← '65 Deluxe Reverb |
| `UK`       | Vox                 | `UK C30 TopBoost` ← AC30 |
| `EV`       | EVH                 | `EV101IIIS Red 6L6 100W` ← 5150 III |
| `PV`       | Peavey              | `PV-505` ← 6505 |
| `Bogna`    | Bogner              | `Bogna Uber Lead` ← Uberschall |
| `D-Cell`   | Diezel              | `D-Cell H4 Ch3` ← VH4 |
| `Dumbbell` | Dumble              | `Dumbbell ODS` ← Overdrive Special |
| `Chief`    | BOSS                | `Chief SD1` ← SD-1 |
| `Green`    | Ibanez (Tube Screamer) | `Green 808` ← TS808 |

(Not exhaustive — always confirm against `qc_models.yaml`.)

---

## Amp families by tone goal

- **British crunch / classic rock (Marshall):** `Brit Plexi 100` (Super Lead), `Brit 2203`
  (JCM800), `Brit 900 Lead` (JCM900), `Brit TM45` (JTM45).
- **American clean / sparkle (Fender):** `US DLX 64/65` (Deluxe Reverb), `US HP Tweed TWN`
  (Tweed Twin), `US Princeton`-family. Pristine cleans, pedal-platform friendly.
- **Chime / jangle (Vox):** `UK C30`/`UK C15` (AC30/AC15), TopBoost vs Normal variants.
- **High-gain / modern metal:** `CA Duo`/`CA Tri` (Dual/Triple Rectifier), `PV-505` (6505),
  `EV101IIIS` (5150 III), `D-Cell H4` (Diezel VH4), `Bogna Uber` (Uberschall),
  `Drywood`/Driftwood-style (factory capture). Tight, saturated rhythm + lead.
- **Boutique / dynamic crunch:** `Dumbbell ODS` (Dumble), Bogner Shiva (`Bogna Vishnu`),
  Friedman-style.
- **Mesa Mark / lead:** `CA John's` (JP2C / Mark-series, factory captures and models).

## Common amps → QC model (verification anchors)

| Real amp | QC stock model(s) |
|----------|-------------------|
| Marshall JCM800 2203 | `Brit 2203` |
| Mesa Dual Rectifier  | `CA Duo Ch3 Modern` / `CA Duo Ch3 Raw` |
| Fender Deluxe Reverb | `US DLX 65 Reissue` / `US DLX 64 Vintage` |
| Vox AC30 (Top Boost) | `UK C30 TopBoost` |
| Peavey 6505 / EVH 5150 III | `PV-505` / `EV101IIIS …` |
| ENGL Savage 120 | *no stock amp* → **factory capture** `ENG Feral 120` (NC V2) |

## Common drives/boosts → QC model

| Real pedal | QC model | Typical use |
|------------|----------|-------------|
| Ibanez TS808 | `Green 808` | tighten/boost a high-gain amp (metal rhythm) |
| Klon Centaur | `Myth Drive` | transparent boost / light OD |
| ProCo RAT | `Rodent Drive` | gritty distortion |
| EHX Big Muff Pi | `Fuzz Pi` | fuzz / wall-of-sound leads |
| Dunlop Fuzz Face | `Facial Fuzz` | vintage fuzz |
| BOSS SD-1 / DS-1 / BD-2 | `Chief SD1` / `Chief DS1` / `Chief BD2` | boost / distortion |
| Fulltone OCD | `Obsessive Drive` | mid-gain OD |
| Friedman BE-OD | `Freeman BOD` | high-gain "amp-in-a-box" |
| Marshall Bluesbreaker | `Brit Blues` | low-gain transparent OD |

---

## Substitution & sourcing guidance

- **No exact stock match:** choose the nearest family member above and state why (e.g.
  "No stock ENGL; using factory capture `ENG Feral 120`, an official QC capture of the
  ENGL Savage 120"). Mark such blocks **M/L confidence** in the recipe.
- **Factory captures** (`qc_models.yaml > factory_captures`) are on-device and often a
  closer match than the nearest stock amp — prefer them when they nail a specific rig, and
  list them in the recipe's "Captures Needed" section.
- **Plugin devices** (`qc_models.yaml > plugin_devices`) require the user to OWN the
  corresponding Neural DSP plugin. **Check `data/user_plugins.yaml` before recommending
  one.** If the user doesn't own it, prefer a stock/capture alternative or flag the
  dependency explicitly.
- **Cabs/IRs:** the stock cab usually mirrors the amp brand (e.g. a Marshall-style 4x12 for
  `Brit` amps). For studio-grade tones, a third-party IR (via `IR loader`) or a capture is
  often worth recommending; note the source in "Captures Needed".

> Seed file (CorOS 4.0.0). Expand with more families/substitutions as recipes are built.
