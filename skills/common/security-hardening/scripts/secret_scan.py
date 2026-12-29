#!/usr/bin/env python3
"""Look for secrets in a folder and, optionally, in its whole Git history. Values are never printed in full.

  python secret_scan.py [FOLDER] [--history] [--deny words.txt]

--deny: your own words that must not appear (one per line), for example a user name or a customer name.
A line that contains the text "secret-scan: allow" is skipped. Exit code 1: something was found.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

RULES = {
    "private key": r"-----BEGIN (?:RSA |EC |OPENSSH |DSA |PGP |ENCRYPTED )?PRIVATE KEY",
    "GitHub token": r"\b(?:gh[pousr]_[A-Za-z0-9]{36,}|github_pat_[A-Za-z0-9_]{50,})",
    "GitLab token": r"\bglpat-[A-Za-z0-9_\-]{20,}",
    "Anthropic or OpenAI key": r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{24,}",
    "Google API key": r"\bAIza[0-9A-Za-z_\-]{35}\b",
    "Google OAuth secret": r"\bGOCSPX-[A-Za-z0-9_\-]{20,}",
    "AWS key": r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b",
    "Slack token": r"\bxox[abprs]-[A-Za-z0-9-]{10,}",
    "Stripe key": r"\b[sr]k_live_[A-Za-z0-9]{16,}",
    "AdMob id": r"\bca-app-pub-(?!3940256099942544)\d{16}",       # the excluded id is Google's public test publisher
    "JSON web token": r"\beyJ[A-Za-z0-9_\-]{15,}\.eyJ[A-Za-z0-9_\-]{15,}\.[A-Za-z0-9_\-]{10,}",
    "service account": r"\"type\"\s*:\s*\"service_account\"",
    "password in URL": r"\b[a-z][a-z0-9+]{2,12}://[^\s/:@\"'<>{}$]+:[^\s/@\"'<>{}$]{3,}@",
    "assigned secret": r"(?i)\b[\w.-]*(?:password|passwd|secret|api_?key|access_?token|auth_?token)\b[\"']?\s*[:=]\s*[\"'][^\"'\s${}<>]{8,}[\"']",
    "e-mail address": r"\b[A-Za-z0-9._%+-]+@(?!example\.|users\.noreply\.github\.com|anthropic\.com)[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.(?:com|net|org|io|dev|co|me|tr|de|uk)\b",
    "personal path": r"(?i)(?:[a-z]:[\\/]+users[\\/]+|/home/|/Users/)(?!public\b|shared\b|you\b|user\b|username\b|runner\b|<|\$|%|name\b)[a-z0-9._-]+",
}
FILES = re.compile(r"(?i)(^|/)(\.env(\.(?!example$|sample$)[\w-]+)?|google-services\.json|GoogleService-Info\.plist|key\.properties|keystore\.properties|"
                   r"id_(rsa|ed25519|ecdsa)|\.netrc|\.npmrc|[^/]+\.(jks|keystore|p12|pfx|pem|p8|sqlite|db)|service-?account[^/]*\.json)$")
SKIP = {".git", "node_modules", "__pycache__", "vendor", "build", "dist", ".venv", "venv"}


def mask(s):
    return s[:6] + "..." + str(len(s)) + " chars" if len(s) > 10 else s[:3] + "..."


def scan_text(text, where, rules, hits):
    for n, line in enumerate(text.splitlines(), 1):
        if "secret-scan: allow" in line:
            continue
        for name, rx in rules:
            for m in rx.finditer(line[:20000]):
                hits.add((where if ":" in where[2:] else f"{where}:{n}", name, m[0] if name in ("personal path", "denied word") else mask(m[0])))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("folder", nargs="?", default=".")
    p.add_argument("--history", action="store_true")
    p.add_argument("--deny")
    o = p.parse_args()
    root, hits, count = Path(o.folder), set(), 0
    if not root.is_dir():
        sys.exit(f"ERROR: folder not found: {root}")
    rules = [(k, re.compile(v)) for k, v in RULES.items()]
    if o.deny:
        words = [w.strip() for w in Path(o.deny).read_text(encoding="utf-8-sig").splitlines() if w.strip() and not w.startswith("#")]
        if words:
            rules.append(("denied word", re.compile("(?i)" + "|".join(re.escape(w) for w in words))))
    for f in root.rglob("*"):
        rel = f.relative_to(root)
        if SKIP & set(rel.parts) or not f.is_file():
            continue
        count += 1
        if FILES.search(rel.as_posix()):
            hits.add((rel.as_posix(), "sensitive file", "do not commit this kind of file"))
        data = f.read_bytes()
        if len(data) < 5_000_000 and b"\0" not in data[:8000]:
            scan_text(data.decode("utf-8", "replace"), rel.as_posix(), rules, hits)
    commits = 0
    if o.history:
        def git(*a):
            r = subprocess.run(["git", "-C", str(root), *a], capture_output=True)
            if r.returncode:
                sys.exit("ERROR: git: " + r.stderr.decode("utf-8", "replace").strip())
            return r.stdout.decode("utf-8", "replace")
        ids = git("rev-list", "--all").split()
        commits = len(ids)
        for line in set(git("log", "--all", "--format=", "--name-only").split("\n")):
            if line and FILES.search(line):
                hits.add((line, "sensitive file in history", "it stays in the history even if it was deleted later"))
        for c in ids:                            # messages and every added line
            added = "\n".join(x[1:] for x in git("show", "--format=%B", "--unified=0", "--no-color", c).split("\n") if not x.startswith(("-", "@@", "+++", "diff ", "index ")))
            scan_text(added, f"commit {c[:10]}:", rules, hits)
    for where, name, value in sorted(hits):
        print(f"{where}  {name}: {value}")
    print(f"{count} files" + (f" and {commits} commits" if o.history else "") + f" scanned, {len(hits)} finding(s)")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
