#!/usr/bin/env python3
"""Generate the Quad Cortex model knowledge base: data/qc_models.yaml.

The official device list at https://neuraldsp.com/device-list is a Next.js page whose
full, structured catalog is embedded as JSON in __NEXT_DATA__ (there are no HTML tables).
We pull that JSON directly — exact device names, the real gear each emulates, and the
CorOS version each was added/updated in — and emit clean YAML.

The hand-authored block-type parameter schemas live in data/block_types.yaml; this script
merges them in so qc_models.yaml is the single knowledge-base file the agent reads, while
the regenerable catalog and the curated schemas keep separate sources (re-running never
clobbers hand-authored parameters).

Sections written to qc_models.yaml:
  meta             — CorOS version, sources, counts, scope, exclusions
  block_types      — per-block-type parameter schemas (from data/block_types.yaml)
  models           — stock devices, grouped by category (the core catalog)
  factory_captures — official on-device Neural Capture V1/V2 captures of real gear
  plugin_devices   — devices that require a paid Neural DSP 'X' plugin

Re-run after a CorOS update. Seed of the Phase 2 user-invoked reference-update tool.
"""
from __future__ import annotations
import datetime
import json
import pathlib
import re
import sys

import requests
import yaml

DEVICE_LIST_URL = "https://neuraldsp.com/device-list"
MANUAL_URL = "https://neuraldsp.com/manual/quad-cortex"
COROS_VERSION = "4.0.0"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "qc_models.yaml"
BLOCK_TYPES_FILE = ROOT / "data" / "block_types.yaml"

# Device-group keys that are factory captures, not stock models (handled separately).
CAPTURE_GROUP = "neural_captures_v1"


def fetch_page_props(url: str) -> dict:
    r = requests.get(url, headers=UA, timeout=60)
    r.raise_for_status()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
    if not m:
        sys.exit(f"Could not locate __NEXT_DATA__ at {url}")
    return json.loads(m.group(1))["props"]["pageProps"]


def clean_entry(d: dict) -> dict:
    """Normalize a raw device record, dropping empty optional fields."""
    out = {"name": d["name"]}
    if d.get("basedOn"):
        out["based_on"] = d["basedOn"]
    if d.get("addedInCorOs"):
        out["added_in_coros"] = d["addedInCorOs"]
    if d.get("updatedInCorOs"):
        out["updated_in_coros"] = d["updatedInCorOs"]
    if d.get("previousName"):
        out["previous_name"] = d["previousName"]
    if d.get("replaces"):
        out["replaces"] = d["replaces"]
    if d.get("requiredPlugin"):
        out["required_plugin"] = d["requiredPlugin"]
    if d.get("url"):
        out["url"] = d["url"]
    return out


def load_block_types() -> dict:
    if BLOCK_TYPES_FILE.exists():
        data = yaml.safe_load(BLOCK_TYPES_FILE.read_text(encoding="utf-8")) or {}
        return data.get("block_types", data)
    print(f"  ! {BLOCK_TYPES_FILE.name} not found — writing empty block_types.",
          file=sys.stderr)
    return {}


def build_doc(coros_version: str = COROS_VERSION) -> dict:
    """Fetch the live device list and assemble the qc_models.yaml document (no file writes)."""
    props = fetch_page_props(DEVICE_LIST_URL)

    # --- stock models, grouped (skip factory-capture group) ---
    models: dict[str, list] = {}
    capture_v1: list = []
    for g in props["groups"]:
        dt = g["deviceType"]
        entries = [clean_entry(d) for d in g.get("list", [])]
        if dt == CAPTURE_GROUP:
            capture_v1 = entries
        else:
            models[dt] = entries

    # --- factory captures (V1 group + V2 list) ---
    capture_v2 = [clean_entry(d) for d in props.get("neuralCapturesV2List", [])]
    factory_captures = {"neural_capture_v1": capture_v1,
                        "neural_capture_v2": capture_v2}

    # --- plugin devices (require a paid plugin) ---
    plugin_devices = [clean_entry(d) for d in props.get("deviceList", [])]

    # --- distinct Neural DSP plugins that unlock QC plugin-devices ---
    # Anchor for the user-owned-plugins record (data/user_plugins.yaml): the agent should
    # only recommend a plugin device the user actually owns.
    plugin_index: dict[str, dict] = {}
    for d in plugin_devices:
        name = d.get("required_plugin")
        if not name:
            continue
        entry = plugin_index.setdefault(name, {"name": name, "unlocks_devices": 0,
                                               "url": d.get("url", "")})
        entry["unlocks_devices"] += 1
        if not entry["url"] and d.get("url"):
            entry["url"] = d["url"]
    plugins = [plugin_index[k] for k in sorted(plugin_index)]

    block_types = load_block_types()

    n_models = sum(len(v) for v in models.values())
    n_caps = len(capture_v1) + len(capture_v2)
    meta = {
        "coros_version": coros_version,
        "generated": datetime.date.today().isoformat(),
        "sources": {
            "device_list": DEVICE_LIST_URL,
            "manual": MANUAL_URL,
        },
        "counts": {
            "stock_models": n_models,
            "by_category": {k: len(v) for k, v in models.items()},
            "factory_captures": {"v1": len(capture_v1), "v2": len(capture_v2)},
            "plugins": len(plugins),
            "plugin_devices": len(plugin_devices),
            "block_type_schemas": len(block_types),
        },
        "scope": (
            "Full stock model catalog + factory captures + plugin devices, extracted "
            "verbatim from the official device list. Parameter schemas are provided for "
            "core block types only (see block_types); niche blocks are catalog-only in v1."
        ),
        "exclusions": [
            "Unreleased / announced devices (notReleased) are omitted.",
            "User Cortex Cloud captures are out of scope (only on-device factory "
            "captures are listed, under factory_captures).",
        ],
        "notes": [
            "Device names are exact as shown on-device; never paraphrase them in recipes.",
            "An empty/absent based_on means an original Neural DSP algorithm (not an "
            "emulation of specific real gear).",
            "block_types parameter schemas are hand-authored in data/block_types.yaml. "
            "The CorOS 4.0.0 manual documents block categories, routing, and "
            "splitter/mixer/IO parameters, but does NOT enumerate per-amp/effect knobs; "
            "those carry confidence marks and should be verified on-device / in Cortex "
            "Control. See each parameter's 'conf' and 'source'.",
            "plugin_devices require a paid Neural DSP plugin (see 'plugins'). The agent "
            "should only recommend a plugin device if the user owns the plugin — track "
            "ownership in data/user_plugins.yaml.",
        ],
    }

    doc = {
        "meta": meta,
        "block_types": block_types,
        "models": models,
        "factory_captures": factory_captures,
        "plugins": plugins,
        "plugin_devices": plugin_devices,
    }

    return doc


def write_doc(doc: dict, out: pathlib.Path = OUT) -> None:
    """Write the assembled doc to qc_models.yaml with the generated-file header."""
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "# Quad Cortex model knowledge base — CorOS %s\n"
        "# AUTO-GENERATED catalog (models / factory_captures / plugin_devices) via\n"
        "#   scripts/seed_models.py — do not hand-edit those sections.\n"
        "# block_types is hand-authored in data/block_types.yaml and merged in here.\n"
        % doc["meta"]["coros_version"]
    )
    with out.open("w", encoding="utf-8") as f:
        f.write(header)
        yaml.safe_dump(doc, f, sort_keys=False, allow_unicode=True, width=100)


def main() -> None:
    doc = build_doc()
    write_doc(doc)
    c = doc["meta"]["counts"]
    print(f"Wrote {OUT}")
    print(f"  stock models: {c['stock_models']} across {len(doc['models'])} categories")
    print(f"  factory captures: v1={c['factory_captures']['v1']} v2={c['factory_captures']['v2']}")
    print(f"  plugins: {c['plugins']} | plugin devices: {c['plugin_devices']}")
    print(f"  block_type schemas: {c['block_type_schemas']}")


if __name__ == "__main__":
    main()
