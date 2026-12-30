"""Guinea pig: build the Health Scorecard. The assembly itself is in engine/shared/core.py."""
import sys
from .. import render
from ..shared import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "guinea pig", "guinea-pig-reference-library.csv"
DISCLAIMER_SIGNS = "not eating, passing no droppings, trouble breathing, a swollen belly, not being able to pee, or collapse"


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {"pregnant": "pregnant", "nursing": "nursing pups"}

    def setup(self):
        b = self.p["breed"].split(" (")[0]
        self.breed_text = "mixed-breed guinea pig" if b == "Mixed or unknown" else b if b in ("Skinny pig", "Baldwin") else b + " guinea pig"
        self.breed_plural = core.cap(self.breed_text) + "s"
        self.senior, self.rest = self.months >= 60, self.a.get("vet_rest") == "Yes"
        self.pigs = max(1, int(float(self.a.get("pigs") or 1)))
        self.better = mapping.CAGE_PREFERRED.get(self.pigs, mapping.cage_need(self.pigs))
        self.fix_text = inputs.fix_words(self.a).get(self.a.get("spay_neuter"))
        self.sex_text = self.a.get("sex", "").lower() + (f", {self.fixed}" if self.is_fixed else "")


def unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + (c.expecting_text if c.expecting else "on vet-ordered rest")
    return "Not scored: body condition isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the ribs and spine, or ask your vet, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Activity is not scored while {c.name} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}" + (": she is expected to do less. It is scored again after the pups are weaned." if c.expecting else "."))
    elif "cage_sqft" not in r:
        out.append("The cage size wasn't given, so the space isn't scored. Measure the floor in inches and add it.")
    return out


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
