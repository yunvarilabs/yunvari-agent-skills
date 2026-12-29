#!/usr/bin/env python3
"""Run every test in parallel processes: python tests/run.py [name part ...]"""
import os
import subprocess
import sys
import time
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True


def ids(suite):
    for t in suite:
        yield from ids(t) if isinstance(t, unittest.TestSuite) else [t.id()]


def one(name):
    t = time.time()
    r = subprocess.run([sys.executable, "-B", "-X", "utf8", "-m", "unittest", "-v", name], cwd=HERE, capture_output=True, text=True, encoding="utf-8", errors="replace")
    state = "FAILED" if r.returncode else "skipped" if "skipped=" in r.stderr else "passed"
    return name, state, time.time() - t, r.stdout + r.stderr


def main():
    names = [n for n in ids(unittest.defaultTestLoader.discover(str(HERE))) if not sys.argv[1:] or any(a in n for a in sys.argv[1:])]
    count = {"passed": 0, "skipped": 0, "FAILED": 0}
    with ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 2) // 2))) as pool:
        for name, state, sec, out in pool.map(one, names):
            count[state] += 1
            print(f"{state:8}{sec:6.1f} s  {name}", flush=True)
            if state != "passed":
                print("\n".join("    " + x for x in out.strip().splitlines()[-30:]))
    print(", ".join(f"{v} {k}" for k, v in count.items()))
    return 1 if count["FAILED"] or not names else 0


if __name__ == "__main__":
    sys.exit(main())
