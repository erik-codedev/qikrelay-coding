#!/usr/bin/env python3
"""Search the source of a library at the version this repository locks."""
import argparse
import os
import re
import sys
from pathlib import Path

LIMIT = 40


def folders(root, name):
    """The library's source folders: locked Rust versions, then the installed npm package."""
    lock = root / "Cargo.lock"
    out = []
    if lock.is_file():
        home = Path(os.environ.get("CARGO_HOME", Path.home() / ".cargo"))
        for version in re.findall(rf'name = "{re.escape(name)}"\nversion = "([^"]+)"', lock.read_text()):
            out += sorted(home.glob(f"registry/src/*/{name}-{version}"))
    npm = root / "node_modules" / name
    if npm.is_dir():
        out.append(npm)
    return out


def search(folder, pattern):
    rx = re.compile(pattern)
    for path in sorted(folder.rglob("*")):
        if path.suffix not in (".rs", ".ts", ".js", ".md") or not path.is_file():
            continue
        for number, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            if rx.search(line):
                yield f"{path}:{number}: {line.strip()[:160]}"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("library")
    ap.add_argument("pattern", nargs="?")
    a = ap.parse_args()
    found = folders(Path.cwd(), a.library)
    if not found:
        print(f"{a.library} is not in Cargo.lock or node_modules here")
        return 2
    for folder in found:
        print(folder)
        if not a.pattern:
            continue
        hits = []
        for hit in search(folder, a.pattern):
            hits.append(hit)
            if len(hits) > LIMIT:
                break
        print("\n".join(hits[:LIMIT]) or "no match")
        if len(hits) > LIMIT:
            print("more matches: narrow the pattern")
    return 0


if __name__ == "__main__":
    sys.exit(main())
