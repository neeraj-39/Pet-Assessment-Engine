"""Gerbil: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core, pocket
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "gerbil", "gerbil-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing, collapse, a seizure that lasts more than 5 minutes, or bleeding"
unscored = pocket.unscored


class Ctx(pocket.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing pups"}
    senior_from, months_until = mapping.SENIOR, 24


def notes(r, s, c):
    return pocket.notes(r, c, "pups", None if "tank" in r else "The tank size wasn't given, so the space isn't scored. Measure length, width and height in inches, multiply them, and divide by 231 for gallons.")


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
