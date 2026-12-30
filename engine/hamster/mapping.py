"""Hamster: app answers -> profile -> rubric answers. Constants marked VALIDATE are DRAFT."""
import os
from ..exotic import core

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
STAGES = [("Pup", 0), ("Young", 1), ("Adult", 3), ("Senior", 18)]          # VALIDATE: senior from 18 months. HS02 and HS05 give no age for "older"
SENIOR = 18
CAGE_SQIN = 775                                                             # Dr. Anil (HS14): 100 x 50 cm. HS15 gives 700 for dwarfs and Chinese, 900 for Syrians
FOOD_G = {"Syrian": (10, 10), "Unknown": (10, 10)}                          # Dr. Anil (HS14): Syrian about 1 tablespoon (10 g)
FOOD_G_SMALL = (5, 8)                                                       # Dr. Anil (HS14): dwarf and Roborovski 5-8 g, about 1 teaspoon. VALIDATE: Chinese too
UNSAFE_BEDDING = ("Pine or cedar", "Corncob", "Fluffy cotton-type nesting")
COMPLETE = ("Lab blocks or pellets", "Species-specific complete food")


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "hamster-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def too_much_food(a, group):
    """True when the dry food is clearly above the amount for this kind. 25% leeway, as for rabbit pellets."""
    most, g = FOOD_G.get(group, FOOD_G_SMALL)[1], a.get("food_grams")
    if g not in (None, ""):
        return float(g) > most * 1.25
    return a.get("food_amount") == "More, or the bowl is always full" or (a.get("food_amount") == "About 1 tablespoon" and group not in FOOD_G)


def expecting(a):
    if a.get("sex") != "Female" or a.get("spay_neuter") == "Spayed / Neutered":
        return None
    return {"Pregnant or might be": "pregnant", "Nursing pups": "nursing"}.get(a.get("breeding_status"))


def profile(a):
    db = breeds()
    p = dict(db.get((a.get("breed") or "").strip().lower()) or db["not sure"], joint_risk=False, expecting=expecting(a))
    if "age" in a:
        p["age_months"] = core.months(a)
        p["life_stage"] = [n for n, m in STAGES if p["age_months"] >= m][-1]
    return p


def rubric_answers(a, p):
    m, lb = p.get("age_months", 12), core.weight_lb(a)
    beh, sk, fo = a.get("behaviors") or [], a.get("skin") or [], a.get("foods") or []
    r = dict(age_months=m, expecting=p["expecting"], weight_lb=lb, bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")), wheel_in=int(p["wheel_in"]), group=p["group"])
    r["medical_answered"] = any(a.get(k) for k in ("last_vet_visit", "conditions", "weighing"))
    r["exam_months"], r["weighing_rare"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0), a.get("weighing") == "Rarely or never"
    complete, seeds = any(x in COMPLETE for x in fo), any(x in ("Seed mix", "Nuts or sunflower seeds") for x in fo)
    r["seeds_only"], r["seeds_too"], r["no_complete"] = seeds and not complete, seeds and complete, bool(fo) and not complete and not seeds
    r["sugary"], r["treats_daily"], r["bowl_full"] = "Sugary treats" in fo, a.get("treats") == "Every day", too_much_food(a, p["group"])
    r["water_gaps"] = a.get("water") == "Sometimes runs out"
    if a.get("cage_length") and a.get("cage_width"):
        r["cage_sqin"] = round(float(a["cage_length"]) * float(a["cage_width"]))
    if p["expecting"] or a.get("vet_rest") == "Yes":
        r["activity_unscored"] = p["expecting"] or "rest"
    else:
        r["wheel"] = a.get("wheel")
        r["ball"] = a.get("ball") in ("15 minutes or less, watched", "Longer, or not watched")
    co = a.get("company")
    r["behavior_answered"] = bool(co or beh or a.get("hiding_place"))
    r["fights"], r["shares"], r["mixed"] = co == "Yes, and they fight", co == "Yes, and they don't fight" and p["group"] != "Dwarf", co == "Shares with another kind of animal"
    r["bites"], r["bars"], r["quiet_nights"] = "Bites or lunges" in beh, "Chews the cage bars" in beh or "Tries to escape" in beh, "Barely comes out at night" in beh
    r["no_hide"], r["thin_bedding"], r["no_chews"] = a.get("hiding_place") == "No", a.get("burrow") == "A thin layer", a.get("chews") == "No"
    r["hygiene_answered"] = any(a.get(k) for k in ("spot_clean", "full_clean", "bedding", "nails"))
    r["bad_bedding"], r["wire"] = a.get("bedding") in UNSAFE_BEDDING, a.get("floor") == "Wire"
    r["spot_late"], r["clean_late"], r["nails_overdue"] = a.get("spot_clean") in ("A few times a week", "Weekly or less"), a.get("full_clean") in ("Every 2 weeks", "Less often"), a.get("nails") in ("Overgrown or not sure", "Broken or bleeding")
    r["dirty"] = "Wet or dirty bottom" in sk
    return r
