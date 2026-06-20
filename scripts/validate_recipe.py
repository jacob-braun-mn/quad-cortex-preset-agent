#!/usr/bin/env python3
"""Validate a recipe JSON against the Quad Cortex knowledge base.

Checks a machine-readable recipe (see references/recipe-schema.md) so mistakes are caught
*before* the user starts dialing the preset in on the device:

  - every block model/capture exists, and a stock model's category fits the block type
  - parameter names are real for the block type (values are free-form starting points)
  - plugin devices are only used if the user owns the required plugin
  - the grid is legal: slots in 4x8, no overlaps, parallel rows obey the splitter pairing
  - scenes (A-H, one home) and stomps (FS1-8) reference real blocks

Usage:
  python scripts/validate_recipe.py <recipe.json> [--quiet]

Exit code 0 = pass (no errors; warnings allowed), 1 = validation errors, 2 = usage/load error.
"""
from __future__ import annotations
import difflib
import json
import pathlib
import sys

try:
    import yaml
except ModuleNotFoundError:
    sys.exit("PyYAML is required. Run with the project venv, e.g.:\n"
             "  .venv/bin/python scripts/validate_recipe.py <recipe.json>")

ROOT = pathlib.Path(__file__).resolve().parent.parent
QC_MODELS = ROOT / "data" / "qc_models.yaml"
USER_PLUGINS = ROOT / "data" / "user_plugins.yaml"

# block_type -> the catalog categories whose models are valid in that block (stock models only).
BLOCK_TYPE_CATEGORIES = {
    "amp": {"guitar_amps", "bass_amps"},
    "cab": {"guitar_cabinets", "bass_cabinets"},
    "drive": {"guitar_overdrive", "bass_overdrive"},
    "delay": {"delay"}, "reverb": {"reverb"}, "modulation": {"modulation"},
    "compressor": {"compressor"}, "eq": {"eq"}, "pitch": {"pitch"}, "wah": {"wah"},
    "filter": {"filter"}, "morph": {"morph"}, "synth": {"synth"},
    "ir_loader": {"ir_loader"}, "noise_gate": {"utility"}, "utility": {"utility"},
}
# Structural blocks carry no catalog model (model: null is expected).
STRUCTURAL_TYPES = {"splitter", "mixer", "lane_output", "input", "output"}


def load_kb() -> dict:
    qc = yaml.safe_load(QC_MODELS.read_text(encoding="utf-8"))
    up = yaml.safe_load(USER_PLUGINS.read_text(encoding="utf-8")) or {}

    model_category: dict[str, str] = {}
    for cat, items in qc.get("models", {}).items():
        for m in items:
            model_category[m["name"]] = cat
    capture_names = set()
    for items in qc.get("factory_captures", {}).values():
        capture_names.update(m["name"] for m in items)
    plugin_required = {p["name"]: p.get("required_plugin", "") for p in qc.get("plugin_devices", [])}

    # block_type -> {param_name: conf}; collect from every param-list under the type.
    block_params: dict[str, dict[str, str]] = {}
    for bt, spec in (qc.get("block_types") or {}).items():
        names: dict[str, str] = {}
        if isinstance(spec, dict):
            for v in spec.values():
                if isinstance(v, list):
                    for p in v:
                        if isinstance(p, dict) and "name" in p:
                            names[p["name"]] = p.get("conf", "?")
        block_params[bt] = names

    owned = {p["name"] for p in up.get("owned_plugins", []) if p.get("owned")}
    return {
        "model_category": model_category,
        "all_model_names": set(model_category) | capture_names | set(plugin_required),
        "capture_names": capture_names,
        "plugin_required": plugin_required,
        "block_params": block_params,
        "owned_plugins": owned,
    }


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


def _suggest(name: str, pool) -> str:
    near = difflib.get_close_matches(name, list(pool), n=2, cutoff=0.6)
    return f" Did you mean: {', '.join(near)}?" if near else ""


def validate(recipe: dict, kb: dict) -> Report:
    r = Report()
    for f in ("preset_name", "intended_output", "topology", "blocks"):
        if f not in recipe:
            r.err(f"Missing required field '{f}'.")
    blocks = recipe.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        r.err("'blocks' must be a non-empty list.")
        return r

    seen_slots: dict[tuple, int] = {}
    seen_n: set = set()
    rows_used: set = set()
    has_splitter = has_mixer = False
    ml_count = 0

    for b in blocks:
        n = b.get("n", "?")
        bt = b.get("block_type", "")
        tag = f"block {n} ({bt or 'no type'})"

        # numbering + slot bounds + overlaps
        if n in seen_n:
            r.err(f"{tag}: duplicate block number 'n={n}'.")
        seen_n.add(n)
        row, col = b.get("row"), b.get("col")
        if not (isinstance(row, int) and 1 <= row <= 4):
            r.err(f"{tag}: row {row!r} out of range (1-4).")
        if not (isinstance(col, int) and 1 <= col <= 8):
            r.err(f"{tag}: col {col!r} out of range (1-8).")
        if isinstance(row, int) and isinstance(col, int):
            if (row, col) in seen_slots:
                r.err(f"{tag}: slot R{row}C{col} already used by block {seen_slots[(row, col)]}.")
            seen_slots[(row, col)] = n
            rows_used.add(row)
        if bt == "splitter":
            has_splitter = True
        if bt == "mixer":
            has_mixer = True

        # model / capture existence + category fit + plugin ownership
        model, capture = b.get("model"), b.get("capture")
        if bt in STRUCTURAL_TYPES:
            pass  # no catalog model expected
        elif capture:
            pass  # capture sourced separately (captures_needed)
        elif not model:
            r.err(f"{tag}: no model or capture specified.")
        elif model not in kb["all_model_names"]:
            r.err(f"{tag}: model '{model}' not found in the catalog."
                  + _suggest(model, kb["model_category"]))
        else:
            if model in kb["plugin_required"]:
                plug = kb["plugin_required"][model]
                if plug not in kb["owned_plugins"]:
                    r.err(f"{tag}: '{model}' requires plugin '{plug}', which is not owned "
                          f"(data/user_plugins.yaml). Substitute a stock/capture option or flag it.")
            elif model in kb["model_category"]:  # stock model -> category must fit block_type
                cat = kb["model_category"][model]
                allowed = BLOCK_TYPE_CATEGORIES.get(bt)
                if allowed and cat not in allowed:
                    r.err(f"{tag}: model '{model}' is a {cat} but block_type is '{bt}'.")

        # parameter names
        schema = kb["block_params"].get(bt)
        params = b.get("params") or {}
        if schema is None:
            if params:
                r.warn(f"{tag}: no parameter schema for block_type '{bt}' — params unchecked.")
        else:
            for pname in params:
                if pname not in schema:
                    r.err(f"{tag}: parameter '{pname}' is not valid for a {bt} block."
                          + _suggest(pname, schema))
                elif schema[pname] in ("M", "L"):
                    ml_count += 1

    if ml_count:
        r.warn(f"{ml_count} parameter(s) are M/L-confidence in the schema — values are "
               f"starting points; verify on-device.")

    # parallel-routing sanity
    if 2 in rows_used and 1 not in rows_used:
        r.err("Row 2 is used but Row 1 is empty (Path B has no Path A above it).")
    if 4 in rows_used and 3 not in rows_used:
        r.err("Row 4 is used but Row 3 is empty (Path B has no Path A above it).")
    parallel = recipe.get("topology", "") != "series" or {2, 4} & rows_used
    if parallel and (2 in rows_used or 4 in rows_used):
        if not has_splitter:
            r.err("Parallel layout (row 2/4 in use) but no 'splitter' block present.")
        if not has_mixer:
            r.warn("Parallel layout but no 'mixer' block — paths never merge back.")

    # scenes
    homes = 0
    for s in recipe.get("scenes", []) or []:
        sid = s.get("id", "")
        if sid not in list("ABCDEFGH"):
            r.err(f"Scene id '{sid}' invalid (must be A-H).")
        homes += 1 if s.get("home") else 0
        for ref in (s.get("on", []) or []) + (s.get("off", []) or []):
            if ref not in seen_n:
                r.err(f"Scene {sid}: references block {ref}, which doesn't exist.")
    if recipe.get("scenes") and homes != 1:
        r.warn(f"Expected exactly one home scene; found {homes}.")

    # stomps
    for st in recipe.get("stomps", []) or []:
        fs = st.get("fs")
        if not (isinstance(fs, int) and 1 <= fs <= 8):
            r.err(f"Stomp fs {fs!r} out of range (FS1-8).")
        tgt = str(st.get("target", ""))
        for tok in tgt.replace("block", "").split():
            if tok.isdigit() and int(tok) not in seen_n:
                r.err(f"Stomp FS{fs}: targets block {tok}, which doesn't exist.")
    return r


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    quiet = "--quiet" in argv
    if len(args) != 1:
        print("usage: validate_recipe.py <recipe.json> [--quiet]", file=sys.stderr)
        return 2
    path = pathlib.Path(args[0])
    try:
        recipe = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"Could not read/parse {path}: {e}", file=sys.stderr)
        return 2

    kb = load_kb()
    rep = validate(recipe, kb)

    for w in rep.warnings:
        if not quiet:
            print(f"  ⚠  {w}")
    for e in rep.errors:
        print(f"  ❌ {e}")
    name = recipe.get("preset_name", path.name)
    if rep.errors:
        print(f"\nFAIL  — {name}: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s).")
        return 1
    print(f"\nPASS  — {name}: valid ({len(rep.warnings)} warning(s)).")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
