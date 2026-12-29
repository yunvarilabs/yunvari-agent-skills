#!/usr/bin/env python3
"""Generate manifest.json, skills-lock.json, the skill LICENSE copies, THIRD_PARTY_NOTICES.md and the catalogue in both READMEs.

  python tools/build_manifest.py            write
  python tools/build_manifest.py --check    fail if something is out of date (used in CI)
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "installer"), str(ROOT / "skills/common/skill-authoring/scripts")]
from validate_skill import frontmatter  # noqa: E402
from yas import PACKAGES, tree, tree_hash  # noqa: E402

VERSION = (ROOT / "VERSION").read_text().strip()
REPO = "https://github.com/YunvariLabs/yunvari-agent-skills"
CHECK, stale = "--check" in sys.argv, []


def write(path, text):
    p = ROOT / path
    old = p.read_bytes().replace(b"\r\n", b"\n").decode("utf-8") if p.exists() else None
    if old != text:
        stale.append(str(path))
        if not CHECK:
            p.write_bytes(text.encode("utf-8"))


def dumps(d):
    return json.dumps(d, indent=2, ensure_ascii=False) + "\n"


def replace_block(path, name, body):
    t = (ROOT / path).read_text(encoding="utf-8")
    a, b = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    if a not in t:
        sys.exit(f"{path}: marker {a} is missing")
    write(path, t[:t.index(a) + len(a)] + "\n" + body + "\n" + t[t.index(b):])


def main():
    third = json.loads((ROOT / "manifests/third-party.json").read_text(encoding="utf-8"))
    tests = json.loads((ROOT / "manifests/test-status.json").read_text(encoding="utf-8"))
    mit, skills, lock = (ROOT / "LICENSE").read_text(encoding="utf-8"), [], {}
    for f in sorted((ROOT / "skills").rglob("SKILL.md")):
        d, rel = f.parent, f.parent.relative_to(ROOT)
        name, package = d.name, rel.parts[1]
        fm, _, err = frontmatter(f.read_text(encoding="utf-8"))
        if err:
            sys.exit(f"{rel}: {err}")
        if name in lock:
            sys.exit(f"duplicate skill name: {name}")
        t = third.get(name)
        if t is None:
            write(rel / "LICENSE", mit)
        elif not list(d.glob("LICENSE*")):
            sys.exit(f"{name}: licence file is missing")
        md = fm.get("metadata", {})
        test = tests["skills"].get(name, tests["third_party"] if t else tests["default"])
        s = {"name": name, "package": package, "group": rel.parts[2] if len(rel.parts) == 4 else None, "path": rel.as_posix(),
             "version": t["version"] if t else md["version"], "description": fm["description"], "origin": "third-party" if t else "original",
             "author": t["author"] if t else md["author"], "license": t["license"] if t else fm["license"],
             "source": t["source"] if t else REPO, "commit": t["commit"] if t else None, "modified": t["modified"] if t else None,
             "requires": t["requires"] if t else md.get("requires", "").split(), "platforms": "see adapters/platforms.json",
             "os": test["os"], "tests": test["tests"]}
        skills.append(s)
        lock[name] = {"version": s["version"], "source": s["source"], "commit": s["commit"], "license": s["license"]}
    unused = set(third) - set(lock)
    if unused:
        sys.exit(f"third-party.json names missing skills: {unused}")
    for s in skills:                             # after the LICENSE copies exist
        lock[s["name"]]["sha256"] = tree_hash(tree(ROOT / s["path"]))
    skills.sort(key=lambda s: (list(PACKAGES).index(s["package"]), s["path"]))
    write("manifest.json", dumps({"schema": 1, "name": "yunvari-agent-skills", "version": VERSION, "repository": REPO, "license": "MIT",
                                  "counts": {"total": len(skills), "original": sum(s["origin"] == "original" for s in skills),
                                             "third_party": len(third)}, "skills": skills}))
    write(".claude-plugin/marketplace.json", dumps({
        "name": "yunvari-labs", "owner": {"name": "Yunvari Labs", "url": REPO.rsplit("/", 1)[0]},
        "metadata": {"description": "Agent Skills for video, mobile, web and general software work", "version": VERSION},
        "plugins": [{"name": "yunvari-" + p.split("-")[0], "source": "./", "strict": False, "version": VERSION, "license": "MIT AND Apache-2.0",
                     "description": f"{title} skills: " + ", ".join(s["name"] for s in skills if s["package"] == p), "homepage": REPO,
                     "skills": [f"./{s['path']}" for s in skills if s["package"] == p]} for p, title in PACKAGES.items()]}))
    write("skills-lock.json", dumps({"schema": 1, "library_version": VERSION, "hash": "sha256 over sorted 'path:sha256' lines, text files with LF",
                                     "skills": dict(sorted(lock.items()))}))
    n = ["# Third-party notices", "", "These skills were written by other people. Their licence text stays inside each skill folder. "
         "They are not works of Yunvari Labs.", ""]
    for k, t in third.items():
        path = next(s["path"] for s in skills if s["name"] == k)
        lf = next((ROOT / path).glob("LICENSE*")).name
        n += [f"## {k}", "", f"- Author: {t['author']}", f"- Source: {t['source']} (commit `{t['commit']}`, version {t['version']})",
              f"- Licence: {t['license']} ([text]({path}/{lf}))", f"- Changes: {t.get('changes', 'none')}"] + ([f"- Note: {t['note']}"] if "note" in t else []) + [""]
    write("THIRD_PARTY_NOTICES.md", "\n".join(n) + (ROOT / "manifests/other-credits.md").read_text(encoding="utf-8"))
    for file, head, orig in (("README.md", "| Skill | What it does | Origin |", "original"), ("README.tr.md", "| Skill | Ne yapar (İngilizce özgün açıklama) | Kaynak |", "özgün")):
        out = []
        for p, title in PACKAGES.items():
            S = [s for s in skills if s["package"] == p]
            out += [f"### {title} ({len(S)})", "", head, "|---|---|---|"]
            for s in S:
                first = re.split(r"(?<=[a-z0-9)])\.\s|\s(?:Use|Triggers)\s(?=when|for|before|after|it|this|on|whenever)", s["description"].replace("|", "/"))[0].rstrip(". ")
                first = first if len(first) < 210 else first[:200].rsplit(" ", 1)[0] + " …"
                out.append(f"| [`{s['name']}`]({s['path']}/SKILL.md) | {first} | {orig if s['origin'] == 'original' else s['author'] + ', ' + s['license']} |")
            out.append("")
        replace_block(file, "catalogue", "\n".join(out).rstrip())
    plats = json.loads((ROOT / "adapters/platforms.json").read_text(encoding="utf-8"))["platforms"]
    words = {"README.md": ("| Tool | Official support | Adapter | Discovery | Real use | Folder (user / project) |", "documented", "ready", "project only", "tested on ", "not tested yet"),
             "README.tr.md": ("| Araç | Resmî destek | Bağdaştırıcı | Keşif | Gerçek kullanım | Klasör (kullanıcı / proje) |", "belgeli", "hazır", "yalnız proje", "denendi: ", "henüz denenmedi")}
    for file, (head, doc, ready, part, yes, no) in words.items():
        rows = [head, "|---|---|---|---|---|---|"]
        for k, p in plats.items():
            r = tests["agents"].get(k, {})
            rows.append(f"| {p['name']} | [{doc}]({p['docs']}) | {ready if p['user_dir'] else part} | "
                        + " | ".join(yes + r[c] if c in r else no for c in ("discovery", "use"))
                        + f" | {'`' + p['user_dir'] + '`' if p['user_dir'] else '-'} / `{p['project_dir']}` |")
        replace_block(file, "matrix", "\n".join(rows))
    if CHECK and stale:
        sys.exit("Out of date: " + ", ".join(stale) + "\nRun: python tools/build_manifest.py")
    print(f"{len(skills)} skills, {len(third)} third-party" + (", everything is up to date" if CHECK else f", written: {', '.join(stale) or 'nothing changed'}"))


if __name__ == "__main__":
    main()
