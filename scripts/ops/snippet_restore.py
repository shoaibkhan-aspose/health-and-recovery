"""Restore broken code samples in translations from the English post, keeping the translated comments.

The translation agent wraps every code sample in <!--[CODE_SNIPPET_START]--> … <!--[CODE_SNIPPET_END]--> (or the
COMPLETE_ variant). When the model splits a sample (a stray ``` closes it early, a ```java reopens it later, a
closing brace moves), the code renders partly as text. This tool pairs the translation's marker regions with the
English post's, in order, and replaces each broken region (not exactly one fence pair, or a different language tag)
with the English region. The translation's own comment lines (// or #, in order) are put back when their number
equals the English comment count, so translated comments survive; otherwise the English comments stay.

A missing START marker before a fenced block whose END marker exists is added first (seen in fa/pt).

    .venv/bin/python scripts/ops/snippet_restore.py <post folder> <lang>… [--write]

Checks after the repair: marker pairs and fence count equal the English post's; core.audit.repo.fence_problems empty.
"""
import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
from core.audit.repo import fence_count, fence_problems  # noqa: E402

START = re.compile(r"^\s*<!--\[(COMPLETE_)?CODE_SNIPPET_START\]-->\s*$")
END = re.compile(r"^\s*<!--\[(COMPLETE_)?CODE_SNIPPET_END\]-->\s*$")
FENCE = re.compile(r"^\s*```(\S*)\s*$")
FM = re.compile(r"^---\s*\n.*?\n---\s*\n", re.S)
COMMENT = re.compile(r"^(\s*)(//|#)\s?(.*)$")
INLINE = re.compile(r"^(.*?\S.*?)(\s+//\s?)(.*)$")


def regions(lines: list[str]) -> list[tuple[int, int]]:
    """(start marker index, end marker index) pairs, in order; START may be missing (-1) for the first unmatched END."""
    out, open_at = [], None
    for i, line in enumerate(lines):
        if START.match(line):
            open_at = i
        elif END.match(line):
            out.append((open_at if open_at is not None else -1, i))
            open_at = None
    return out


def fences(seg: list[str]) -> list[str]:
    return [m.group(1) for line in seg if (m := FENCE.match(line))]


def comments(seg: list[str]) -> list[str]:
    out = []
    for line in seg:
        if FENCE.match(line):
            continue
        if m := COMMENT.match(line):
            out.append(m.group(3))
        elif (m := INLINE.match(line)) and '"' not in m.group(1)[-3:] and "http" not in m.group(1):
            out.append(m.group(3))
    return out


def put_comments(seg: list[str], texts: list[str]) -> list[str]:
    it, out = iter(texts), []
    for line in seg:
        if FENCE.match(line):
            out.append(line)
        elif m := COMMENT.match(line):
            out.append(f"{m.group(1)}{m.group(2)} {next(it)}")
        elif (m := INLINE.match(line)) and '"' not in m.group(1)[-3:] and "http" not in m.group(1):
            out.append(f"{m.group(1)}{m.group(2)}{next(it)}")
        else:
            out.append(line)
    return out


def fix_missing_start(lines: list[str], en_lines: list[str]) -> list[str]:
    """Add a START marker where an END marker has no START: before the last opening fence that follows the
    previous region (the English post has the marker there)."""
    regs = regions(lines)
    for s, e in regs:
        if s != -1:
            continue
        prev_end = max([pe for _, pe in regs if pe < e] + [-1])
        opens = [i for i in range(prev_end + 1, e) if (m := FENCE.match(lines[i])) and m.group(1)]
        if not opens:
            return lines
        i = opens[0]
        kind = "COMPLETE_" if lines[e].strip().startswith("<!--[COMPLETE_") else ""
        indent = re.match(r"^\s*", lines[i]).group(0)
        return fix_missing_start(lines[:i] + [f"{indent}<!--[{kind}CODE_SNIPPET_START]-->"] + lines[i:], en_lines)
    return lines


def repair(text: str, en_text: str) -> tuple[str, list[str]]:
    fm = FM.match(text).group(0)
    lines = text[len(fm):].split("\n")
    en_lines = en_text[FM.match(en_text).end():].split("\n")
    notes = []
    fixed = fix_missing_start(lines, en_lines)
    if fixed != lines:
        notes.append("START marker added")
        lines = fixed
    tr, en = regions(lines), regions(en_lines)
    if len(tr) != len(en) or any(s == -1 for s, _ in tr):
        raise ValueError(f"marker regions {len(tr)} vs English {len(en)}")
    out, last = [], 0
    for (ts, te), (es, ee) in zip(tr, en, strict=True):
        seg, en_seg = lines[ts + 1:te], en_lines[es + 1:ee]
        out += lines[last:ts + 1]
        if fences(seg) == fences(en_seg) and len(fences(seg)) == 2:
            out += seg
        else:
            tc, ec = comments(seg), comments(en_seg)
            new = put_comments(en_seg, tc) if len(tc) == len(ec) else en_seg
            kept = "translated comments kept" if new is not en_seg and ec else "English comments"
            notes.append(f"line {ts + 1}: sample restored ({kept})")
            out += new
        last = te
    out += lines[last:]
    return fm + "\n".join(out), notes


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("post")
    ap.add_argument("langs", nargs="+")
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    post = Path(a.post)
    en_text = (post / "index.md").read_text()
    en_body = en_text[FM.match(en_text).end():]
    for lang in a.langs:
        f = post / f"index.{lang}.md"
        text = f.read_text()
        try:
            new, notes = repair(text, en_text)
        except ValueError as err:
            print(f"left  {lang}: {err}")
            continue
        body = new[FM.match(new).end():]
        ok = (fence_count(body) == fence_count(en_body) and not fence_problems(body)
              and len(regions(body.split("\n"))) == len(regions(en_body.split("\n"))))
        print(f"{'fix ' if ok else 'FAIL'}  {lang}: {'; '.join(notes) or 'nothing to do'}; fences {fence_count(body)}"
              f"/{fence_count(en_body)}, problems {fence_problems(body)[:2]}")
        if ok and a.write and new != text:
            f.write_text(new)


if __name__ == "__main__":
    main()
