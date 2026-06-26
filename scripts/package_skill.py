#!/usr/bin/env python3
"""Build a clean Agent Skill ZIP for uploading to Claude (Desktop / iOS / web).

Claude Code uses this repo directly (via ~/.claude/skills symlink). The Claude apps need the skill
uploaded to your account (Settings → Customize → Skills, with Code execution enabled) — a separate
store that syncs across web/desktop/iOS. This packages SKILL.md + the bundled data, references, and
scripts into dist/quad-cortex-preset-agent.zip, leaving out local/dev cruft (.venv, .git, recipes/,
tests/, the brief, etc.). Re-run after changes and re-upload to refresh the app version.

Usage:
  python scripts/package_skill.py          # dist/quad-cortex-preset-agent.zip (skill folder at root)
  python scripts/package_skill.py --flat    # SKILL.md at the ZIP root (no wrapper folder)
"""
from __future__ import annotations
import pathlib
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILL_NAME = "quad-cortex-preset-agent"
DIST = ROOT / "dist"

# Explicit include-list (top-level entries) — everything else is left out by construction.
INCLUDE = ["SKILL.md", "data", "references", "scripts", "requirements.txt", "CHANGELOG.md", "LICENSE"]
EXCLUDE_DIRS = {"__pycache__"}
EXCLUDE_NAMES = {".DS_Store"}
EXCLUDE_SUFFIXES = {".pyc"}


def iter_files():
    for top in INCLUDE:
        p = ROOT / top
        if not p.exists():
            print(f"  (skipping missing: {top})")
            continue
        candidates = [p] if p.is_file() else sorted(x for x in p.rglob("*") if x.is_file())
        for f in candidates:
            if EXCLUDE_DIRS & set(f.parts) or f.name in EXCLUDE_NAMES or f.suffix in EXCLUDE_SUFFIXES:
                continue
            yield f


def main(argv: list[str]) -> int:
    flat = "--flat" in argv
    files = list(iter_files())
    if not any(f.name == "SKILL.md" for f in files):
        print("ERROR: SKILL.md not found — aborting.", file=sys.stderr)
        return 1

    DIST.mkdir(exist_ok=True)
    out = DIST / f"{SKILL_NAME}.zip"
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            z.write(f, rel if flat else f"{SKILL_NAME}/{rel}")

    kb = out.stat().st_size / 1024
    layout = "SKILL.md at ZIP root" if flat else f"{SKILL_NAME}/ at ZIP root"
    print(f"Wrote {out}  ({kb:.0f} KB, {len(files)} files, {layout})")
    print("\nUpload to Claude (Desktop / iOS / web):")
    print("  1. Settings → Capabilities → enable Code execution")
    print("  2. Settings → Customize → Skills → Upload → choose this ZIP")
    print("  3. It syncs to your account across web, desktop, and iOS.")
    print("Note: rig research + the recipe validator work in-app; the reference-update tool")
    print("      (update_reference.py) needs network, so run that in Claude Code.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
