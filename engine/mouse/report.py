"""Mouse: build the Health Scorecard. The assembly itself is in engine/shared/core.py."""
import sys
from .. import render
from ..shared import core, pocket
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "mouse", "mouse-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing, bluish feet or gums, collapse, a seizure, or bleeding"
unscored = pocket.unscored


class Ctx(pocket.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing pups"}
    senior_from, months_until = mapping.SENIOR, 24


def notes(r, s, c):
    return pocket.notes(r, c, "pups", None if "cage_sqin" in r else "The cage size wasn't given, so the space isn't scored. Measure the floor of one level in inches and add it.")


def build(a, now=None, allow_web=True):
    out = core.build(sys.modules[__name__], a, now)
    if "disclaimer" in out["content"]:
        out["content"]["disclaimer"] = [x.replace("treats mouses", "treats mice") for x in out["content"]["disclaimer"]]
    return out


def to_html(result):
    return render.render(result["content"])
