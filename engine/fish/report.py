"""Fish: build the Health Scorecard. The assembly itself is in engine/exotic/core.py."""
import sys
from .. import render
from ..exotic import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "fish", "fish-reference-library.csv"
DISCLAIMER_SIGNS = "gasping at the surface, several fish dying at once, spinning, or a chemical in the water"
PLURAL = {"Platy": "Platies", "Molly": "Mollies", "Guppy": "Guppies", "Goldfish": "Goldfish", "Koi": "Koi", "Damselfish": "Damselfish", "Clownfish": "Clownfish", "Freshwater angelfish": "Freshwater angelfish", "Dwarf marine angelfish": "Dwarf marine angelfish", "Corydoras catfish": "Corydoras catfish",
          "Banggai cardinalfish": "Banggai cardinalfish", "Green chromis": "Green chromis", "Firefish": "Firefish", "Tang (blue, yellow and others)": "Tangs"}
NAMED = ("Banggai",)                                                       # kinds that keep their capital letter mid-sentence
FEEDING = {"Goldfish": "once a day", "Betta": "once or twice a day", "Tetra": "once or twice a day", "Damselfish family": "2 or 3 times a day", "Koi (pond)": "as often as the water temperature allows (see below)"}


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {}

    def setup(self):
        b = self.p["breed"]
        self.salt = self.p["water"] == "Saltwater"
        self.breed_text = f"{self.p['water'].lower()} fish" if b.startswith("Other") else (b if b.startswith(NAMED) else b[:1].lower() + b[1:]).split(" (")[0]
        self.kind_plural = PLURAL.get(b, b + "s")
        self.sex_text = self.p["water"].lower()                            # shown in the header where other animals show the sex
        self.senior, self.rest = False, self.a.get("vet_rest") == "Yes"
        self.conds = [x for x in self.conds if x != "Not sure"]
        self.feeding = FEEDING.get(self.p["group"], "once or twice a day")


def unscored(k, r, c):
    if k == "activity":
        return f"Not scored while {c.name} is in a hospital tank or under treatment" if r.get("activity_unscored") else "Not scored: the tank size or the number of inches of fish isn't known yet"
    return "Not scored: body shape isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body shape isn't known. Look at the fish from the front and from above, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Space is not scored while {c.name} is in a hospital tank or under treatment.")
    if c.a.get("last_test") in (None, "Never") or c.a.get("ammonia") in (None, "Don't know"):
        out.append("We don't know the ammonia level. It's the most useful number you can add, because clear water can still be harmful.")
    return out


def _tidy(x):
    """The shared sentences add an s to the animal's name. One fish, many fish."""
    if isinstance(x, str):
        return x.replace("treats fishs", "treats fish").replace(", or the nearest emergency animal hospital, right away", " right away, and check the water first")
    if isinstance(x, list):
        return [_tidy(i) for i in x]
    return {k: _tidy(v) for k, v in x.items()} if isinstance(x, dict) else x


def build(a, now=None, allow_web=True):
    out = core.build(sys.modules[__name__], a, now)
    out["content"] = _tidy(out["content"])
    if out["aborted"]:
        out["content"]["urgency"]["tips_title"] = urgency.TIPS_TITLE
    return out


def to_html(result):
    return render.render(result["content"])
