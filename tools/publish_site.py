"""Puts the built website on the branch gh-pages, which GitHub Pages serves. It needs no GitHub Actions minutes.

First build and check the website:

    python tools/build_site.py && quarto render docs && python tools/check_site.py

Then run this file. The branch holds only the pages of today, without their history, so it stays small. The last commit
of main stands in its message.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from check_site import SITE_FOLDER
from edition import ROOT, git

BRANCH = "gh-pages"


def main() -> None:
    if not (SITE_FOLDER / "index.html").exists():
        raise SystemExit("There is no built website. Run tools/build_site.py and quarto render docs first.")
    if git("status", "--porcelain").stdout.strip():
        raise SystemExit("Commit your changes first, so that the website and the library tell the same story.")
    commit = git("rev-parse", "--short", "HEAD").stdout.strip()
    home = git("remote", "get-url", "origin").stdout.strip()
    with tempfile.TemporaryDirectory() as folder:
        pages = Path(folder) / "site"
        shutil.copytree(SITE_FOLDER, pages)
        (pages / ".nojekyll").touch()  # GitHub Pages serves the files as they are

        def run(*words: str) -> None:
            subprocess.run(["git", *words], cwd=pages, check=True)

        run("init", "-q", "-b", BRANCH)
        for key in ("user.name", "user.email"):
            run("config", key, git("config", key).stdout.strip() or git("log", "-1", "--format=%an" if key == "user.name" else "--format=%ae").stdout.strip())
        run("add", "-A")
        run("commit", "-q", "-m", f"Website of {commit}")
        if "--dry-run" in sys.argv:
            return
        run("push", "--force", home, f"{BRANCH}:{BRANCH}")
    print(f"The pages of {commit} are on the branch {BRANCH}.")


if __name__ == "__main__":
    main()
