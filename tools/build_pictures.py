"""Takes the pictures of the data figures: the small ones of the gallery, and the ones that stand in the place of a live graph.

    uv sync --group browser; uv run playwright install chromium
    uv run python tools/build_site.py
    uv run python tools/build_pictures.py

tools/build_site.py writes the pages of the graphs into docs/_pictures. A picture has the name of its page, and this name depends on what the page holds.
So only a new or a changed graph needs a new picture. PYMACRO102_BROWSER can name another browser, and PYMACRO102_PLOTLY a copy of plotly.js.
"""

from __future__ import annotations

import io
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

DOCS = Path(__file__).resolve().parents[1] / "docs"
WAITING, FOLDER = DOCS / "_pictures", DOCS / "images" / "figures"
CLEAN = "#sliders, #reset, #values, #moves, #chart-description, .modebar, #scales, #equations {display: none !important} body {margin: 0 !important; padding: 14px 16px !important}"
SMALL = CLEAN + " #title, #story, #tell, #guide, #closer, #source, #cards, #chain {display: none !important} body {padding: 4px !important}"


def take(names: list[str]) -> list[str]:
    """Several pictures with one browser."""
    bad, plotly = [], os.environ.get("PYMACRO102_PLOTLY")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("PYMACRO102_BROWSER"), args=["--no-sandbox"])
        for name in names:
            small = name.startswith("small-")
            page = browser.new_page(viewport={"width": 480 if small else 620, "height": 700}, device_scale_factor=1.5 if small else 2)
            page.on("pageerror", lambda e, name=name: bad.append(f"{name}: {e}"))
            if plotly:
                page.route("**/*", lambda r: r.fulfill(path=plotly, content_type="text/javascript", headers={"access-control-allow-origin": "*"}) if "plotly" in r.request.url else r.continue_())
            page.goto((WAITING / f"{name}.html").as_uri())
            page.wait_for_selector("#chart .main-svg", state="attached", timeout=30000)
            page.add_style_tag(content=SMALL if small else CLEAN)
            page.wait_for_timeout(250)
            shot = Image.open(io.BytesIO(page.screenshot(full_page=not small, clip=_place(page) if small else None))).convert("RGB")
            shot.save(FOLDER / f"{name}.webp", quality=78 if small else 82, method=6)
            page.close()
        browser.close()
    return bad


def _place(page) -> dict:
    """The part of the page that has the legend and the graph."""
    end = page.evaluate("Math.max(...['legend', 'chart'].map(i => document.getElementById(i)).filter(e => e && !e.hidden && e.offsetHeight).map(e => e.getBoundingClientRect().bottom))")
    return {"x": 0, "y": 0, "width": 480, "height": min(690, round(end) + 4)}


def main() -> None:
    FOLDER.mkdir(parents=True, exist_ok=True)
    wanted = {f.stem for f in WAITING.glob("*.html")}
    for old in FOLDER.glob("*.webp"):
        if old.stem not in wanted:
            old.unlink()
    new = sorted(wanted - {f.stem for f in FOLDER.glob("*.webp")})
    with ProcessPoolExecutor(4) as pool:
        bad = [i for part in pool.map(take, [new[k::4] for k in range(4)]) for i in part]
    size = sum(f.stat().st_size for f in FOLDER.glob("*.webp")) / 1e6
    print("\n".join(bad))
    print(f"{len(new)} new pictures, {len(wanted)} in all ({size:.1f} MB)")
    sys.exit(bool(bad))


if __name__ == "__main__":
    main()
