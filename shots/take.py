"""Pictures of the new graphs in a real browser: on a computer and on a phone."""
import json, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
import pymacro102 as pm
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tools")]
from economies import ECONOMIES
import exchange_pages as x
OUT = ROOT / "shots" / "out"; OUT.mkdir(exist_ok=True)
G = {}
for name in x.PAGES:
    m = eval(ECONOMIES[name][0], {"pm": pm})
    for g in m.graphs: G[f"{name}-{g}"] = m.plot(g)
    for i, (_, _, call) in enumerate(x.PAGES[name].graphs):
        if "steps=True" in call: G[f"{name}-steps{i}"] = eval(call, {"pm": pm})
G["foreign_debt-required surplus"] = pm.foreign_debt(f0=-0.4, r=0.07, g=0.02).change(r=0.12).plot("required surplus")
for c, n in (('pm.current_account(country="Mexico").plot("data")', "current_account-data-Mexico"), ('pm.sudden_stop(country="Mexico", year=1995).plot("data")', "sudden_stop-data-Mexico"), ('pm.debt_run(country="Thailand", year=1996).plot("run")', "debt_run-Thailand"),
    ("pm.facts.international_reserves().plot()", "f-reserves"), ('pm.facts.international_reserves("Bolivia", start=2011, trend=(2014, 2019)).plot()', "f-reserves-trend"), ("pm.facts.balance_of_payments().plot()", "f-bop"), ('pm.facts.balance_of_payments("Bolivia", start=2000, form="percent of GDP").plot()', "f-bop-years"),
    ("pm.facts.short_term_debt_and_reserves().plot()", "f-debt"), ('pm.facts.short_term_debt_and_reserves("Bolivia", start=1975).plot()', "f-debt-years"), ("pm.facts.currency_crises().plot()", "f-crisis"), ('pm.facts.currency_crises("Bolivia").plot()', "f-crisis-Bolivia"),
    ('pm.facts.currency_value(["Japan", "Hong Kong", "Bolivia", "Ecuador"], measure="value", form="index", start=1990, scale="ratio").plot()', "f-regimes")):
    G[n] = eval(c, {"pm": pm})
bad = []
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, g in G.items():
        f = OUT / "g.html"; f.write_text(g.page(), encoding="utf-8")
        for wide in (820, 390):
            page = b.new_page(viewport={"width": wide, "height": 700}, device_scale_factor=1)
            page.on("pageerror", lambda e, n=name: bad.append(f"{n}: {e}"))
            page.goto(f.as_uri()); page.wait_for_selector("#chart .main-svg", state="attached", timeout=30000); page.wait_for_timeout(300)
            over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            if over > 1: bad.append(f"{name} at {wide}: {over} px too wide")
            page.screenshot(path=str(OUT / f"{name.replace(' ', '_')}-{wide}.png"), full_page=True); page.close()
        f.unlink()
    b.close()
(OUT / "problems.txt").write_text("\n".join(bad) or "none")
print(len(G), "graphs", bad)
