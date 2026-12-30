"""Rat: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core, pocket
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "rat", "rat-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing, collapse, a seizure, or bleeding"
unscored = pocket.unscored


class Ctx(pocket.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing pups"}
    senior_from, months_until = mapping.SENIOR, 24


def notes(r, s, c):
    return pocket.notes(r, c, "pups", None if "cage_sqin" in r else "The cage size wasn't given, so the space isn't scored. Measure the floor in inches and add it.")


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
