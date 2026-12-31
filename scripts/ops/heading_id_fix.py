"""Repair miswritten heading ids in translations ({# id}, {##id}, {(#id)}, a translated id with spaces …).

The right id is the English post's: first the broken id with spaces, # and brackets removed if the English post has
that id; else the English heading id at the same position among the post's headings (same count of headings needed).
A heading with no safe match is left and listed.

    .venv/bin/python scripts/ops/heading_id_fix.py <repo> [--write]
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from core.audit.repo import heading_id_broken  # noqa: E402

FM = re.compile(r"^---\s*\n.*?\n---\s*\n", re.S)
HEAD = re.compile(r"^#{1,6} ")
ID_TAIL = re.compile(r"\s*\{[^{}]*#[^{}]*\}\s*$")


def headings(body: str) -> list[str]:
    out, inside = [], False
    for ln in body.split("\n"):
        if re.match(r"^\s*```", ln):
            inside = not inside
        elif not inside and HEAD.match(ln):
            out.append(ln)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    fixed = left = 0
    for f in sorted(Path(a.repo, "content").rglob("index.*.md")):
        text = f.read_text()
        m = FM.match(text)
        if not m or not heading_id_broken(text[m.end():]):
            continue
        en = f.parent / "index.md"
        en_text = en.read_text() if en.exists() else ""
        en_heads = headings(en_text[FM.match(en_text).end():]) if FM.match(en_text) else []
        en_ids = [re.search(r"\{#([^\s{}()#]+)\}\s*$", h) for h in en_heads]
        en_set = {x.group(1) for x in en_ids if x}
        body = text[m.end():]
        tr_heads = headings(body)
        lines, inside, k = body.split("\n"), False, -1
        for i, ln in enumerate(lines):
            if re.match(r"^\s*```", ln):
                inside = not inside
                continue
            if inside or not HEAD.match(ln):
                continue
            k += 1
            if not heading_id_broken(ln):
                continue
            raw = re.search(r"\{([^{}]*)\}\s*$", ln).group(1)
            cand = re.sub(r"[\s#()]", "", raw)
            new = cand if cand in en_set else None
            if new is None and len(tr_heads) == len(en_heads) and en_ids[k]:
                new = en_ids[k].group(1)
            rel = f.relative_to(a.repo)
            if new is None:
                left += 1
                print(f"left  {rel}: {ln.strip()[:100]}")
                continue
            lines[i] = ID_TAIL.sub("", ln) + f" {{#{new}}}"
            fixed += 1
            print(f"fix   {rel}: {{{raw}}} -> {{#{new}}}")
        if a.write:
            f.write_text(text[:m.end()] + "\n".join(lines))
    print(f"{fixed} fixed, {left} left")


if __name__ == "__main__":
    main()
