"""Ferret: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core, pocket
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "ferret", "ferret-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing, collapse, a seizure, dragging the back legs, not being able to pee, or swallowing rubber or foam"
unscored = pocket.unscored


class Ctx(pocket.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing kits"}
    senior_from, months_until = mapping.SENIOR, 12


def notes(r, s, c):
    return pocket.notes(r, c, "kits", None if r.get("out_hours") is not None else "The hours out of the cage weren't given, so that part of activity isn't scored.")


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
