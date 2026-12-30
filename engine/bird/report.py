"""Bird: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "bird", "bird-reference-library.csv"
DISCLAIMER_SIGNS = "trouble breathing or tail bobbing, sitting on the cage floor, bleeding that won't stop, no droppings, or breathing in fumes"
PLURAL = {"Canary": "Canaries", "Zebra finch": "Zebra finches", "Society finch": "Society finches", "Lory or lorikeet": "Lories and lorikeets", "Eclectus": "Eclectus parrots", "Pionus": "Pionus parrots", "Cockatoo": "Cockatoos"}


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {"laying": "laying eggs", "chicks": "raising chicks"}

    def __init__(self, a, p, r, s, signs):
        if p.get("expecting") and a.get("sex") != "Female":
            a = dict(a, sex="Female")                     # a bird of unknown sex that lays eggs is a hen
        super().__init__(a, p, r, s, signs)

    def setup(self):
        b = self.p["breed"].split(" (")[0]
        self.breed_text = "pet bird" if b == "Mixed or unknown" else b
        self.breed_plural = PLURAL.get(b, self.breed_text + "s")
        self.conds = [x for x in self.conds if x != "Not sure"]
        self.senior, self.rest = self.stage == "Senior", self.a.get("vet_rest") == "Yes"
        self.sex_text = {"Not known": "sex not known"}.get(self.a.get("sex"), self.a.get("sex", "").lower())


def unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + (c.expecting_text if c.expecting else "on vet-ordered rest")
    return "Not scored: body condition isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the breastbone, or ask your vet, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Activity is not scored while {c.name} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}" + (": she is expected to do less." if c.expecting else "."))
    if c.weight is None:
        out.append("The weight wasn't given. A gram scale costs little and is the best early warning you can have.")
    return out


def build(a, now=None, allow_web=True):
    return core.build(sys.modules[__name__], a, now)


def to_html(result):
    return render.render(result["content"])
