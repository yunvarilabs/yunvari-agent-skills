"""Scripts that need only the standard library."""
import io
import json
import struct
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
S = ROOT / "skills"
sys.dont_write_bytecode = True


def run(script, *a):
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", str(S / script), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout + r.stderr


def elf(align):
    ph = struct.pack("<IIQQQQQQ", 1, 5, 0, 0, 0, 0, 0, align)
    return b"\x7fELF\x02\x01\x01" + bytes(9) + struct.pack("<HHIQQQIHHHHHH", 3, 183, 1, 0, 64, 0, 0, 64, 56, 1, 0, 0, 0) + ph


def field(n, v):
    def var(x):
        out = b""
        while True:
            out += bytes([x & 0x7F | (0x80 if x > 127 else 0)])
            x >>= 7
            if not x:
                return out
    return var(n << 3) + var(v) if isinstance(v, int) else var(n << 3 | 2) + var(len(v)) + v


def node(tag, attrs, children=()):
    e = field(3, tag.encode())
    for rid, name, value in attrs:
        e += field(4, field(2, name.encode()) + field(3, value.encode()) + (field(5, rid) if rid else b""))
    return field(1, e + b"".join(field(5, c) for c in children))


def bundle(path, debuggable="false", align=16384, abis=("arm64-v8a", "armeabi-v7a"), signed=True):
    man = node("manifest", [(0, "package", "com.example.shop"), (0x0101021B, "versionCode", "7"), (0x0101021C, "versionName", "1.2")], [
        node("uses-sdk", [(0x0101020C, "minSdkVersion", "24"), (0x01010270, "targetSdkVersion", "35")]),
        node("uses-permission", [(0x01010003, "name", "android.permission.CAMERA")]),
        node("application", [(0x0101000F, "debuggable", debuggable)])])
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("BundleConfig.pb", b"x")
        z.writestr("base/manifest/AndroidManifest.xml", man)
        for a in abis:
            z.writestr(f"base/lib/{a}/libapp.so", elf(align))
        if signed:
            z.writestr("META-INF/KEY.RSA", b"x")


class Tools(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.d = Path(self.t.name)

    def tearDown(self):
        self.t.cleanup()

    def test_android(self):
        A, f = "mobile-development/android-release-readiness/scripts/inspect_android.py", self.d / "a.aab"
        bundle(f)
        code, out = run(A, f, "--package", "com.example.shop", "--min-target", 35)
        self.assertEqual(code, 0, out)
        self.assertIn("1.2 (7)", out)
        self.assertIn("declaration: CAMERA", out)
        for kw, want in (({"debuggable": "true"}, "FAIL  Debuggable"), ({"align": 4096}, "FAIL  16 KB"),
                         ({"abis": ("armeabi-v7a",)}, "FAIL  64-bit"), ({"signed": False}, "FAIL  Signature")):
            bundle(f, **kw)
            code, out = run(A, f)
            self.assertEqual(code, 1)
            self.assertIn(want, out)
        self.assertEqual(run(A, f, "--min-target", 36)[0], 1)
        f.write_bytes(b"nope")
        self.assertIn("not a readable", run(A, f)[1])

    def test_arb(self):
        A = "mobile-development/mobile-localization/scripts/check_arb.py"
        en = {"@@locale": "en", "hi": "Hi {name}", "n": "{count, plural, =0{none} one{1 item for {who}} other{{count} items}}", "bye": "Bye"}
        (self.d / "app_en.arb").write_text(json.dumps(en), "utf-8")
        tr = {"hi": "Merhaba {name}", "n": "{count, plural, =0{yok} other{{who} için {count} öğe}}", "bye": "Hoşça kal"}
        (self.d / "app_tr.arb").write_text(json.dumps(tr), "utf-8")
        self.assertEqual(run(A, self.d)[0], 0, run(A, self.d)[1])
        tr.update(hi="Merhaba {isim}", extra="x")
        del tr["bye"]
        (self.d / "app_tr.arb").write_text(json.dumps(tr), "utf-8")
        code, out = run(A, self.d)
        self.assertEqual(code, 1)
        self.assertIn("3 problem(s)", out)

    def test_html(self):
        A, f = "web-development/technical-seo/scripts/audit_html.py", self.d / "p.html"
        f.write_text('<!doctype html><html lang="en"><head><title>A good page title for people</title><meta name="viewport" content="width=device-width">'
                     '<meta name="description" content="' + "d" * 80 + '"><link rel="canonical" href="https://example.com/"><meta property="og:title" content="x"></head>'
                     '<body><h1>A</h1><h2>B</h2><img src="a.png" alt="" width="1" height="1"><label>N <input name="n"></label><a href="/"><img src="b" alt="Home" width="1" height="1"></a></body></html>', "utf-8")
        code, out = run(A, f)
        self.assertEqual((code, "0 error(s), 0 warning(s)" in out), (0, True), out)
        f.write_text('<html><body><h1>a</h1><h4>b</h4><img src=x><input name=q><button></button><p id=a><p id=a><script type="application/ld+json">{bad</script>', "utf-8")
        code, out = run(A, f)
        self.assertEqual(code, 1)
        for w in ("no <title>", "lang", "viewport", "without alt", "without a label", "readable name", "duplicate id", "structured data", "jumps from h1 to h4"):
            self.assertIn(w, out)

    def test_secret_scan(self):
        A = "common/security-hardening/scripts/secret_scan.py"
        (self.d / "ok.md").write_text("password = os.environ['X']\nca-app-pub-3940256099942544~1\nme@example.com\n", "utf-8")
        self.assertEqual(run(A, self.d)[0], 0, run(A, self.d)[1])
        token = "ghp_" + "a1B2" * 10
        (self.d / "bad.py").write_text(f"t = '{token}'\n", "utf-8")
        (self.d / ".env").write_text("A=1", "utf-8")
        (self.d / "words.txt").write_text("Acme Customer\n", "utf-8")
        (self.d / "note.md").write_text("for acme customer\n", "utf-8")
        code, out = run(A, self.d, "--deny", self.d / "words.txt")
        self.assertEqual(code, 1)
        self.assertNotIn(token, out)
        for w in ("GitHub token", "sensitive file", "note.md:1  denied word"):
            self.assertIn(w, out)

        def git(*a):
            subprocess.run(["git", "-C", str(self.d), "-c", "user.name=t", "-c", "user.email=t@example.com", *a], check=True, capture_output=True)
        git("init", "-q")
        git("add", "bad.py")
        git("commit", "-qm", "1")
        for f in ("bad.py", ".env", "note.md"):
            (self.d / f).unlink()
        git("add", "-u")
        git("commit", "-qm", "2")
        self.assertEqual(run(A, self.d)[0], 0)                              # files are clean now ...
        self.assertEqual(run(A, self.d, "--history")[0], 1)                 # ... the history is not


if __name__ == "__main__":
    unittest.main()
