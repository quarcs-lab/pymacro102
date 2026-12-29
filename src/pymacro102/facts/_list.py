"""All files that the functions of `pm.facts` read. A File registers itself when a module makes it."""

from __future__ import annotations

import pkgutil
from importlib import import_module

import pymacro102.facts as here
from pymacro102.facts._ask import What
from pymacro102.facts._files import File, Joined


def all_files() -> list[File]:
    found: list[File] = []

    def look(x: object) -> None:
        if isinstance(x, File):
            found.append(x)
        elif isinstance(x, Joined):
            found.extend((x.first, x.second))
        elif isinstance(x, What):
            for f in x.files:
                look(f)
        elif isinstance(x, dict):
            for i in x.values():
                look(i)
        elif isinstance(x, (tuple, list)):
            for i in x:
                look(i)

    for m in pkgutil.iter_modules(here.__path__):
        if not m.name.startswith("_"):
            for name, x in vars(import_module(f"pymacro102.facts.{m.name}")).items():
                if name.isupper():
                    look(x)
    return list({id(f): f for f in found}.values())
