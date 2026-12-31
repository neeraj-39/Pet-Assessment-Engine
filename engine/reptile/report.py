"""Reptile: build the Health Scorecard. The assembly itself is in engine/shared/core.py."""
import sys
from .. import render
from ..shared import core
from . import inputs, mapping, rubric, rules, scorecard, urgency  # noqa: F401 (used by core.build)

ANIMAL, LIBRARY = "reptile", "reptile-reference-library.csv"
DISCLAIMER_SIGNS = "struggling to breathe, going limp, a seizure, bleeding, tissue sticking out of the vent, or a female straining to lay eggs"
PLURAL = {"Corn snake or rat snake": "Corn and rat snakes", "Kingsnake or milk snake": "Kingsnakes and milk snakes", "Red-eared or yellow-bellied slider": "Sliders", "Musk or mud turtle": "Musk and mud turtles",
          "Sand boa (Kenyan or other)": "Sand boas", "Other water turtle": "Water turtles", "Other tortoise or land turtle": "Tortoises", "Other snake": "Snakes", "Other lizard": "Lizards", "Uromastyx": "Uromastyx"}
OTHER = {"Other tortoise or land turtle": "tortoise", "Other snake": "snake", "Other lizard": "lizard", "Other water turtle": "water turtle", "Red-eared or yellow-bellied slider": "slider",
         "Sand boa (Kenyan or other)": "sand boa", "Corn snake or rat snake": "corn or rat snake", "Kingsnake or milk snake": "kingsnake or milk snake", "Musk or mud turtle": "musk or mud turtle"}
PROPER = ("Russian", "Hermann's", "Argentine", "African", "Western")


class Ctx(core.Ctx):
    animal, expecting_words = ANIMAL, {"gravid": "carrying eggs"}

    def setup(self):
        b, p = self.p["breed"], self.p
        self.family, self.known = p["family"], p["known"]
        self.snake, self.lizard, self.turtle = self.family == "snake", self.family == "lizard", self.family == "turtle"
        self.tortoise = p["group"] == "Tortoise"
        typed = (self.a.get("breed_other") or "").strip() if b.startswith("Other") else ""
        self.breed_text = typed or OTHER.get(b) or (b if b.startswith(PROPER) else b[:1].lower() + b[1:])
        self.kind_lower = PLURAL.get(b, b + "s").lower() if not typed else typed
        for w in PROPER:
            self.kind_lower = self.kind_lower.replace(w.lower(), w)
        self.kind_plural = PLURAL.get(b, b + "s")
        self.sex_text = "Female" if self.female else "Male" if self.male else "Sex not known"
        self.rest = self.a.get("vet_rest") == "Yes"
        self.conds = [x for x in self.conds if x != "Not sure"]


def unscored(k, r, c):
    if k == "activity":
        return f"Not scored while {c.name} is in a hospital enclosure or under treatment" if r.get("rest") else "Not scored: the enclosure size isn't known yet, or we have no size guide for this kind"
    return "Not scored: body shape isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, s, c):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body shape isn't known. Look at your reptile from above and the side, then add it.")
    if r.get("rest"):
        out.append(f"Space is not scored while {c.name} is in a hospital enclosure or under treatment.")
    if not c.known:
        out.append("We have no checked temperature or size guide for this kind yet, so heat and space are not judged. Ask a reptile vet for the right numbers.")
    elif c.a.get("thermometer") in (None, "I don't measure") or c.a.get("warm_f") in (None, ""):
        out.append("We don't know the warm-spot temperature. It's the most useful number you can add: wrong temperatures cause much of the illness in pet reptiles.")
    return out


def build(a, now=None, allow_web=True):
    out = core.build(sys.modules[__name__], a, now)
    family = out["profile"].get("family")
    if family in ("snake", "turtle"):
        out["content"]["pet"]["picture"] = family   # the drawing used when there is no photo; lizards use the standard one
    if out["aborted"]:
        out["content"]["urgency"]["tips_title"] = urgency.TIPS_TITLE
    return out


def to_html(result):
    return render.render(result["content"])
