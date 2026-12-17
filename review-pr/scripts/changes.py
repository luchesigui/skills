#!/usr/bin/env python3
"""Render a conceptual change overview using selected hunks from a PR diff."""
import argparse
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gate import parse_diff


def render(concepts, diff_text):
    _, _, hunks_text = parse_diff(diff_text)
    out = ["### What changed", ""]
    for number, concept in enumerate(concepts, 1):
        out += [f"#### {number}. {concept['title']}", "", concept["summary"], ""]
        for file in concept.get("files", []):
            path = file.get("path")
            hunks = hunks_text.get(path)
            if hunks is None:
                continue
            selected = file.get("hunks")
            chosen = [(header, rows) for i, (header, rows) in enumerate(hunks, 1)
                      if selected is None or i in selected]
            if not chosen:
                continue
            raw = "\n".join("\n".join([header] + [line for _, line in rows])
                             for header, rows in chosen)
            out += [f"<details><summary>{html.escape(path)}</summary>", "", "```diff", raw,
                    "```", ""]
            if file.get("note"):
                out += [file["note"], ""]
            out += ["</details>", ""]
    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("json_path")
    ap.add_argument("--diff", required=True)
    ap.add_argument("--out")
    args = ap.parse_args()
    with open(args.json_path, encoding="utf-8") as f:
        concepts = json.load(f)
    with open(args.diff, encoding="utf-8", errors="replace") as f:
        result = render(concepts, f.read())
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
