# The engine

pymacro102 has its own copy of the engine of [pymacro101](https://github.com/quarcs-lab/pymacro101): the reader of equations, the live graphs, the steps, and the tables. The two libraries do not depend on each other, so a change in one of them cannot change a course that uses the other one.

- **Copied from:** pymacro101, version 0.25.1, commit f9bd872ab0f6d2b551d4335a1ba5f64d539a2cc4 (December 2026)
- **Files:** `src/pymacro102/_*.py` and `src/pymacro102/web/`

## What is different here

- **Notation of the book:** a model gives each letter a second form for display. `s` becomes s̄ in an equation and stays `s` in the code. `shown` and `starts` in the class of a model hold these forms.
- **Names with an underscore:** the reader of equations knows `r_bar`, `pi_bar`, and `g_k`.
- **Words:** steady state, investment rate, depreciation, and transition dynamics stand in the place of the plain words of pymacro101.
- **Predictions:** `.predict(..., after="steady state")` asks for the long run.
- **Countries:** `country=` can be a list of several countries.
- **Corrections of the audit (version 0.5.0):** the reader of equations, `.check()`, `.predict()`, `.compare()`, the sentences about moves, and the space of the axes changed. `tests/test_audit_enginea.py` and `tests/test_audit_engineb.py` hold the cases. Many of them can also matter for pymacro101.
- **Counting:** `calc("count", a, b)` counts how many numbers of a list lie between each two neighbors of another list. The histograms of `pm.institutions().plot("samples")` use it, in Python and in the browser.
- **Size:** `page()` packs the description of a picture with deflate and base64, and `unpack` of `live.js` opens it in the browser. `unpack(page)` of `_live.py` reads it back in Python. A graph has about 0.1 MB in a notebook.
- **Data and models:** `models/` and `datasets/` belong to pymacro102 alone.

## How to bring over a correction from pymacro101

1. Look at what changed: in a clone of pymacro101, `git diff f9bd872 main -- src/pymacro101/_*.py src/pymacro101/web`.
2. Apply the lines that matter here by hand, because the names of the package and many words are different.
3. Run `uv run pytest`. `tests/test_live.py` compares the browser with Python at many slider positions.
4. Write the new version and commit into this file.
