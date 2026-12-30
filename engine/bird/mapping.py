"""Bird: app answers -> profile -> rubric answers. Reviewed by Dr. Anil Chougule on 30 December 2026 (v1.1)."""
import os
from ..exotic import core

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
SENIOR_YEARS = {"Small parrot": 5, "Medium parrot": 15, "Large parrot": 25, "Nectar parrot": 12, "Finch or canary": 5, "Dove or pigeon": 5, "Other": 5}      # BD31: small parrots and doves 5. Unknown kinds follow small parrots
OUT_TARGET = 3                                                              # hours a day out of the cage, parrots and doves. Agreed by Dr. Anil (BD31); no source gives a number
SLEEP_LOW = 10                                                              # BD12: 10-12 hours
SMALL_BIRDS = ("Budgie (parakeet)", "Parrotlet", "Diamond dove")               # with finches and canaries: not eating is U1 (BD31). Parrotlets and diamond doves are as small as budgies
PARROTS = ("Small parrot", "Medium parrot", "Large parrot")


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "bird-species.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def row(a):
    db = breeds()
    return db.get((a.get("breed") or "").strip().lower()) or db["mixed or unknown"]


def expecting(a):
    if a.get("sex") == "Male":
        return None
    return {"Laying eggs now": "laying", "Sitting on eggs": "laying", "Feeding chicks": "chicks"}.get(a.get("breeding_status"))


def profile(a):
    p = dict(row(a), joint_risk=False, expecting=expecting(a))
    lb = core.weight_lb(a)
    p["small"] = p["group"] == "Finch or canary" or p["breed"] in SMALL_BIRDS or (p["group"] == "Other" and lb is not None and lb * 453.592 < 50)
    if "age" in a:
        m = p["age_months"] = core.months(a)
        p["life_stage"] = "Senior" if m >= SENIOR_YEARS[p["group"]] * 12 else "Adult" if m >= 12 else "Young"
    return p


def rubric_answers(a, p):
    beh, fe, g = a.get("behaviors") or [], a.get("feathers") or [], p["group"]
    r = dict(age_months=p.get("age_months", 36), expecting=p["expecting"], group=g, kind=p["breed"], weight_lb=core.weight_lb(a), bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")))
    r["medical_answered"] = any(a.get(k) for k in ("last_vet_visit", "conditions", "nonstick", "weighing"))
    r["exam_months"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0)
    r["nonstick"], r["kitchen"], r["smoke"] = a.get("nonstick") in ("Yes", "Not sure"), a.get("cage_place") == "Kitchen or next to it", a.get("smoke") == "Yes"
    r["not_weighed"], r["new_bird"] = a.get("weighing") == "Rarely or never", a.get("new_bird") == "Yes, sharing a room"
    share = a.get("pellet_share")
    r["seed_only"] = share == "Little or none" and g in PARROTS + ("Other",)
    r["seed_small"] = share == "Little or none" and g in ("Finch or canary", "Dove or pigeon")
    r["half_seed"] = share == "About half" and g in PARROTS
    r["wrong_lory"] = g == "Nectar parrot" and a.get("nectar") == "No"
    r["veg"], r["junk"], r["no_calcium"] = a.get("veg"), a.get("people_food") == "Salty, sugary or fatty food", a.get("calcium") == "No"
    r["water_old"] = a.get("water") == "Less than daily"
    r["room"] = a.get("wing_room")
    if p["expecting"] or a.get("vet_rest") == "Yes":
        r["activity_unscored"] = p["expecting"] or "rest"
    elif a.get("out_hours") not in (None, "") and g != "Finch or canary":
        r["out_hours"] = float(a["out_hours"])
    r["behavior_answered"] = bool(a.get("company") or beh or a.get("toys") or a.get("sleep_hours"))
    r["plucks"], r["screams"], r["bites"] = "Plucks or chews feathers" in beh or "Plucked or chewed" in fe, "Screams for long periods" in beh, "Bites" in beh
    r["pacing"], r["afraid"] = "Paces, or repeats the same movement" in beh, "Afraid of people or hands" in beh
    r["lonely"], r["no_toys"] = a.get("company") == "No other bird, and often home alone", a.get("toys") == "None"
    r["short_sleep"] = a.get("sleep_hours") not in (None, "") and float(a["sleep_hours"]) < SLEEP_LOW
    r["hygiene_answered"] = any(a.get(k) for k in ("liner", "dishes", "bath", "perches", "nails"))
    r["liner_late"], r["dishes_late"], r["scrub_late"] = a.get("liner") in ("A few times a week", "Weekly or less"), a.get("dishes") == "Less than daily", a.get("scrub") == "Less than monthly"
    r["bath_rare"], r["bad_perch"], r["same_perch"] = a.get("bath") == "Rarely or never", a.get("perches") == "Sandpaper-covered", a.get("perches") == "All the same smooth rod"
    r["nails_long"], r["home_trim"], r["bad_liner"] = a.get("nails") == "Overgrown or not sure", a.get("wings") == "Trimmed at home", a.get("liner_type") == "Corncob, wood chips or sand"
    return r
