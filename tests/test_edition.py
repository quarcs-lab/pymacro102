"""Every notebook loads a fixed version of the library, and this version holds the library as it is now."""

import json
import re
import sys
from pathlib import Path

import pytest

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

import edition  # noqa: E402

FILES = sorted((ROOT / "notebooks").rglob("*.ipynb"))
ANY = re.compile(r"git\+https://github\.com/quarcs-lab/pymacro102[^\s\"`]*")
HISTORY = edition.git("cat-file", "-e", edition.COMMIT).returncode == 0


def test_the_version_is_a_whole_commit():
    assert re.fullmatch(r"[0-9a-f]{40}", edition.COMMIT) and pm.__version__ == edition.VERSION
    assert f'version = "{edition.VERSION}"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f"version: {edition.VERSION}\n" in (ROOT / "CITATION.cff").read_text(encoding="utf-8")
    assert f"\n## {edition.VERSION}\n" in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")


@pytest.mark.skipif(not HISTORY, reason="a copy without its history does not know the commit")
def test_the_commit_holds_this_library():
    edition.check()
    assert edition.changed() == [], "the library changed after the commit that the notebooks load: see tools/edition.py"


@pytest.mark.parametrize("file", FILES, ids=lambda f: f.stem)
def test_each_notebook_loads_its_fixed_version(file):
    cells = ["".join(c["source"]) for c in json.loads(file.read_text(encoding="utf-8"))["cells"]]
    assert ANY.findall("\n".join(cells)) == [edition.SOURCE]
    first = next(c for c in cells if "%pip" in c)
    assert first.startswith(f"# Version {edition.VERSION} ")


def test_there_is_a_notebook_for_each_function():
    assert len(FILES) >= 17
