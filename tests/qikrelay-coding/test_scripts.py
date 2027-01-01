import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "qikrelay-coding" / "scripts"))
import dep_source  # noqa: E402
import one_test  # noqa: E402


def make(root, *files):
    for name in files:
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text("fn needle() {}\n")


def test_rust_file_gets_its_package_and_docker_flag(tmp_path):
    make(tmp_path, "backend/tests/people.rs")
    assert one_test.command(tmp_path, "people", "rules", True) == [
        "cargo", "test", "--locked", "-p", "qikrelay-backend", "--test", "people", "rules",
        "--", "--include-ignored"]


def test_web_file_runs_in_its_package(tmp_path):
    make(tmp_path, "frontend/src/a.test.tsx")
    assert one_test.command(tmp_path, "frontend/src/a.test.tsx", None, False)[-1] == "src/a.test.tsx"


@pytest.mark.parametrize("name", ["tests/e2e/sign_in.spec.ts", "missing", "shared"])
def test_refuses_browser_missing_and_ambiguous(tmp_path, name):
    make(tmp_path, "backend/tests/shared.rs", "infrastructure/checks/tests/shared.rs")
    with pytest.raises(ValueError):
        one_test.command(tmp_path, name, None, False)


def test_failure_output_is_cut(tmp_path):
    text = "\n".join(["failures:"] + ["x"] * 500)
    assert len(one_test.summary(text, 101)) == one_test.KEEP + 1


def test_finds_the_locked_version_only(tmp_path, monkeypatch):
    make(tmp_path, "home/registry/src/i/lib-1.0.0/a.rs", "home/registry/src/i/lib-2.0.0/a.rs")
    (tmp_path / "Cargo.lock").write_text('name = "lib"\nversion = "2.0.0"\n')
    monkeypatch.setenv("CARGO_HOME", str(tmp_path / "home"))
    found = dep_source.folders(tmp_path, "lib")
    assert [f.name for f in found] == ["lib-2.0.0"]
    assert list(dep_source.search(found[0], "needle"))
