#!/usr/bin/env python3
"""Extract the official Quad Cortex owner's manual to verbatim, searchable markdown.

The manual at https://neuraldsp.com/manual/quad-cortex is a Next.js page whose full
content is embedded as a Contentful Rich-Text AST inside the page's __NEXT_DATA__ JSON
blob. We pull that JSON and render the AST to GitHub-flavored markdown — this is faithful
(no summarization) and needs no HTML parsing or pandoc.

Output:
  references/qc-manual/qc-manual.md   (the manual, auto-generated — do not hand-edit)
  references/qc-manual/SOURCE.md      (version / provenance / fetch date)

Re-run to refresh against a new CorOS release. This is the seed of the Phase 2
user-invoked reference-update tool.
"""
from __future__ import annotations
import datetime
import json
import pathlib
import re
import sys

import requests

MANUAL_URL = "https://neuraldsp.com/manual/quad-cortex"
SUPPORT_URL = "https://support.neuraldsp.com/help/quad-cortex-user-manual"
UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
      "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

OUT_DIR = pathlib.Path(__file__).resolve().parent.parent / "references" / "qc-manual"


def fetch_manual() -> dict:
    r = requests.get(MANUAL_URL, headers=UA, timeout=60)
    r.raise_for_status()
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(.*?)</script>', r.text, re.S)
    if not m:
        sys.exit("Could not locate __NEXT_DATA__ in the manual page.")
    data = json.loads(m.group(1))
    return data["props"]["pageProps"]["manual"]


# --- Contentful Rich-Text -> markdown -------------------------------------------------

def render_inlines(nodes) -> str:
    return "".join(render_inline(n) for n in nodes)


def render_inline(n) -> str:
    nt = n.get("nodeType")
    if nt == "text":
        v = n.get("value", "")
        for mark in n.get("marks", []):
            t = mark.get("type")
            if t == "bold":
                v = f"**{v}**"
            elif t == "italic":
                v = f"_{v}_"
            # 'underline' has no markdown equivalent -> rendered plain
        return v
    if nt == "hyperlink":
        uri = n.get("data", {}).get("uri", "")
        return f"[{render_inlines(n.get('content', []))}]({uri})"
    if nt == "embedded-entry-inline":
        tgt = n.get("data", {}).get("target", {}) or {}
        return tgt.get("title", "") or ""
    # unknown inline -> fall back to its text content
    return render_inlines(n.get("content", [])) if isinstance(n.get("content"), list) else ""


def render_list_item(li, ordered, idx, off, indent) -> str:
    parts, nested = [], []
    for c in li.get("content", []):
        nt = c.get("nodeType")
        if nt == "paragraph":
            parts.append(render_inlines(c.get("content", [])).strip())
        elif nt in ("unordered-list", "ordered-list"):
            nested.append(render_block(c, off, indent + 1))
        else:
            parts.append(render_block(c, off, indent).strip())
    marker = f"{idx}. " if ordered else "- "
    line = "  " * indent + marker + " ".join(p for p in parts if p)
    for nb in nested:
        line += "\n" + nb.rstrip("\n")
    return line


def render_block(n, off=1, indent=0) -> str:
    nt = n.get("nodeType")
    if nt == "document":
        return "\n".join(b for b in (render_block(c, off, indent)
                                     for c in n.get("content", [])) if b)
    if nt and nt.startswith("heading-"):
        lvl = min(int(nt.split("-")[1]) + off, 6)
        return "#" * lvl + " " + render_inlines(n.get("content", [])) + "\n"
    if nt == "paragraph":
        t = render_inlines(n.get("content", [])).strip()
        return (t + "\n") if t else ""
    if nt == "hr":
        return "---\n"
    if nt in ("unordered-list", "ordered-list"):
        ordered = nt == "ordered-list"
        items = [render_list_item(li, ordered, i, off, indent)
                 for i, li in enumerate(n.get("content", []), 1)]
        return "\n".join(items) + "\n"
    if nt == "embedded-asset-block":
        tgt = n.get("data", {}).get("target", {}) or {}
        url = (tgt.get("file", {}) or {}).get("url", "")
        if url.startswith("//"):
            url = "https:" + url
        title = tgt.get("title") or tgt.get("description") or "figure"
        return f"![{title}]({url})\n"
    if nt in ("embedded-entry-block", "embedded-entry-inline"):
        tgt = n.get("data", {}).get("target", {}) or {}
        label = tgt.get("title") or tgt.get("contentType") or "embedded entry"
        return f"> _[embedded: {label}]_\n"
    # unknown block -> best-effort text
    return render_inlines(n.get("content", [])) if isinstance(n.get("content"), list) else ""


# --- assemble -------------------------------------------------------------------------

def slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def build_markdown(manual: dict, fetched: str) -> str:
    title = manual.get("title", "Quad Cortex User Manual")
    chapters = manual.get("chapters", [])
    out = [f"# {title}\n"]
    out.append(
        "> Auto-generated from the official manual — **do not hand-edit**; "
        "regenerate with `scripts/seed_manual.py`.  \n"
        f"> Source: {MANUAL_URL} · CMS updatedAt: {manual.get('updatedAt', '?')} · "
        f"Extracted: {fetched}\n"
    )
    # Table of contents
    toc = ["## Table of Contents\n"]
    for ch in chapters:
        toc.append(f"- {ch.get('title', '')}")
        for sec in ch.get("sections", []):
            toc.append(f"  - {sec.get('title', '')}")
    out.append("\n".join(toc) + "\n")

    for ch in chapters:
        out.append(f"## {ch.get('title', '')}\n")
        preface = ch.get("preface")
        if preface:
            body = render_block(preface, off=1)
            if body.strip():
                out.append(body)
        for sec in ch.get("sections", []):
            out.append(f"### {sec.get('title', '')}\n")
            content = sec.get("content")
            if content:
                body = render_block(content, off=1)
                if body.strip():
                    out.append(body)
    return "\n".join(out).rstrip() + "\n"


def build_source(manual: dict, fetched: str) -> str:
    return (
        "# Quad Cortex Manual — Source & Version\n\n"
        f"- **Manual title:** {manual.get('title', '?')}\n"
        "- **CorOS version covered:** 4.0.0\n"
        "- **Current firmware at ingestion:** CorOS 4.0.1 "
        "(bug-fix release; no model/parameter changes vs 4.0.0)\n"
        f"- **Source URL:** {MANUAL_URL}\n"
        f"- **CMS updatedAt:** {manual.get('updatedAt', '?')}\n"
        f"- **Fetched / extracted:** {fetched}\n"
        "- **Extraction method:** `scripts/seed_manual.py` "
        "(renders the page's Contentful rich-text JSON to markdown — verbatim, no summarization)\n"
        f"- **Provenance / support page:** {SUPPORT_URL}\n\n"
        "> `qc-manual.md` is auto-generated. Do not hand-edit; regenerate via "
        "`scripts/seed_manual.py` whenever a new CorOS release lands.\n"
    )


def main() -> None:
    fetched = datetime.date.today().isoformat()
    manual = fetch_manual()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    md = build_markdown(manual, fetched)
    (OUT_DIR / "qc-manual.md").write_text(md, encoding="utf-8")
    (OUT_DIR / "SOURCE.md").write_text(build_source(manual, fetched), encoding="utf-8")
    n_ch = len(manual.get("chapters", []))
    n_sec = sum(len(c.get("sections", [])) for c in manual.get("chapters", []))
    print(f"Wrote {OUT_DIR/'qc-manual.md'} — {len(md):,} chars, "
          f"{md.count(chr(10))+1:,} lines, {n_ch} chapters, {n_sec} sections.")
    print(f"Wrote {OUT_DIR/'SOURCE.md'}")


if __name__ == "__main__":
    main()
