#!/usr/bin/env python3
"""Check Flutter ARB translation files: missing or extra keys, different placeholders, empty and untranslated text.

  python check_arb.py lib/l10n [--template app_en.arb]
"""
import argparse
import json
import re
import sys
from pathlib import Path


def placeholders(s):
    """Names of the {arguments} in an ICU message, also inside plural and select branches."""
    out, i = set(), 0

    def message(depth):                          # reads text until the closing brace of this level
        nonlocal i
        while i < len(s):
            if s[i] == "{":
                i += 1
                argument()
            elif s[i] == "}" and depth:
                return
            i += 1

    def argument():                              # stands after "{", ends on the matching "}"
        nonlocal i
        m = re.compile(r"\s*(\w+)\s*").match(s, i)
        if not m:
            return
        out.add(m[1])
        i = m.end()
        kind = re.compile(r",\s*(plural|select|selectordinal)\s*,").match(s, i)
        while i < len(s) and s[i] != "}":
            if s[i] == "{" and kind:
                i += 1
                message(1)
            i += 1
    message(0)
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder")
    p.add_argument("--template")
    o = p.parse_args()
    files = sorted(Path(o.folder).glob("*.arb"))
    if len(files) < 2:
        sys.exit("ERROR: at least two .arb files are needed in " + o.folder)
    data, bad = {}, 0
    for f in files:
        def pairs(items, f=f):
            keys = [k for k, _ in items]
            for k in {k for k in keys if keys.count(k) > 1}:
                print(f"  {f.name}: '{k}' is defined twice")
                pairs.dup += 1
            return dict(items)
        pairs.dup = 0
        try:
            d = json.loads(f.read_text(encoding="utf-8-sig"), object_pairs_hook=pairs)
        except ValueError as e:
            sys.exit(f"ERROR: {f.name} is not valid JSON: {e}")
        bad += pairs.dup
        data[f.name] = {k: v for k, v in d.items() if not k.startswith("@")}
    base = o.template or next((f.name for f in files if f.stem.endswith("_en")), files[0].name)
    if base not in data:
        sys.exit(f"ERROR: template not found: {base}")
    T, notes = data[base], 0
    for name, d in data.items():
        if name == base:
            continue
        for k in sorted(set(T) - set(d)):
            print(f"  {name}: missing '{k}'")
            bad += 1
        for k in sorted(set(d) - set(T)):
            print(f"  {name}: '{k}' is not in {base}")
            bad += 1
        for k in sorted(set(T) & set(d)):
            if not str(d[k]).strip():
                print(f"  {name}: '{k}' is empty")
                bad += 1
            elif placeholders(T[k]) != placeholders(d[k]):
                print(f"  {name}: '{k}' placeholders {sorted(placeholders(d[k]))}, expected {sorted(placeholders(T[k]))}")
                bad += 1
            elif d[k] == T[k] and len(T[k].split()) > 3:
                print(f"  {name}: note: '{k}' is identical to {base}, maybe not translated")
                notes += 1
    print(f"{len(data)} languages, {len(T)} keys, {bad} problem(s), {notes} note(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
