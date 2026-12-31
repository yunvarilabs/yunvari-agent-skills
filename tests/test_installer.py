"""Installer tests in a throw-away home folder. Nothing outside it is touched."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class Installer(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="yas test ü "))        # a space and a non-ASCII letter on purpose
        self.home, self.lib = self.tmp / "home", self.tmp / "library"
        self.home.mkdir()
        self.lib.mkdir()
        for d in ("installer", "adapters", "tools", "manifests"):
            shutil.copytree(ROOT / d, self.lib / d, ignore=shutil.ignore_patterns("__pycache__"))
        for f in ("LICENSE", "VERSION", "manifest.json", "skills-lock.json"):
            shutil.copy(ROOT / f, self.lib)
        shutil.copytree(ROOT / "skills", self.lib / "skills")
        self.claude, self.agents = self.home / ".claude/skills", self.home / ".agents/skills"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_(self, *a, code=0, lib=None):
        env = {**os.environ, "YAS_HOME": str(self.home), "PYTHONDONTWRITEBYTECODE": "1", "PYTHONUTF8": "1"}
        r = subprocess.run([sys.executable, str((lib or self.lib) / "installer/yas.py"), *map(str, a)], capture_output=True, text=True,
                           encoding="utf-8", env=env, stdin=subprocess.DEVNULL)
        if code is not None:
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def install(self, *a, code=0, skill="reviewing-code", agent="claude-code"):
        return self.run_("install", "--agent", agent, "--skill", skill, "--yes", *a, code=code)

    def new_version(self, name="reviewing-code"):
        """Change a skill in the library like a new release would."""
        m = json.loads((self.lib / "manifest.json").read_text("utf-8"))
        s = next(x for x in m["skills"] if x["name"] == name)
        with open(self.lib / s["path"] / "SKILL.md", "a", encoding="utf-8") as fh:
            fh.write("\nNew line.\n")
        s["version"] = "9.0.0"
        (self.lib / "manifest.json").write_text(json.dumps(m), "utf-8")
        sys.path.insert(0, str(ROOT / "installer"))
        import yas
        lk = json.loads((self.lib / "skills-lock.json").read_text("utf-8"))
        lk["skills"][name]["sha256"] = yas.tree_hash(yas.tree(self.lib / s["path"]))
        (self.lib / "skills-lock.json").write_text(json.dumps(lk), "utf-8")

    def snapshot(self):
        return {f.relative_to(self.home).as_posix(): hashlib.sha256(f.read_bytes()).hexdigest()
                for f in self.home.rglob("*") if f.is_file() and ".yunvari-agent-skills" not in f.parts}

    def test_dry_run_changes_nothing(self):
        out = self.run_("install", "--agent", "claude-code,codex", "--package", "all", "--dry-run")
        self.assertIn("Dry run", out)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_install_all_and_repeat(self):
        self.run_("install", "--agent", "claude-code,codex,antigravity,opencode", "--package", "all", "--yes")
        n = json.loads((self.lib / "manifest.json").read_text("utf-8"))["counts"]["total"]
        self.assertEqual(len(list(self.claude.iterdir())), n)
        self.assertEqual(len(list(self.agents.iterdir())), n)              # one shared copy for three agents
        self.assertFalse((self.home / ".gemini").exists())
        before = self.snapshot()
        out = self.run_("install", "--agent", "claude-code,codex,antigravity,opencode", "--package", "all", "--yes")
        self.assertIn(f"{2 * n} same", out)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(len(list((self.home / ".yunvari-agent-skills/backups").iterdir())), 1)
        self.run_("status")

    def test_project_level(self):
        p = self.tmp / "my app"
        p.mkdir()
        self.install("--project", p, agent="codex,cursor")
        self.assertTrue((p / ".agents/skills/reviewing-code/SKILL.md").exists())
        self.assertTrue((p / ".cursor/skills/reviewing-code/SKILL.md").exists())
        self.assertFalse(self.agents.exists())
        self.install("--project", self.tmp / "missing", code=1)

    def test_foreign_skill_is_kept_unless_forced_and_rollback_restores_it(self):
        d = self.claude / "reviewing-code"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text("mine", "utf-8")
        (self.claude / "other").mkdir()
        (self.claude / "other/SKILL.md").write_text("other", "utf-8")
        before = self.snapshot()
        self.assertIn("CONFLICT", self.install(code=2))
        self.assertEqual(before, self.snapshot())
        self.install("--force")
        self.assertNotEqual((d / "SKILL.md").read_text("utf-8"), "mine")
        self.run_("rollback", "--yes")
        self.assertEqual(before, self.snapshot())
        self.assertIn("nothing to roll back", self.run_("rollback", "--yes", code=1))

    def test_update(self):
        self.install()
        self.new_version()
        self.assertIn("update available", self.run_("status"))
        self.assertIn("0.1.0 -> 9.0.0", self.run_("update", "--yes"))
        f = self.claude / "reviewing-code/SKILL.md"
        self.assertIn("New line.", f.read_text("utf-8"))
        self.run_("rollback", "--yes")
        self.assertNotIn("New line.", f.read_text("utf-8"))

    def test_update_keeps_local_changes(self):
        self.install()
        f = self.claude / "reviewing-code/SKILL.md"
        f.write_text(f.read_text("utf-8") + "\nmy rule\n", "utf-8")
        self.assertIn("modified", self.run_("status", code=1))
        self.assertIn("no newer version", self.run_("update", "--yes"))
        self.new_version()
        self.assertIn("CONFLICT", self.run_("update", "--yes", code=2))
        self.assertIn("my rule", f.read_text("utf-8"))
        self.run_("update", "--yes", "--force")
        self.assertNotIn("my rule", f.read_text("utf-8"))
        saved = [x for x in (self.home / ".yunvari-agent-skills/backups").rglob("SKILL.md") if "my rule" in x.read_text("utf-8")]
        self.assertEqual(len(saved), 1)

    def test_uninstall_removes_only_its_own(self):
        (self.claude / "mine").mkdir(parents=True)
        (self.claude / "mine/SKILL.md").write_text("mine", "utf-8")
        before = self.snapshot()
        self.install(skill="reviewing-code,debugging,ponytail")
        g = self.claude / "debugging/SKILL.md"
        g.write_text("changed", "utf-8")
        self.assertIn("needs a confirmation", self.run_("uninstall", "--all", code=1))
        self.run_("uninstall", "--skill", "ponytail", "--yes")
        self.assertFalse((self.claude / "ponytail").exists())
        self.run_("uninstall", "--all", "--yes")
        self.assertTrue(g.exists())                                        # changed by the user: kept
        self.run_("uninstall", "--all", "--yes", "--force")
        self.assertEqual(before, self.snapshot())

    def test_tampered_library_is_refused(self):
        with open(self.lib / "skills/common/reviewing-code/SKILL.md", "a", encoding="utf-8") as fh:
            fh.write("evil")
        self.assertIn("do not match skills-lock.json", self.install(code=1))
        self.assertFalse(self.claude.exists())

    def test_failure_in_the_middle_is_undone(self):
        self.install(skill="debugging")
        before, state = self.snapshot(), (self.home / ".yunvari-agent-skills/state.json").read_bytes()
        code = ("import sys;sys.path.insert(0,sys.argv[1]);import yas;p=yas.place;n=[0]\n"
                "def bad(*a):\n n[0]+=1\n if n[0]==3: raise OSError('disk full')\n return p(*a)\n"
                "yas.place=bad;sys.exit(yas.main(sys.argv[2:]))")
        r = subprocess.run([sys.executable, "-B", "-c", code, str(self.lib / "installer"), "install", "--agent", "claude-code", "--package", "web", "--yes"],
                           capture_output=True, text=True, encoding="utf-8", env={**os.environ, "YAS_HOME": str(self.home), "PYTHONUTF8": "1"})
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("Everything was put back", r.stderr)
        self.assertEqual(before, self.snapshot())
        self.assertEqual(json.loads(state), json.loads((self.home / ".yunvari-agent-skills/state.json").read_text("utf-8")))

    def test_deps_looks_only_into_the_separate_environment(self):
        self.install(skill="image-grid-splitter")
        venv = self.home / ".yunvari-agent-skills/venv"
        subprocess.run([sys.executable, "-m", "venv", "--without-pip", str(venv)], check=True)      # empty on purpose
        self.assertIn("MISSING numpy", self.run_("deps", code=1))

    def test_deps_only_for_the_chosen_package(self):
        def names(*a):
            r = subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "installer/yas.py"), "deps", *a], capture_output=True, text=True, encoding="utf-8", env={**os.environ, "YAS_HOME": str(self.home)})
            return {x.split()[1] for x in r.stdout.splitlines() if x.startswith("  ")}
        self.assertLessEqual({"ffmpeg", "numpy", "opencv"}, names("--package", "video"))
        self.assertFalse({"ffmpeg", "numpy", "opencv", "pillow", "faster-whisper"} & names("--package", "mobile,web"))
        self.assertEqual({"git"}, names("--skill", "git-workflow"))

    def test_link_mode(self):
        self.install("--link", agent="claude-code,codex")
        self.assertTrue((self.agents / "reviewing-code/SKILL.md").exists())
        self.run_("status")
        self.run_("uninstall", "--all", "--yes")
        self.assertFalse(os.path.lexists(self.claude / "reviewing-code"))
        self.assertTrue((self.lib / "skills/common/reviewing-code/SKILL.md").exists())      # the source survives
        self.run_("rollback", "--yes")
        self.assertTrue((self.claude / "reviewing-code/SKILL.md").exists())

    def test_export_and_restore_on_a_clean_computer(self):
        app = self.tmp / "app"
        app.mkdir()
        self.install(skill="reviewing-code,technical-seo", agent="claude-code,codex")
        self.install("--project", app, skill="ponytail", agent="codex")
        prof = self.tmp / "setup.json"
        self.run_("export", "--out", prof)
        p = json.loads(prof.read_text("utf-8"))
        (self.tmp / "rules.md").write_text("# Rules\n", "utf-8")
        (self.tmp / "model.bin").write_bytes(b"model")
        p["rules"] = [{"template": "rules.md", "dest": "${APPS}/app/CLAUDE.md"}]
        p["models"] = [{"name": "good", "path": "${APPS}/model.bin", "sha256": hashlib.sha256(b"model").hexdigest(), "source": "x"},
                       {"name": "bad", "path": "${APPS}/model.bin", "sha256": "0", "source": "x"}]
        prof.write_text(json.dumps(p), "utf-8")
        before = self.snapshot()
        shutil.rmtree(self.home)                                           # "formatted"
        shutil.rmtree(app / ".agents")
        self.home.mkdir()
        rep = self.tmp / "report.md"
        self.assertIn("needs a value", self.run_("restore", "--profile", prof, "--yes", code=1))
        self.run_("restore", "--profile", prof, "--yes", "--set", f"APPS={self.tmp}", "--report", rep, code=2)       # 2: one bad model
        self.assertEqual(before, self.snapshot())
        self.assertTrue((app / ".agents/skills/ponytail/SKILL.md").exists())
        self.assertEqual((app / "CLAUDE.md").read_text("utf-8"), "# Rules\n")
        t = rep.read_text("utf-8")
        self.assertIn("good: OK", t)
        self.assertIn("bad: WRONG CHECKSUM", t)
        (app / "CLAUDE.md").write_text("mine", "utf-8")
        self.run_("restore", "--profile", prof, "--yes", "--set", f"APPS={self.tmp}", code=2)
        self.assertEqual((app / "CLAUDE.md").read_text("utf-8"), "mine")

    def test_detection_and_clear_errors(self):
        env_free = self.run_("install", "--agent", "all", "--skill", "debugging", "--dry-run", code=None)
        (self.home / ".codex").mkdir()
        self.assertIn(".agents", self.run_("install", "--agent", "all", "--skill", "debugging", "--dry-run"))
        self.assertTrue(env_free)
        self.assertIn("Unknown agent", self.install(agent="nope", code=1))
        self.assertIn("Unknown skill", self.install(skill="nope", code=1))
        self.assertIn("Unknown package", self.run_("install", "--agent", "codex", "--package", "nope", code=1))
        self.assertIn("no documented user-level folder", self.install(agent="cursor", code=1))

    @unittest.skipUnless(shutil.which("git"), "git is missing")
    def test_update_with_git_pull(self):
        def git(d, *a):
            subprocess.run(["git", "-C", str(d), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)
        git(self.lib, "init", "-q")
        git(self.lib, "add", "-A")
        git(self.lib, "commit", "-qm", "1")
        clone = self.tmp / "clone"
        subprocess.run(["git", "clone", "-q", str(self.lib), str(clone)], check=True, capture_output=True)
        self.run_("install", "--agent", "codex", "--skill", "reviewing-code", "--yes", lib=clone)
        self.new_version()
        git(self.lib, "commit", "-qam", "2")
        self.run_("update", "--pull", "--yes", lib=clone)
        self.assertIn("New line.", (self.agents / "reviewing-code/SKILL.md").read_text("utf-8"))

    def test_wrappers(self):
        if os.name == "nt":
            cmd = ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(ROOT / "install.ps1")]
        else:
            cmd = ["sh", str(ROOT / "install.sh")]
        r = subprocess.run([*cmd, "--agent", "claude-code,codex", "--package", "common,web", "--dry-run"], capture_output=True, text=True, encoding="utf-8",
                           env={**os.environ, "YAS_HOME": str(self.home), "PYTHONUTF8": "1"}, stdin=subprocess.DEVNULL)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("48 add", r.stdout)
        self.assertEqual(list(self.home.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
