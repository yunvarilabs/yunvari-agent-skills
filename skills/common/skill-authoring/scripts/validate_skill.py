#!/usr/bin/env python3
"""Validate skills against the Agent Skills specification (https://agentskills.io/specification).

  python validate_skill.py SKILL_FOLDER...        a folder that contains SKILL.md, or a folder of skills
"""
import re
import sys
from pathlib import Path

FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def frontmatter(text):
    """(data, body, error). Uses PyYAML when present, otherwise a strict reader for the simple subset skills need."""
    m = re.match(r"---\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|$)(.*)", text, re.S)
    if not m:
        return {}, text, "SKILL.md must start with YAML frontmatter between --- lines"
    try:
        import yaml
        try:
            d = yaml.safe_load(m[1])
        except yaml.YAMLError as e:
            return {}, m[2], "invalid YAML: " + " ".join(str(e).split())
        return (d, m[2], None) if isinstance(d, dict) else ({}, m[2], "the frontmatter must be a mapping")
    except ImportError:
        pass
    d, parent = {}, None
    lines = m[1].splitlines()
    while lines:
        line = lines.pop(0)
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        k = re.match(r"(\s*)([\w-]+):(?:\s+(.*))?$", line)
        if not k:
            return {}, m[2], f"cannot read this line without PyYAML: {line.strip()[:60]}"
        v = (k[3] or "").strip()
        if re.fullmatch(r"[>|]-?", v):  # block text: ">" joins its lines, "|" keeps them
            block = []
            while lines and (not lines[0].strip() or len(lines[0]) - len(lines[0].lstrip()) > len(k[1])):
                block.append(lines.pop(0).strip())
            text = "\n".join(block).strip("\n")
            if v[0] == ">":
                text = re.sub(r"\n+", lambda n: " " if len(n[0]) == 1 else n[0][1:], text)
            v = text + ("\n" if lines and not v.endswith("-") else "")
            (d[parent] if k[1] and isinstance(d.get(parent), dict) else d)[k[2]] = v
            continue
        if v[:1] in "\"'" and v[:1]:
            if len(v) < 2 or v[-1] != v[0]:
                return {}, m[2], f"unclosed quote: {k[2]}"
            v = v[1:-1].replace('\\"', '"') if v[0] == '"' else v[1:-1].replace("''", "'")
        elif ": " in v or " #" in v:
            return {}, m[2], f"{k[2]}: quote the value, it contains ': ' or ' #'"
        if k[1]:
            if not isinstance(d.get(parent), dict):
                return {}, m[2], f"unexpected indentation: {k[2]}"
            d[parent][k[2]] = v
        else:
            parent, d[k[2]] = k[2], v if k[3] else {}
    return d, m[2], None


def validate(folder):
    """(errors, warnings)"""
    folder, E, W = Path(folder), [], []
    f = folder / "SKILL.md"
    if not f.is_file():
        return ["SKILL.md is missing"], []
    try:
        text = f.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ["SKILL.md is not UTF-8"], []
    d, body, err = frontmatter(text)
    if err:
        return [err], []
    name, desc = d.get("name"), d.get("description")
    if not isinstance(name, str) or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name) or len(name) > 64:
        E.append("name: 1-64 lowercase letters, numbers and single hyphens")
    elif name != folder.name:
        E.append(f"name '{name}' differs from the folder name '{folder.name}'")
    if not isinstance(desc, str) or not 1 <= len(desc.strip()) <= 1024:
        E.append("description: 1-1024 characters are required")
    elif len(desc) < 60 or not re.search(r"(?i)\buse\b|when|whenever", desc):
        W.append("description should say what the skill does and when to use it")
    if "compatibility" in d and not (isinstance(d["compatibility"], str) and 1 <= len(d["compatibility"]) <= 500):
        E.append("compatibility: 1-500 characters")
    md = d.get("metadata", {})
    if not isinstance(md, dict) or not all(isinstance(v, str) for v in md.values()):
        E.append("metadata: must map text to text (quote numbers)")
    extra = set(d) - FIELDS
    if extra:
        W.append("fields outside the specification: " + ", ".join(sorted(extra)))
    if not body.strip():
        E.append("the instructions are empty")
    lines = text.count("\n") + 1
    if lines > 500:
        W.append(f"SKILL.md has {lines} lines; move details to references/ (limit 500)")
    for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s#]+)", re.sub(r"```.*?```", "", body, flags=re.S)):
        if not (folder / link).exists():
            E.append(f"broken link: {link}")
    for ref in set(re.findall(r"\bscripts/[\w./-]+\.\w+", body)):
        if not (folder / ref).exists():
            E.append(f"script not found: {ref}")
    return E, W


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    todo = []
    for a in map(Path, sys.argv[1:]):
        todo += [a] if (a / "SKILL.md").exists() else sorted({p.parent for p in a.rglob("SKILL.md")}) or [a]
    bad = 0
    for s in todo:
        E, W = validate(s)
        bad += bool(E)
        print(f"{'FAIL' if E else 'OK  '} {s.name}")
        for x in E:
            print("     error:", x)
        for x in W:
            print("     warning:", x)
    print(f"{len(todo)} skill(s), {bad} with errors")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
