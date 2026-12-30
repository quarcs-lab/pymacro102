"""The pages of the functions of `pm.facts`: one entry for each function, in the order of the documentation.

A new function needs an entry in the module of its topic here, and its figures of the book in tools/figures. Then it has a page, a notebook, and a
place in every list. The words of its arguments come from the help of the function.
"""

from __future__ import annotations

from importlib import import_module

from shapes import Study

import pymacro102 as pm

PARTS = ("growth", "capital", "work", "prices", "assets", "shortrun", "households", "government", "abroad", "external")
_found: dict[str, Study] = {name: page for part in PARTS for name, page in import_module(f"facts_pages.{part}").PAGES.items()}
TOPIC = {name: topic for topic, names in pm.facts.TOPICS.items() for name in names}
FACTS: dict[str, Study] = {name: _found[name] for name in pm.facts.__all__ if name in _found}
assert set(_found) == set(FACTS), f"no such function: {set(_found) - set(FACTS)}"
