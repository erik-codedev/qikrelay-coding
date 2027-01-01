#!/usr/bin/env python3
"""Run one QikRelay test file and print a short result."""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

RUST = {"backend/tests": "qikrelay-backend", "infrastructure/checks/tests": "qikrelay-checks"}
WEB = ("frontend", "ui", "keycloak-theme")
SDK = "/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk"
KEEP = 80


def command(root, name, filter_, docker):
    """The command for one test file, or a ValueError saying why there is none."""
    path = Path(name)
    if "e2e" in path.parts or "accessibility" in path.parts:
        raise ValueError("browser tests run only in the phase's final check")
    if path.parts and path.parts[0] in WEB and re.search(r"\.test\.tsx?$", name):
        if not (root / path).is_file():
            raise ValueError(f"no such file: {name}")
        cmd = ["npm", "--prefix", path.parts[0], "run", "test", "--", str(Path(*path.parts[1:]))]
        return cmd + (["-t", filter_] if filter_ else [])
    found = [(d, p) for d, p in RUST.items()
             if (root / d / f"{path.stem}.rs").is_file() and str(path.parent) in (".", d)]
    if len(found) != 1:
        raise ValueError(f"{len(found)} test files match {name!r}: give its full path")
    cmd = ["cargo", "test", "--locked", "-p", found[0][1], "--test", path.stem]
    cmd += ([filter_] if filter_ else []) + (["--", "--include-ignored"] if docker else [])
    return cmd


def summary(output, code):
    lines = output.splitlines()
    if code == 0:
        keep = [x for x in lines if re.search(r"^test result|Test Files|^\s*Tests\s", x)]
        return keep or lines[-5:]
    start = next((i for i, x in enumerate(lines)
                  if re.search(r"^error(\[|:)|^failures:|FAIL|AssertionError", x)), None)
    chosen = lines[start:] if start is not None else lines
    if len(chosen) <= KEEP:
        return chosen
    return chosen[: KEEP // 2] + ["... (cut; see the log)"] + chosen[-KEEP // 2:]


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("name")
    ap.add_argument("filter", nargs="?")
    ap.add_argument("--docker", action="store_true")
    a = ap.parse_args()
    root = Path.cwd()
    if not (root / "Cargo.toml").is_file():
        print("run this from the repository root")
        return 2
    try:
        cmd = command(root, a.name, a.filter, a.docker)
    except ValueError as why:
        print(why)
        return 2
    env = dict(os.environ)
    if sys.platform == "darwin" and "SDKROOT" not in env and Path(SDK).is_dir():
        env["SDKROOT"] = SDK
    done = subprocess.run(cmd, env=env, capture_output=True, text=True)
    output = done.stdout + done.stderr
    log = root / "target" / "one-test.log"
    log.parent.mkdir(exist_ok=True)
    log.write_text(output)
    ran = re.findall(r"(\d+) passed; (\d+) failed", output)
    nothing = done.returncode == 0 and ran and all(int(p) + int(f) == 0 for p, f in ran)
    print("\n".join(line[:300] for line in summary(output, done.returncode)))
    if nothing:
        print("NOTHING RAN: check the filter, or add --docker. This is not a pass.")
        return 3
    print("PASS" if done.returncode == 0 else f"FAIL (exit {done.returncode}); full output: target/one-test.log")
    return 0 if done.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
