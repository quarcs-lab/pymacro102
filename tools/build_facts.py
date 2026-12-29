"""Copy the files that pm.facts keeps from the data folder of the book into the library, without a change.

python tools/build_facts.py ../macro102-site/data

A file is kept only when the terms of its source allow a copy. src/pymacro102/facts/ says which ones, with kept=False for the others.
"""

from __future__ import annotations

import gzip
import sys
from pathlib import Path

from pymacro102.facts._files import place
from pymacro102.facts._list import all_files

TARGET = Path(__file__).parents[1] / "src" / "pymacro102" / "datasets" / "book"


def main(folder: str) -> None:
    TARGET.mkdir(exist_ok=True)
    wanted = {place(f.path): f.path for f in all_files() if f.kept and not f.library}
    for old in TARGET.glob("*.gz"):
        if old.name not in wanted:
            old.unlink()
    for name, path in sorted(wanted.items()):
        (TARGET / name).write_bytes(gzip.compress((Path(folder) / path).read_bytes(), 9, mtime=0))
    size = sum(i.stat().st_size for i in TARGET.glob("*.gz"))
    print(f"{len(wanted)} files, {size / 1e6:.2f} MB")


if __name__ == "__main__":
    main(sys.argv[1])
