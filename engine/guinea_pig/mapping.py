"""Guinea pig: app answers -> profile -> rubric answers. Constants marked VALIDATE are DRAFT."""
import os
from ..shared import core, small

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
STAGES = [("Pup", 0), ("Young", 1), ("Adult", 6), ("Senior", 60)]          # VALIDATE: senior from 5 years
CAGE_LEAST = {1: 7.5, 2: 7.5, 3: 10.5, 4: 13.0}                              # Dr. Anil's table (GP16), the same as GP18
CAGE_PREFERRED = {2: 10.5, 3: 13, 4: 16}
EXTRA_PIG_SQFT = 2.0                                                         # above four: GP08 and GP17 add 2-4 per extra pig; the lower end
GOOD_C = ("Bell pepper or other vitamin C vegetables every day", "Vitamin C by mouth (tablet or liquid)")


def cage_need(pigs):
    """Least floor space in square feet for this many guinea pigs."""
    return CAGE_LEAST.get(pigs) or CAGE_LEAST[4] + EXTRA_PIG_SQFT * (pigs - 4)


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "guinea-pig-breeds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def expecting(a):
    if a.get("sex") != "Female" or a.get("spay_neuter") == "Spayed / Neutered":
        return None
    return {"Pregnant or might be": "pregnant", "Nursing pups": "nursing"}.get(a.get("breeding_status"))


def profile(a):
    db = breeds()
    p = dict(db.get((a.get("breed") or "").strip().lower()) or db["mixed or unknown"], joint_risk=False, expecting=expecting(a))
    if "age" in a:
        p["age_months"] = core.months(a)
        p["life_stage"] = [n for n, m in STAGES if p["age_months"] >= m][-1]
    return p


def pellet_tbsp(a):
    q = a.get("pellet_quantity")
    return None if q in (None, "") else float(q) * (16 if a.get("pellet_units") == "cups a day" else 1)


def rubric_answers(a, p):
    m, lb = p.get("age_months", 24), core.weight_lb(a)
    beh, sk, c = a.get("behaviors") or [], a.get("skin") or [], a.get("vitamin_c") or []
    r = dict(age_months=m, expecting=p["expecting"], weight_lb=lb, bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")))
    r["medical_answered"] = any(a.get(k) for k in ("last_vet_visit", "conditions", "weighing"))
    r["exam_months"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0)
    r["weighing_rare"], r["unsafe_mix"] = a.get("weighing") == "Rarely or never", a.get("company") == "Males and females, not neutered"
    r["vet_signs"] = "Rough coat" in sk or any(x in small.RUNNY_EYES + small.SORE_EYES for x in a.get("eyes") or [])
    r["hay"], r["no_c"] = a.get("hay"), bool(c) and not set(c) & set(GOOD_C)
    t = pellet_tbsp(a)
    r["pellets_high"] = m >= 6 and (r["bcs"] or 5) > 3 and not p["expecting"] and (a.get("pellet_units") == "Bowl always full" or bool(t and t > 2.5))        # GP03: 1-2 tablespoons
    r["pellet_wrong"] = a.get("pellet_type") in ("Mix with seeds, nuts or dried fruit", "Rabbit pellets")
    r["alfalfa"] = a.get("alfalfa") == "Yes" and m >= 6 and not p["expecting"]
    r["greens"], r["sweets"], r["water_gaps"] = a.get("greens"), a.get("treats") == "Most days", a.get("water") == "Sometimes runs out"
    if a.get("cage_length") and a.get("cage_width"):
        r["cage_sqft"] = round(float(a["cage_length"]) * float(a["cage_width"]) / 144, 1)
    r["cage_need"] = cage_need(max(1, int(float(a.get("pigs") or 1))))
    if p["expecting"] or a.get("vet_rest") == "Yes":
        r["activity_unscored"] = p["expecting"] or "rest"
    else:
        r["floor_time"] = a.get("floor_time")
    r["behavior_answered"] = bool(a.get("company") or beh or a.get("hiding_place"))
    r["alone"], r["with_rabbit"], r["no_hide"] = a.get("company") == "Lives alone", a.get("company") == "Shares with a rabbit", a.get("hiding_place") == "No"
    r["fearful"], r["bites"], r["fights"] = "Hides most of the day" in beh, "Bites or chatters teeth at people" in beh, "Fights with cage mates" in beh
    r["barbers"], r["bars"] = "Barbers or chews fur" in beh, "Chews the bars" in beh
    r["hygiene_answered"] = any(a.get(k) not in (None, "") for k in ("spot_clean", "full_clean", "brushing", "nails", "foot_check"))
    r["brush_target"] = {"Long": 7, "Hairless": 0}.get(p["coat"], 1)
    if a.get("brushing") not in (None, ""):
        r["brushing"] = float(a["brushing"])
    r["nails_overdue"], r["feet_never"], r["wire"] = a.get("nails") == "Overdue or not sure", a.get("foot_check") == "Rarely or never", a.get("floor") == "Wire"
    r["spot_late"], r["clean_late"], r["bad_bedding"] = a.get("spot_clean") in ("A few times a week", "Weekly or less"), a.get("full_clean") in ("Every 2 weeks", "Less often"), a.get("bedding") == "Pine or cedar"
    r["sore_feet"] = "Red or sore feet" in sk
    return r
