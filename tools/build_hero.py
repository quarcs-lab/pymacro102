"""Draws the picture of the home page and the card for social media.

    uv sync --group browser; uv run playwright install chromium
    uv run python tools/build_hero.py

The picture is the one of pymacro101. tools/hero/base.webp is that picture without its words, and this script writes the words
of pymacro102 into it: the code at the left, the slider of the investment rate, and the names of the lines. The numbers come
from the library. Both libraries have the same curves here, because A = 1 with s = 0.4 and 0.6 gives the same investment as
A = 2 with s = 0.2 and 0.3.
"""

import base64
import io
import os
import re
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

import pymacro102 as pm

ROOT = Path(__file__).resolve().parents[1]
IMAGES = ROOT / "docs" / "images"
SIZE = (2090, 1124)
SCREEN = ((913, 163), (1736, 147), (1711, 694), (891, 661))  # the corners of the screen of the laptop, clockwise
FLAT = ((0, 0), (1000, 0), (1000, 630), (0, 630))  # the same corners, when you look at the screen from the front
SANS = "'Liberation Sans', Arial, sans-serif"
CODE = "'DejaVu Sans Mono', monospace"

START, NEW = 0.4, 0.6
before = pm.solow(s=START, k0=1)
after = before.change(s=NEW)
assert round(before["k*"], 1) == 8 and round(after["k*"], 1) == 14.7, "The picture shows other steady states."


def perspective(flat: tuple, seen: tuple) -> np.ndarray:
    """The matrix that takes the four corners of a flat screen to the corners in the picture."""
    rows, right = [], []
    for (x, y), (u, v) in zip(flat, seen, strict=True):
        rows += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]
        right += [u, v]
    return np.append(np.linalg.solve(rows, right), 1).reshape(3, 3)


MATRIX = perspective(FLAT, SCREEN)


def flat(u: float, v: float) -> tuple[float, float]:
    """Where a point of the picture lies on the flat screen."""
    x, y, w = np.linalg.solve(MATRIX, [u, v, 1])
    return x / w, y / w


def css() -> str:
    m = MATRIX
    return "matrix3d(" + ",".join(f"{v:.8f}" for v in (m[0, 0], m[1, 0], 0, m[2, 0], m[0, 1], m[1, 1], 0, m[2, 1], 0, 0, 1, 0, m[0, 2], m[1, 2], 0, 1)) + ")"


def text(words: str, u: float, v: float, size: float, color: str, weight: int = 700, anchor: str = "start") -> str:
    x, y = flat(u, v)
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{words}</text>'


def slider(x: float, y: float, width: float, share: float, thick: float, old: float | None = None) -> str:
    at = x + share * width
    out = [
        f'<rect x="{x}" y="{y - thick / 2}" width="{width}" height="{thick}" rx="{thick / 2}" fill="#4d5a86"/>',
        f'<rect x="{x}" y="{y - thick / 2}" width="{at - x}" height="{thick}" rx="{thick / 2}" fill="#56a5c9"/>',
    ]
    if old is None:
        return "".join(out) + f'<circle cx="{at}" cy="{y}" r="10" fill="#fff" stroke="#56c8f2" stroke-width="3.5"/>'
    was = x + old * width
    return "".join(out) + (
        f'<circle cx="{was}" cy="{y}" r="14" fill="#12264f" stroke="#dbe7f7" stroke-width="2.2" stroke-dasharray="5 4"/>'
        f'<circle cx="{at}" cy="{y}" r="54" fill="url(#glow)"/>'
        f'<circle cx="{at}" cy="{y}" r="33" fill="none" stroke="#56c8f2" stroke-width="2" opacity="0.8"/>'
        f'<circle cx="{at}" cy="{y}" r="19" fill="#fff" stroke="#56d0fa" stroke-width="6"/>'
        f'<path transform="translate({at} {y + 5}) scale(1.22)" d="M0 0 L0 36 L8.5 28.5 L14.5 42 L20.5 39.3 L14.6 26.3 L25.5 26 Z" fill="#fff" stroke="#14284f" stroke-width="2.2" stroke-linejoin="round"/>'
    )


def screen() -> str:
    left, top = flat(960, 186)
    right, bottom = flat(1352, 382)
    width, height = right - left, bottom - top
    x, wide = left + 25, width - 50
    small = (wide - 44) / 3
    row = top + height - 25
    sky, soft = "#56d0fa", "#bccdf0"
    parts = [
        "<defs>"
        '<linearGradient id="panel" x1="0" y1="0.3" x2="1" y2="0"><stop offset="0" stop-color="#2c4478"/><stop offset="1" stop-color="#1b3668"/></linearGradient>'
        '<radialGradient id="glow"><stop offset="0.25" stop-color="#56d0fa" stop-opacity="0.6"/><stop offset="1" stop-color="#56d0fa" stop-opacity="0"/></radialGradient>'
        "</defs>",
        f'<rect x="{left}" y="{top}" width="{width}" height="{height}" rx="17" fill="url(#panel)" stroke="#4684a8" stroke-width="1.6"/>',
        f'<text x="{x}" y="{top + 55}" font-size="36" font-weight="700" fill="{sky}">s<tspan dx="13" font-size="28" font-weight="400" fill="{soft}">investment rate</tspan></text>',
        f'<text x="{x + wide}" y="{top + 58}" font-size="50" font-weight="700" fill="{sky}" text-anchor="end">{NEW}</text>',
        slider(x, top + 98, wide, NEW, 11, START),
    ]
    for i, (letter, value, share) in enumerate((("A", before["A"], 0.33), ("d", before["d"], 0.33), ("k₀", 1, 0.12))):
        at = x + i * (small + 22)
        name = letter if letter != "k₀" else 'k<tspan font-size="19" dy="6">0</tspan>'
        parts += [
            f'<text x="{at}" y="{row - 23}" font-size="28" font-weight="700" fill="#fff">{name}</text>',
            f'<text x="{at + small}" y="{row - 23}" font-size="28" font-weight="700" fill="#fff" text-anchor="end">{value:g}</text>',
            slider(at, row, small, share, 7),
        ]
    parts += [
        text("investment", 1516, 405, 34, sky),
        text("depreciation", 1306, 506, 34, "#ffc078"),
        text("capital per person, k", 926, 628, 23, soft, 400),
    ]
    return f'<svg class="screen" width="1000" height="630" viewBox="0 0 1000 630" font-family="{SANS}">{"".join(parts)}</svg>'


ABOVE = f">>> import pymacro102 as pm\n>>> islandia = pm.solow(k0=1)\n>>> islandia.change(s={NEW}).plot()"
BELOW = 'islandia = pm.learn.solow("""\n    y  = A k^(1/3)\n    Δk = s y - d k\n""")'


def page() -> str:
    picture = base64.b64encode((ROOT / "tools/hero/base.webp").read_bytes()).decode()
    return f"""<!doctype html><meta charset="utf-8"><style>
    body {{ margin: 0; width: {SIZE[0]}px; height: {SIZE[1]}px; position: relative; overflow: hidden; background: #020b1e; }}
    img, .screen, pre {{ position: absolute; left: 0; top: 0; }}
    .screen {{ transform-origin: 0 0; transform: {css()}; }}
    pre {{ margin: 0; left: 110px; font: 19.5px/31px {CODE}; color: #566c93; }}
    </style><img src="data:image/webp;base64,{picture}">{screen()}
    <pre style="top:115px">{ABOVE.replace(">", "&gt;")}</pre><pre style="top:890px">{BELOW}</pre>"""


def card(picture: str, words: str) -> str:
    logo = re.sub(r"<\?xml.*?\?>", "", (IMAGES / "logo-navbar.svg").read_text(encoding="utf-8"))
    return f"""<!doctype html><meta charset="utf-8"><style>
    body {{ margin: 0; width: 1200px; height: 630px; position: relative; overflow: hidden; font-family: Inter, sans-serif; color: #e2e8f0; }}
    img {{ position: absolute; left: 0; top: -6px; width: 1200px; }}
    div {{ position: absolute; left: 60px; top: 222px; width: 430px; }}
    svg {{ width: 62px; height: 62px; flex-shrink: 0; }}
    h1 {{ display: flex; align-items: center; gap: 12px; margin: 0 0 14px; font: 800 60px/1.15 Inter, sans-serif; letter-spacing: -0.03em; }}
    h1 span {{ background: linear-gradient(#fff 35%, #b9c8dc); -webkit-background-clip: text; color: transparent; }}
    p {{ margin: 0 0 14px; font-size: 26px; line-height: 1.33; text-wrap: balance; }} p + p {{ font-size: 17px; color: #b9c8dc; }}
    </style><img src="data:image/png;base64,{picture}"><div><h1>{logo}<span>pymacro102</span></h1>{words}</div>"""


def words() -> str:
    """The words over the picture stand in docs/index.qmd, so both pictures say the same."""
    home = (ROOT / "docs/index.qmd").read_text(encoding="utf-8")
    inside = home.partition("::: {.pm-hero__words}")[2].partition(":::")[0]
    lines = [line for line in inside.splitlines() if line.strip() and not line.startswith("#")]
    return "".join(f"<p>{line}</p>" for line in lines)


def main() -> None:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get("BROWSER_EXECUTABLE"), args=["--no-sandbox"])
        shot = browser.new_page(viewport={"width": SIZE[0], "height": SIZE[1]})
        shot.set_content(page())
        hero = shot.screenshot()
        Image.open(io.BytesIO(hero)).convert("RGB").save(IMAGES / "hero.webp", quality=88, method=6)
        shot = browser.new_page(viewport={"width": 1200, "height": 630})
        shot.set_content(card(base64.b64encode(hero).decode(), words()))
        Image.open(io.BytesIO(shot.screenshot())).convert("RGB").save(IMAGES / "social-card.jpg", quality=90, optimize=True)
        browser.close()


if __name__ == "__main__":
    main()
