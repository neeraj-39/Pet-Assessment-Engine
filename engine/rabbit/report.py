"""Rabbit: build the Health Scorecard. The assembly itself is in engine/shared/core.py."""
import sys
from .. import render
from ..shared import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "rabbit", "rabbit-reference-library.csv"
DISCLAIMER_SIGNS = "not eating, passing no droppings, trouble breathing, collapse, maggots on the skin or back legs that don't move"


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing kits"}

    def setup(self):
        b = self.p["breed"]
        self.mixed = b == "Mixed or unknown"
        self.breed_text = "mixed-breed rabbit" if self.mixed else b
        self.breed_plural = "Mixed-breed rabbits" if self.mixed else b if b.endswith(("sh", "ch")) else b + ("es" if b.endswith("x") else "s")
        self.senior, self.rest = self.months >= 60, self.a.get("vet_rest") == "Yes"
        self.fix_text = inputs.fix_words(self.a).get(self.a.get("spay_neuter")) if self.a.get("sex") in ("Female", "Male") else None
        self.known = self.female or self.male
        self.sex_text = (self.a.get("sex", "").lower() if self.known else "sex not known") + (f", {self.fixed}" if self.is_fixed and self.known else "")


def unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + (c.expecting_text if c.expecting else "on vet-ordered rest")
    return "Not scored: body condition isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the ribs and spine, or ask your vet, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Activity is not scored while {c.name} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}" + (": she is expected to do less. It is scored again after the kits are weaned." if c.expecting else "."))
    return out


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
