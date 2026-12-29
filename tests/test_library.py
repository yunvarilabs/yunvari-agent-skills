"""Rules every skill and generated file must follow."""
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "skills/common/skill-authoring/scripts")]
import validate_skill  # noqa: E402

SKILLS = sorted(p.parent for p in (ROOT / "skills").rglob("SKILL.md"))
THIRD = json.loads((ROOT / "manifests/third-party.json").read_text("utf-8"))


class Library(unittest.TestCase):
    def test_specification(self):
        for s in SKILLS:
            errors, warnings = validate_skill.validate(s)
            self.assertEqual(errors, [], s.name)
            if s.name not in THIRD:
                self.assertEqual(warnings, [], s.name)

    def test_reader_without_pyyaml_agrees(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML is not installed")
        code = ("import sys,json;sys.modules['yaml']=None;sys.path.insert(0,sys.argv[1]);import validate_skill as v;"
                "print(json.dumps([v.frontmatter(open(f,encoding='utf-8').read())[0] for f in sys.argv[2:]]))")
        own = [s / "SKILL.md" for s in SKILLS if s.name not in THIRD]
        out = subprocess.run([sys.executable, "-B", "-c", code, str(ROOT / "skills/common/skill-authoring/scripts"), *map(str, own)],
                             capture_output=True, text=True, check=True).stdout
        self.assertEqual(json.loads(out), [validate_skill.frontmatter(f.read_text("utf-8"))[0] for f in own])

    def test_validator_finds_errors(self):
        import tempfile
        for text, want in ((("no frontmatter"), "frontmatter"), ("---\nname: Bad_Name\ndescription: x\n---\nbody", "name"),
                           ("---\nname: a\n---\nbody", "description"), ("---\nname: demo\ndescription: d\n---\n", "empty")):
            with tempfile.TemporaryDirectory() as t:
                d = Path(t) / "demo"
                d.mkdir()
                (d / "SKILL.md").write_text(text, "utf-8")
                self.assertIn(want, " ".join(validate_skill.validate(d)[0]))

    def test_generated_files_are_current(self):
        r = subprocess.run([sys.executable, "-B", str(ROOT / "tools/build_manifest.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_licences(self):
        m = json.loads((ROOT / "manifest.json").read_text("utf-8"))
        for s in m["skills"]:
            text = next((ROOT / s["path"]).glob("LICENSE*")).read_text("utf-8")
            self.assertIn({"MIT": "Permission is hereby granted", "Apache-2.0": "Apache License"}[s["license"]], text, s["name"])
            if s["origin"] == "third-party":
                self.assertNotIn("Yunvari", text)
                self.assertRegex(s["commit"], r"^[0-9a-f]{40}$")
                self.assertIn(f"## {s['name']}\n", (ROOT / "THIRD_PARTY_NOTICES.md").read_text("utf-8"))

    def test_own_skills_are_portable(self):
        for s in SKILLS:
            for f in s.rglob("*"):
                if s.name in THIRD or f.suffix not in (".md", ".py", ".json"):
                    continue
                t = f.read_text("utf-8")
                self.assertIsNone(re.search(r"(?i)[a-z]:[\\/]+(users|dev|download)|~/\.claude|AskUserQuestion|\bBash tool\b", t), f)

    def test_links_in_documents(self):
        for f in [*ROOT.glob("*.md"), *(ROOT / "docs").rglob("*.md"), *(ROOT / "templates").rglob("*.md")]:
            for link in re.findall(r"\]\((?!https?:|#|mailto:)([^)\s#]+)", f.read_text("utf-8")):
                self.assertTrue((f.parent / link).exists(), f"{f.name}: {link}")

    def test_github_files_are_valid_yaml(self):
        try:
            import yaml
        except ImportError:
            self.skipTest("PyYAML is not installed")
        for f in (ROOT / ".github").rglob("*.yml"):
            self.assertIsInstance(yaml.safe_load(f.read_text("utf-8")), dict, f)

    def test_python_and_shell_syntax(self):
        import ast
        import os
        import shutil
        for f in ROOT.rglob("*.py"):
            if ".git" not in f.parts:
                ast.parse(f.read_text("utf-8"), str(f), feature_version=(3, 9))
        if shutil.which("sh"):
            for f in ROOT.glob("*.sh"):
                self.assertEqual(subprocess.run(["sh", "-n", str(f)]).returncode, 0, f)
        if os.name == "nt":
            for f in ROOT.glob("*.ps1"):
                c = f"$e=$null;[void][System.Management.Automation.Language.Parser]::ParseFile('{f}',[ref]$null,[ref]$e);exit $e.Count"
                self.assertEqual(subprocess.run(["powershell", "-NoProfile", "-Command", c]).returncode, 0, f)


if __name__ == "__main__":
    unittest.main()
