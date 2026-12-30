"""Hamster: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "hamster", "hamster-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing, collapse, a seizure, bleeding, or something pink sticking out of the bottom"


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing pups"}

    def setup(self):
        self.breed_text = self.p["peer"]
        self.age_label = f"{self.months} months" if self.months < 24 else None      # a hamster's life is short, so months matter
        self.dwarf = self.p["group"] != "Syrian"
        self.senior, self.rest = self.months >= mapping.SENIOR, self.a.get("vet_rest") == "Yes"
        self.known = self.female or self.male
        self.fix_text = inputs.fix_words(self.a).get(self.a.get("spay_neuter")) if self.known else None
        self.sex_text = (self.a.get("sex", "").lower() if self.known else "sex not known") + (f", {self.fixed}" if self.is_fixed and self.known else "")


def unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + (c.expecting_text if c.expecting else "on vet-ordered rest")
    return "Not scored: body condition isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the spine and hips, or ask your vet, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Activity is not scored while {c.name} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}" + (": she is expected to do less. It is scored again after the pups are weaned." if c.expecting else "."))
    elif "cage_sqin" not in r:
        out.append("The cage size wasn't given, so the space isn't scored. Measure the floor of one level in inches and add it.")
    return out


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
