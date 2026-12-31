#!/usr/bin/env python3
"""Yunvari Agent Skills installer. Standard library only, Python 3.9+. Never needs administrator rights.

  install    copy skills to the agents you choose          uninstall  remove only what this tool installed
  update     bring installed skills to this version        rollback   undo the last change
  restore    rebuild a setup from a profile file           export     write a profile from the current setup
  status     check installed files                         list       show the catalogue
  deps       check (or prepare) dependencies
"""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import stat
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACKAGES = {"common": "Common", "video-production": "Video Production",
            "mobile-development": "Mobile Development", "web-development": "Web Development"}
ALIASES = {"video": "video-production", "mobile": "mobile-development", "web": "web-development"}
TEXT = {".md", ".py", ".json", ".txt", ".yml", ".yaml", ".sh", ".ps1", ".js", ".mjs", ".html", ".css", ".ass", ".srt", ""}
IGNORE = {"__pycache__", ".DS_Store", "Thumbs.db"}


class Stop(Exception):
    """An expected problem with a message for the user."""


# ---------------------------------------------------------------- paths and files
def home():
    return Path(os.environ.get("YAS_HOME") or Path.home())


def expand(p):
    return home() / p[2:] if p.startswith("~/") else Path(p)


def data_dir():
    return home() / ".yunvari-agent-skills"


def read_json(p, default=None):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        if default is not None:
            return default
        raise Stop(f"File not found: {p}")
    except ValueError as e:
        raise Stop(f"Not valid JSON: {p} ({e})")


def write_json(p, data):
    p = Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_bytes((json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n").encode("utf-8"))
    os.replace(tmp, p)


def file_hash(p):
    b = p.read_bytes()
    if p.suffix.lower() in TEXT and b"\0" not in b:
        b = b.replace(b"\r\n", b"\n")          # the same file must match on Windows and Linux checkouts
    return hashlib.sha256(b).hexdigest()


def tree(d):
    """{relative path: sha256}"""
    return {f.relative_to(d).as_posix(): file_hash(f) for f in sorted(Path(d).rglob("*"))
            if f.is_file() and not IGNORE & set(f.relative_to(d).parts)}


def tree_hash(files):
    return hashlib.sha256("".join(f"{k}:{v}\n" for k, v in sorted(files.items())).encode()).hexdigest()


def link_target(p):
    """Target of a symlink or Windows junction, else None."""
    try:
        t = os.readlink(p)
    except (OSError, ValueError):
        return None
    return t[4:] if t.startswith("\\\\?\\") else t


def make_link(src, dst):
    if os.name == "nt":
        import _winapi                           # a junction needs no administrator rights
        _winapi.CreateJunction(str(src), str(dst))
    else:
        os.symlink(src, dst, target_is_directory=True)


def drop_link(p):
    try:
        os.unlink(p)
    except OSError:
        os.rmdir(p)                              # junctions; never follows the link


def remove_tree(d):
    if link_target(d) is not None:
        return drop_link(d)

    def writable(fn, path, _):
        os.chmod(path, stat.S_IWRITE)
        fn(path)
    shutil.rmtree(d, onerror=writable)


def present(p):
    return os.path.lexists(p)


# ---------------------------------------------------------------- library
class Library:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.manifest = read_json(self.root / "manifest.json")
        self.lock = read_json(self.root / "skills-lock.json")["skills"]
        self.id, self.version = self.manifest["name"], self.manifest["version"]
        self.skills = {s["name"]: s for s in self.manifest["skills"]}

    def path(self, name):
        p = (self.root / self.skills[name]["path"]).resolve()
        if self.root not in p.parents:
            raise Stop(f"{name}: path leaves the library")
        return p

    def verified_files(self, name):
        files = tree(self.path(name))
        if tree_hash(files) != self.lock.get(name, {}).get("sha256"):
            raise Stop(f"{name}: files do not match skills-lock.json. Download the library again, "
                       "or run tools/build_manifest.py if you edited it on purpose.")
        return files

    def pick(self, packages, skills):
        out = []
        for p in packages:
            p = ALIASES.get(p, p)
            if p != "all" and p not in {s["package"] for s in self.skills.values()}:
                raise Stop(f"Unknown package: {p}. Available: {', '.join(PACKAGES)}, all")
            out += [n for n, s in self.skills.items() if p in ("all", s["package"])]
        for n in skills:
            if n not in self.skills:
                near = [k for k in self.skills if n in k or k in n]
                raise Stop(f"Unknown skill: {n}." + (f" Did you mean: {', '.join(near)}?" if near else " Run: list"))
            out.append(n)
        return sorted(set(out))


def platforms():
    return read_json(ROOT / "adapters" / "platforms.json")["platforms"]


def detect():
    return [k for k, p in platforms().items()
            if any(expand(x).exists() for x in p["detect_paths"]) or any(shutil.which(c) for c in p["detect_commands"])]


def targets(agents, project):
    """{directory: [agents]} - agents that share a directory get one copy."""
    P, out = platforms(), {}
    if "all" in agents or "detected" in agents:
        found = detect()
        if not found:
            raise Stop("No supported AI agent was detected. Name one with --agent, for example: --agent claude-code")
        agents = found
    for a in agents:
        if a not in P:
            raise Stop(f"Unknown agent: {a}. Available: {', '.join(P)}, all")
        if not project and not P[a]["user_dir"]:
            if len(agents) > 1:
                print(f"Skipped {P[a]['name']}: it has no documented user-level folder. Use --project for it.")
                continue
            raise Stop(f"{P[a]['name']} has no documented user-level folder. Use --project FOLDER.")
        d = Path(project).resolve() / P[a]["project_dir"] if project else expand(P[a]["user_dir"])
        out.setdefault(str(d), []).append(a)
    return out


# ---------------------------------------------------------------- state, journal, transaction
def state_file():
    return data_dir() / "state.json"


def load_state():
    return read_json(state_file(), {"schema": 1, "targets": {}})


class Transaction:
    """Everything it replaces goes to a backup folder first; any failure puts it all back."""

    def __init__(self, action):
        base = data_dir() / "backups"
        stamp, n = time.strftime("%Y%m%d-%H%M%S"), 0
        while (base / f"{stamp}-{n:02d}-{action}").exists():
            n += 1
        self.dir = base / f"{stamp}-{n:02d}-{action}"
        self.dir.mkdir(parents=True)
        self.journal = {"schema": 1, "action": action, "state_before": load_state(), "steps": [], "undone": False}
        self.save()

    def save(self):
        write_json(self.dir / "journal.json", self.journal)

    def displace(self, dest):
        """Move whatever is at dest to the backup and remember how to put it back."""
        step = {"dest": str(dest), "link": None, "backup": None}
        if present(dest):
            step["link"] = link_target(dest)
            if step["link"] is None:
                step["backup"] = str(self.dir / f"{len(self.journal['steps']):04d}-{Path(dest).name}")
        self.journal["steps"].append(step)
        self.save()
        if step["link"] is not None:
            drop_link(dest)
        elif step["backup"]:
            shutil.move(str(dest), step["backup"])

    def undo(self):
        for i, s in reversed(list(enumerate(self.journal["steps"]))):
            dest = Path(s["dest"])
            if s["backup"] and not present(s["backup"]):
                continue                         # was never moved: the original is still in place
            if present(dest):                    # keep what is there now instead of deleting it
                if link_target(dest) is not None:
                    drop_link(dest)
                else:
                    shutil.move(str(dest), str(self.dir / f"undone-{i:04d}-{dest.name}"))
            if s["link"] is not None:
                make_link(s["link"], dest)
            elif s["backup"]:
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(s["backup"], str(dest))
        write_json(state_file(), self.journal["state_before"])
        self.journal["undone"] = True
        self.save()


def place(src, dest, files, link):
    dest.parent.mkdir(parents=True, exist_ok=True)
    if link:
        return make_link(src, dest)
    tmp = dest.parent / f".yas-tmp-{dest.name}"
    if present(tmp):
        remove_tree(tmp)
    try:
        for rel in files:
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src / rel, tmp / rel)
        if tree(tmp) != files:
            raise OSError(f"copy check failed for {dest}")
        os.rename(tmp, dest)
    except BaseException:
        if present(tmp):
            remove_tree(tmp)
        raise


def condition(dest, rec):
    """ok | modified | missing, for a skill this tool installed."""
    if not present(dest):
        return "missing"
    if rec["mode"] == "link":
        t = link_target(dest)
        return "ok" if t and os.path.normcase(os.path.abspath(t)) == os.path.normcase(rec["source"]) else "modified"
    return "ok" if link_target(dest) is None and tree(dest) == rec["files"] else "modified"


def plan_install(lib, where, names, link, force):
    st, plan = load_state(), []
    for d, agents in where.items():
        for n in names:
            files, dest = lib.verified_files(n), Path(d) / n
            rec = st["targets"].get(d, {}).get("skills", {}).get(n)
            if rec and rec["library"] != lib.id:
                act = "replace" if force else "conflict"
                why = f"installed from {rec['library']}"
            elif rec:
                c, same = condition(dest, rec), rec["files"] == files and (rec["mode"] == "link") == link
                act, why = {("ok", True): ("same", ""), ("ok", False): ("update", f"{rec['version']} -> {lib.skills[n]['version']}"),
                            ("missing", True): ("add", "was missing"), ("missing", False): ("add", "was missing"),
                            ("modified", True): ("keep", "you changed it; no newer version"),
                            ("modified", False): ("conflict", "you changed it and there is a newer version")}[(c, same)]
                if force and act in ("keep", "conflict"):
                    act = "replace"
            elif not present(dest):
                act, why = "add", ""
            elif link_target(dest) is None and tree(dest) == files:
                act, why = "foreign-same", "an identical copy you installed yourself; left alone"
            else:
                act, why = ("replace" if force else "conflict"), "a different skill with this name already exists"
            plan.append({"dir": d, "agents": agents, "name": n, "dest": dest, "files": files, "act": act, "why": why})
    return plan


MARK = {"add": "+ add", "update": "~ update", "replace": "! replace", "same": "= same", "keep": "= keep",
        "conflict": "x CONFLICT", "foreign-same": "= same", "remove": "- remove", "gone": "= gone"}


def show(plan):
    last = None
    for p in plan:
        if p["dir"] != last:
            last = p["dir"]
            print(f"\n{last}  ({', '.join(p['agents'])})")
        if p["act"] != "same":
            print(f"  {MARK[p['act']]:11} {p['name']}" + (f"  ({p['why']})" if p["why"] else ""))
    count = {}
    for p in plan:
        count[p["act"]] = count.get(p["act"], 0) + 1
    print("\nSummary: " + (", ".join(f"{v} {k}" for k, v in sorted(count.items())) or "nothing to do"))


def confirm(o, question):
    if o.yes:
        return
    try:                                         # isatty() is not reliable for the null device on Windows
        answer = input(f"{question} [y/N] ") if sys.stdin and sys.stdin.isatty() else None
    except EOFError:
        answer = None
    if answer is None:
        raise Stop("This needs a confirmation. Run it in a terminal, or add --yes.")
    if answer.strip().lower() not in ("y", "yes", "e", "evet"):
        raise Stop("Cancelled. Nothing was changed.")


def do_install(lib, where, names, o, action="install"):
    plan = plan_install(lib, where, names, o.link, o.force)
    show(plan)
    work = [p for p in plan if p["act"] in ("add", "update", "replace")]
    conflicts = [p for p in plan if p["act"] == "conflict"]
    if conflicts:
        print(f"{len(conflicts)} conflict(s) were left untouched. --force replaces them after a backup.")
    if o.dry_run:
        print("Dry run: nothing was changed.")
        return plan
    if work:
        confirm(o, f"Apply {len(work)} change(s)?")
        tx = Transaction(action)
        try:
            st = load_state()
            for p in work:
                tx.displace(p["dest"])
                src = lib.path(p["name"])
                place(src, p["dest"], p["files"], o.link)
                t = st["targets"].setdefault(p["dir"], {"agents": [], "skills": {}})
                t["agents"] = sorted(set(t["agents"]) | set(p["agents"]))
                t["skills"][p["name"]] = {"library": lib.id, "version": lib.skills[p["name"]]["version"], "files": p["files"],
                                          "mode": "link" if o.link else "copy", "source": str(src)}
            write_json(state_file(), st)
        except BaseException:
            tx.undo()
            print("A step failed. Everything was put back as it was.", file=sys.stderr)
            raise
        bad = [p for p in work if condition(p["dest"], load_state()["targets"][p["dir"]]["skills"][p["name"]]) != "ok"]
        if bad:
            tx.undo()
            raise Stop("Verification failed, changes were undone: " + ", ".join(p["name"] for p in bad))
        print(f"Done and verified: {len(work)} change(s). Undo with: rollback. Restart open agent sessions to see new skills.")
    missing = [t for t in needed_tools(lib, {p["name"] for p in plan}) if not tool_ok(t)]
    if missing:
        print("Some skills need tools that were not found: " + ", ".join(missing) + ". Run: deps")
    return plan


# ---------------------------------------------------------------- dependencies
TOOLS = {   # name: (commands, Windows, macOS, Linux)
    "ffmpeg": (["ffmpeg", "ffprobe"], "winget install --id Gyan.FFmpeg -e", "brew install ffmpeg", "sudo apt install ffmpeg"),
    "node": (["node"], "winget install --id OpenJS.NodeJS.LTS -e", "brew install node", "https://nodejs.org/en/download"),
    "git": (["git"], "winget install --id Git.Git -e", "brew install git", "sudo apt install git"),
}
PY = {"numpy": "numpy", "opencv": "cv2", "pillow": "PIL", "faster-whisper": "faster_whisper"}


def venv_python():
    return data_dir() / "venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def tool_ok(name):
    if name == "python":
        return sys.version_info >= (3, 9)
    if name in PY:
        # one interpreter must have everything: the separate environment if it exists
        exe = venv_python() if venv_python().exists() else sys.executable
        return subprocess.run([str(exe), "-c", f"import {PY[name]}"], capture_output=True).returncode == 0
    return all(shutil.which(c) for c in TOOLS.get(name, ([name],))[0])


def needed_tools(lib, names):
    return sorted({r for n in names for r in lib.skills[n]["requires"]})


def cmd_deps(lib, o):
    names = lib.pick(split(o.package), split(o.skill)) or {n for t in load_state()["targets"].values() for n in t["skills"] if n in lib.skills} or set(lib.skills)
    need, col = needed_tools(lib, names), {"Windows": 1, "Darwin": 2}.get(platform.system(), 3)
    if o.install:
        packs = [p for p in need if p in PY and (p != "faster-whisper" or o.whisper)]
        if packs:
            v = venv_python()
            if not v.exists():
                print(f"Creating a separate Python environment: {v.parent.parent}")
                subprocess.run([sys.executable, "-m", "venv", str(v.parent.parent)], check=True)
            for f in ["requirements-video.txt"] + (["requirements-whisper.txt"] if o.whisper else []):
                subprocess.run([str(v), "-m", "pip", "install", "--disable-pip-version-check", "-r", str(ROOT / "installer" / f)], check=True)
            print(f"Run the skill scripts with: {v}")
    miss = 0
    for n in need:
        ok = tool_ok(n)
        miss += not ok
        hint = "" if ok else (TOOLS[n][col] if n in TOOLS else "deps --install" + (" --whisper" if n == "faster-whisper" else ""))
        print(f"  {'OK     ' if ok else 'MISSING'} {n}" + (f"   -> {hint}" if hint else ""))
    return 1 if miss else 0


# ---------------------------------------------------------------- commands
def split(v):
    return [x.strip() for a in (v or []) for x in a.split(",") if x.strip()]


def menu(lib, o):
    P, found = platforms(), detect()
    keys = list(P)
    print("AI agent:")
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {P[k]['name']}{'  [detected]' if k in found else ''}")
    print(f"  {len(keys) + 1}. Every detected agent")
    a = input("Choose (for example 1,2): ")
    o.agent = ["all" if int(x) == len(keys) + 1 else keys[int(x) - 1] for x in re.findall(r"\d+", a) if 0 < int(x) <= len(keys) + 1]
    packs = [p for p in PACKAGES if p in {s["package"] for s in lib.skills.values()}]
    print("Package:")
    for i, k in enumerate(packs, 1):
        print(f"  {i}. {PACKAGES[k]}")
    print(f"  {len(packs) + 1}. All packages\n  {len(packs) + 2}. Single skills")
    b = [int(x) for x in re.findall(r"\d+", input("Choose: "))]
    if len(packs) + 2 in b:
        o.skill = [input("Skill names, separated by commas: ")]
    o.package = ["all" if x == len(packs) + 1 else packs[x - 1] for x in b if 0 < x <= len(packs) + 1]
    if input("Level: 1. User (every project)  2. This project only: ").strip() == "2":
        o.project = input("Project folder: ").strip().strip('"')


def check_project(p):
    if p and not Path(p).is_dir():
        raise Stop(f"Project folder does not exist: {p}")


def cmd_install(lib, o):
    if not (o.agent or o.package or o.skill) and sys.stdin.isatty():
        menu(lib, o)
    if not o.agent:
        raise Stop("Choose an agent: --agent claude-code,codex,antigravity,... or --agent all")
    names = lib.pick(split(o.package), split(o.skill))
    if not names:
        raise Stop("Choose what to install: --package common,video,mobile,web,all or --skill NAME")
    check_project(o.project)
    plan = do_install(lib, targets(split(o.agent), o.project), names, o)
    return 2 if any(p["act"] == "conflict" for p in plan) else 0


def cmd_update(lib, o):
    if o.pull:
        if not (lib.root / ".git").exists():
            raise Stop("--pull works only in a git clone. Download the new release and run update from it.")
        r = subprocess.run(["git", "-C", str(lib.root), "pull", "--ff-only"], capture_output=True, text=True)
        print((r.stdout + r.stderr).strip())
        if r.returncode:
            raise Stop("git pull failed; installed skills were not changed.")
        return subprocess.call([sys.executable, str(lib.root / "installer" / "yas.py"), "--library", str(lib.root),
                                *[a for a in o.raw if a != "--pull"]])
    st, code, found = load_state(), 0, False
    for d, t in st["targets"].items():
        mine = {n: r for n, r in t["skills"].items() if r["library"] == lib.id}
        for n in sorted(set(mine) - set(lib.skills)):
            print(f"{n}: no longer in the library; your copy stays. Remove it with: uninstall --skill {n}")
        for mode in ("copy", "link"):
            names = [n for n, r in mine.items() if r["mode"] == mode and n in lib.skills]
            if names:
                found, o.link = True, mode == "link"
                plan = do_install(lib, {d: t["agents"]}, sorted(names), o, "update")
                code = max(code, 2 if any(p["act"] == "conflict" for p in plan) else 0)
    if not found:
        print("Nothing from this library is installed.")
    return code


def cmd_uninstall(lib, o):
    st, plan = load_state(), []
    names = set(lib.pick(split(o.package), [])) if o.package else None
    want = set(split(o.skill))
    if names is None and not want and not o.all:
        raise Stop("Choose what to remove: --skill NAME, --package NAME or --all")
    only = targets(split(o.agent), o.project) if o.agent else None
    for d, t in st["targets"].items():
        if only is not None and d not in only:
            continue
        for n, r in t["skills"].items():
            if r["library"] != lib.id or not (o.all or n in want or (names and n in names)):
                continue
            c = condition(Path(d) / n, r)
            act = {"ok": "remove", "missing": "gone", "modified": "remove" if o.force else "keep"}[c]
            plan.append({"dir": d, "agents": t["agents"], "name": n, "dest": Path(d) / n, "act": act,
                         "why": "you changed it; --force removes it after a backup" if act == "keep" else ""})
    show(plan)
    work = [p for p in plan if p["act"] in ("remove", "gone")]
    if o.dry_run:
        print("Dry run: nothing was changed.")
        return 0
    if work:
        confirm(o, f"Remove {len(work)} installed skill(s)? A backup is kept.")
        tx = Transaction("uninstall")
        try:
            for p in work:
                if p["act"] == "remove":
                    tx.displace(p["dest"])
                del st["targets"][p["dir"]]["skills"][p["name"]]
            st["targets"] = {d: t for d, t in st["targets"].items() if t["skills"]}
            write_json(state_file(), st)
        except BaseException:
            tx.undo()
            raise
        print(f"Removed {len(work)}. Backup: {tx.dir}")
    return 0


def cmd_rollback(lib, o):
    base = data_dir() / "backups"
    J = [j for j in sorted(base.glob("*/journal.json"), reverse=True) if not read_json(j)["undone"]] if base.exists() else []
    if not J:
        raise Stop("There is nothing to roll back.")
    tx = Transaction.__new__(Transaction)
    tx.dir, tx.journal = J[0].parent, read_json(J[0])
    print(f"Last change: {tx.dir.name}, {len(tx.journal['steps'])} step(s)")
    if o.dry_run:
        return 0
    confirm(o, "Undo it?")
    tx.undo()
    print("Undone. The files that were in place are kept in: " + str(tx.dir))
    return 0


def cmd_status(lib, o):
    st, bad = load_state(), 0
    print(f"{lib.id} {lib.version}")
    print("Detected agents: " + (", ".join(detect()) or "none"))
    for d, t in st["targets"].items():
        print(f"\n{d}  ({', '.join(t['agents'])})")
        for n, r in sorted(t["skills"].items()):
            c = condition(Path(d) / n, r)
            bad += c != "ok"
            new = r["library"] == lib.id and n in lib.lock and tree_hash(r["files"]) != lib.lock[n]["sha256"]
            print(f"  {c:9}{n} {r['version']}" + ("  [update available]" if new else ""))
    if not st["targets"]:
        print("Nothing is installed yet.")
    return 1 if bad else 0


def cmd_list(lib, o):
    for p in dict.fromkeys(s["package"] for s in lib.skills.values()):
        S = [s for s in lib.skills.values() if s["package"] == p]
        print(f"\n{PACKAGES.get(p, p)} ({len(S)})")
        for s in S:
            print(f"  {s['name']:34}{s['origin']:13}{s['license']}")
    return 0


def cmd_export(lib, o):
    inst = []
    for d, t in load_state()["targets"].items():
        P = platforms()
        user = any(P[a]["user_dir"] and expand(P[a]["user_dir"]) == Path(d) for a in t["agents"])
        e = {"scope": "user" if user else "project", "agents": t["agents"],
             "skills": sorted(n for n, r in t["skills"].items() if r["library"] == lib.id)}
        if not user:
            e["project"] = str(Path(d).parent.parent)
        if e["skills"]:
            inst.append(e)
    write_json(o.out, {"schema": 1, "library": {"name": lib.id, "version": lib.version}, "variables": {}, "installs": inst,
                       "rules": [], "models": []})
    print(f"Written: {o.out}")
    return 0


def cmd_restore(lib, o):
    prof, base = read_json(o.profile), Path(o.profile).resolve().parent
    if prof.get("schema") != 1:
        raise Stop("This profile uses an unknown schema.")
    want = prof.get("library", {})
    if want.get("name", lib.id) != lib.id:
        raise Stop(f"This profile belongs to {want['name']}, not {lib.id}. Use --library.")
    var = {**prof.get("variables", {}), "HOME": str(home()), **dict(x.split("=", 1) for x in o.set)}

    def fill(s):
        def one(m):
            if m[1] not in var:
                raise Stop(f"The profile needs a value: --set {m[1]}=...")
            return var[m[1]]
        return re.sub(r"\$\{(\w+)\}", one, s)
    log = [f"- Library: {lib.id} {lib.version} (profile was made with {want.get('version', 'unknown')})",
           f"- System: {platform.system()} {platform.release()}, Python {platform.python_version()}", "", "## Skills"]
    code = 0
    for e in prof.get("installs", []):
        agents = split([o.agent_override]) if o.agent_override else e["agents"]
        proj = fill(e["project"]) if e.get("scope") == "project" else None
        if proj and not Path(proj).is_dir():
            log.append(f"- SKIPPED project {proj}: the folder does not exist yet")
            code = 2
            continue
        try:
            plan = do_install(lib, targets(agents, proj), lib.pick(e.get("packages", []), e.get("skills", [])), o, "restore")
        except Stop as x:
            log.append(f"- SKIPPED {', '.join(agents)}: {x}")
            code = 2
            continue
        for d in dict.fromkeys(p["dir"] for p in plan):
            c = {}
            for p in plan:
                if p["dir"] == d:
                    c[p["act"]] = c.get(p["act"], 0) + 1
            log.append(f"- {d}: " + ", ".join(f"{v} {k}" for k, v in sorted(c.items())))
            code = max(code, 2 if "conflict" in c else 0)
    log += ["", "## Project rules"]
    for r in prof.get("rules", []):
        src, dst = base / r["template"], Path(fill(r["dest"]))
        if not dst.parent.is_dir():
            log.append(f"- SKIPPED {dst}: the folder does not exist yet")
            code = 2
        elif dst.exists():
            log.append(f"- KEPT {dst}: a file is already there" + (" (identical)" if file_hash(dst) == file_hash(src) else ""))
        elif o.dry_run:
            log.append(f"- WOULD WRITE {dst}")
        else:
            shutil.copyfile(src, dst)
            log.append(f"- WRITTEN {dst}")
    log += ["", "## Models"]
    for m in prof.get("models", []):
        f = Path(fill(m["path"]))
        if not f.exists():
            res = f"MISSING, get it from {m['source']}"
        elif "sha256" in m and hashlib.sha256(f.read_bytes()).hexdigest() != m["sha256"]:
            res = "WRONG CHECKSUM, download it again"
        else:
            res = "OK"
        code = max(code, 0 if res == "OK" else 2)
        log.append(f"- {m['name']}: {res}")
    log += ["", "## Dependencies"] + [f"- {t}: {'OK' if tool_ok(t) else 'MISSING (run: deps)'}" for t in needed_tools(lib, lib.skills)]
    log += ["", "Not covered: project sources, media, signing keys and account settings. Restore them from your own backups."]
    text = "# Restore report\n\n" + "\n".join(log) + "\n"
    print("\n" + text)
    if o.report and not o.dry_run:
        Path(o.report).write_text(text, encoding="utf-8")
    return code


def parser():
    p = argparse.ArgumentParser(prog="yas", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--library", default=str(ROOT), help="folder that holds manifest.json (default: this library)")
    s = p.add_subparsers(dest="cmd", required=True)

    def add(name, *flags):
        q = s.add_parser(name)
        q.add_argument("--dry-run", action="store_true", help="show the plan, change nothing")
        q.add_argument("--yes", "-y", action="store_true", help="do not ask for confirmation")
        if "force" in flags:
            q.add_argument("--force", action="store_true", help="replace conflicting or changed skills after a backup")
        if "link" in flags:
            q.add_argument("--link", action="store_true", help="link to this folder instead of copying")
        if "pick" in flags:
            q.add_argument("--agent", action="append", help="claude-code, codex, antigravity, ... or all (detected)")
            q.add_argument("--package", action="append", help="common, video, mobile, web, all")
            q.add_argument("--skill", action="append", help="single skill names")
            q.add_argument("--project", help="install into this project folder instead of the user level")
        return q
    add("install", "force", "link", "pick")
    add("update", "force").add_argument("--pull", action="store_true", help="git pull the library first")
    add("uninstall", "force", "pick").add_argument("--all", action="store_true")
    add("rollback")
    add("status")
    add("list")
    add("export").add_argument("--out", required=True)
    q = add("deps")
    q.add_argument("--package", action="append", help="only what these packages need (default: what is installed)")
    q.add_argument("--skill", action="append", help="only what these skills need")
    q.add_argument("--install", action="store_true", help="prepare the Python packages in a separate environment")
    q.add_argument("--whisper", action="store_true", help="include faster-whisper")
    q = add("restore", "force", "link")
    q.add_argument("--profile", required=True)
    q.add_argument("--report")
    q.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    q.add_argument("--agent", dest="agent_override", help="use these agents instead of the ones in the profile")
    return p


def main(argv=None):
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(errors="replace")
    o = parser().parse_args(argv)
    o.raw = list(sys.argv[1:] if argv is None else argv)
    if "--library" in o.raw:
        i = o.raw.index("--library")
        del o.raw[i:i + 2]
    try:
        return globals()["cmd_" + o.cmd](Library(o.library), o)
    except Stop as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except (OSError, subprocess.CalledProcessError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
