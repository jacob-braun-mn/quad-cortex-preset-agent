#!/usr/bin/env python3
"""User-invoked reference-update tool — keep the knowledge base current (report-then-confirm).

Re-fetches the official device list + manual, diffs them against the committed reference files,
and **reports** what changed. It writes nothing unless you pass --apply, and even then it only
touches the auto-generated reference files — never the curated ones (block_types.yaml,
gear-mapping.md, tone-design.md), which it flags for manual review instead.

Usage (run with the project venv so PyYAML is available):
  .venv/bin/python scripts/update_reference.py            # report (dry run; writes nothing)
  .venv/bin/python scripts/update_reference.py --check     # quick version-only comparison
  .venv/bin/python scripts/update_reference.py --apply      # apply updates after reviewing the report

Reuses scripts/seed_models.py (build_doc/write_doc) and scripts/seed_manual.py.
"""
from __future__ import annotations
import datetime
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import seed_models  # noqa: E402
import seed_manual  # noqa: E402

try:
    import yaml  # noqa: E402
except ModuleNotFoundError:
    sys.exit("PyYAML is required. Run with the project venv, e.g.:\n"
             "  .venv/bin/python scripts/update_reference.py")

ROOT = pathlib.Path(__file__).resolve().parent.parent
QC_MODELS = ROOT / "data" / "qc_models.yaml"
USER_PLUGINS = ROOT / "data" / "user_plugins.yaml"
MANUAL_DIR = ROOT / "references" / "qc-manual"
CHANGELOG = ROOT / "CHANGELOG.md"


def vtuple(s: str) -> tuple:
    nums = re.findall(r"\d+", s or "")
    return tuple(int(n) for n in nums[:3]) or (0,)


def flat_models(doc: dict) -> dict[str, dict]:
    """All stock models as {name: {category, based_on}}."""
    out = {}
    for cat, items in doc.get("models", {}).items():
        for m in items:
            out[m["name"]] = {"category": cat, "based_on": m.get("based_on", "")}
    return out


def detect_versions(cand_doc: dict, manual_obj: dict) -> dict:
    m = re.search(r"\d+\.\d+\.\d+", manual_obj.get("title", ""))
    title_ver = m.group(0) if m else None
    max_model = max((vtuple(mm.get("added_in_coros", "")) for cat in cand_doc.get("models", {}).values()
                     for mm in cat), default=(0,))
    return {"manual_version": title_ver,
            "manual_updated_at": manual_obj.get("updatedAt", "?"),
            "max_model_coros": ".".join(map(str, max_model))}


def diff(cur: dict, cand: dict) -> dict:
    cm, dm = flat_models(cur), flat_models(cand)
    cur_names, cand_names = set(cm), set(dm)
    renamed = []
    for cat in cand.get("models", {}).values():
        for e in cat:
            pn = e.get("previous_name")
            if pn and pn in cur_names and e["name"] not in cur_names:
                renamed.append((pn, e["name"]))
    renamed_old = {a for a, _ in renamed}
    renamed_new = {b for _, b in renamed}
    added = sorted(cand_names - cur_names - renamed_new)
    removed = sorted(cur_names - cand_names - renamed_old)
    changed = sorted(n for n in (cur_names & cand_names) if cm[n]["based_on"] != dm[n]["based_on"])
    cur_plugs = {p["name"] for p in cur.get("plugins", [])}
    cand_plugs = {p["name"] for p in cand.get("plugins", [])}
    return {
        "added": added, "removed": removed, "renamed": renamed, "changed": changed,
        "plugins_added": sorted(cand_plugs - cur_plugs),
        "plugins_removed": sorted(cur_plugs - cand_plugs),
        "cap_v1": (len(cur.get("factory_captures", {}).get("neural_capture_v1", [])),
                   len(cand.get("factory_captures", {}).get("neural_capture_v1", []))),
        "cap_v2": (len(cur.get("factory_captures", {}).get("neural_capture_v2", [])),
                   len(cand.get("factory_captures", {}).get("neural_capture_v2", []))),
    }


def _show(label: str, items, limit: int = 25) -> None:
    if not items:
        return
    shown = ", ".join(str(i) for i in items[:limit])
    more = f" … (+{len(items) - limit} more)" if len(items) > limit else ""
    print(f"  {label} ({len(items)}): {shown}{more}")


def report(cur: dict, cand: dict, ver: dict) -> dict:
    d = diff(cur, cand)
    cur_ver = cur.get("meta", {}).get("coros_version", "?")
    print(f"\nCurrent reference: CorOS {cur_ver}")
    print(f"Detected live:     manual {ver['manual_version']} (updated {ver['manual_updated_at']}); "
          f"models current to CorOS {ver['max_model_coros']}")
    print("\n--- Model catalog diff ---")
    _show("added", d["added"]); _show("removed", d["removed"])
    _show("renamed", [f"{a} → {b}" for a, b in d["renamed"]])
    _show("changed (based_on)", d["changed"])
    _show("plugins added", d["plugins_added"]); _show("plugins removed", d["plugins_removed"])
    if d["cap_v1"][0] != d["cap_v1"][1] or d["cap_v2"][0] != d["cap_v2"][1]:
        print(f"  factory captures: v1 {d['cap_v1'][0]}→{d['cap_v1'][1]}, "
              f"v2 {d['cap_v2'][0]}→{d['cap_v2'][1]}")
    changes = (d["added"] or d["removed"] or d["renamed"] or d["changed"]
               or d["plugins_added"] or d["plugins_removed"])
    if not changes:
        print("  (no catalog changes)")
    if d["added"] or d["plugins_added"]:
        print("\n⚠  Curated files are NOT auto-updated. After --apply, review:")
        print("   • references/gear-mapping.md (new gear → QC mappings)")
        print("   • data/block_types.yaml (parameter schemas for any new block category)")
    return d


def reconcile_user_plugins(cand: dict) -> int:
    """Add newly-compatible plugins as owned:false; preserve existing ownership. Returns # added."""
    text = USER_PLUGINS.read_text(encoding="utf-8")
    existing = {p["name"]: bool(p.get("owned"))
                for p in (yaml.safe_load(text) or {}).get("owned_plugins", [])}
    cand_names = [p["name"] for p in cand.get("plugins", [])]
    ordered = cand_names + [n for n in existing if n not in cand_names]  # keep any dropped ones
    added = [n for n in cand_names if n not in existing]
    head = text.split("owned_plugins:")[0].rstrip() + "\n\n"
    lines = ["owned_plugins:"]
    for n in ordered:
        lines.append(f'  - {{name: "{n}", owned: {str(existing.get(n, False)).lower()}}}')
    USER_PLUGINS.write_text(head + "\n".join(lines) + "\n", encoding="utf-8")
    return len(added)


def append_changelog(cur_ver: str, ver: dict, d: dict, n_plugins: int) -> None:
    today = datetime.date.today().isoformat()
    entry = [
        f"## {today} — Reference update (CorOS {cur_ver} → {ver['manual_version']})",
        "",
        f"- Models: +{len(d['added'])} / -{len(d['removed'])}, {len(d['renamed'])} renamed, "
        f"{len(d['changed'])} changed.",
        f"- Plugins: +{len(d['plugins_added'])} (added {n_plugins} to user_plugins.yaml). "
        f"Manual updated {ver['manual_updated_at']}.",
        "",
    ]
    text = CHANGELOG.read_text(encoding="utf-8")
    m = re.search(r"^## ", text, re.M)
    insert = "\n".join(entry) + "\n"
    CHANGELOG.write_text(text[:m.start()] + insert + text[m.start():] if m else text + "\n" + insert,
                         encoding="utf-8")


def main(argv: list[str]) -> int:
    mode = "apply" if "--apply" in argv else "check" if "--check" in argv else "report"
    cur = yaml.safe_load(QC_MODELS.read_text(encoding="utf-8"))
    cur_ver = cur.get("meta", {}).get("coros_version", "?")

    manual_obj = seed_manual.fetch_manual()
    if mode == "check":
        title_ver = re.search(r"\d+\.\d+\.\d+", manual_obj.get("title", ""))
        title_ver = title_ver.group(0) if title_ver else "?"
        newer = vtuple(title_ver) > vtuple(cur_ver)
        print(f"Current: CorOS {cur_ver}  |  Live manual: {title_ver} "
              f"(updated {manual_obj.get('updatedAt', '?')})")
        print("→ Newer version available." if newer else "→ Up to date.")
        return 0

    cand = seed_models.build_doc()
    ver = detect_versions(cand, manual_obj)
    d = report(cur, cand, ver)

    if mode == "report":
        print("\n(report only — nothing written. Re-run with --apply to update.)")
        return 0

    # --- apply ---
    detected = ver["manual_version"] or cur_ver
    cand["meta"]["coros_version"] = detected
    seed_models.write_doc(cand)
    today = datetime.date.today().isoformat()
    (MANUAL_DIR / "qc-manual.md").write_text(seed_manual.build_markdown(manual_obj, today), encoding="utf-8")
    (MANUAL_DIR / "SOURCE.md").write_text(seed_manual.build_source(manual_obj, today), encoding="utf-8")
    n_plugins = reconcile_user_plugins(cand)
    append_changelog(cur_ver, ver, d, n_plugins)
    print(f"\nApplied. Updated qc_models.yaml (CorOS {detected}), manual, SOURCE.md, "
          f"user_plugins.yaml (+{n_plugins}), CHANGELOG.md.")
    print("Review the curated files flagged above, then commit.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
