"""Rabbit: app answers -> profile -> rubric answers. Constants marked VALIDATE are DRAFT."""
import os
from ..exotic import core

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
STAGES = [("Kit or junior", 0), ("Young adult", 6), ("Adult", 12), ("Senior", 60)]      # VALIDATE: senior from 5 years
PELLET_CUPS_PER_LB = 0.25 / 5            # RB02: about 1/4 cup per 5 lb a day
GREENS_CUPS_PER_LB = 1 / 2               # RB02: about 1 cup per 2 lb a day


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "rabbit-breeds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def expecting(a):
    if a.get("sex") != "Female" or a.get("spay_neuter") == "Spayed / Neutered":
        return None
    return {"Pregnant or might be": "pregnant", "Nursing kits": "nursing"}.get(a.get("breeding_status"))


def profile(a):
    db = breeds()
    p = dict(db.get((a.get("breed") or "").strip().lower()) or db["mixed or unknown"], joint_risk=False, expecting=expecting(a))
    if "age" in a:
        p["age_months"] = core.months(a)
        p["life_stage"] = [n for n, m in STAGES if p["age_months"] >= m][-1]
    return p


def pellet_cups(a):
    q = a.get("pellet_quantity")
    if q in (None, "") or a.get("pellet_units") == "grams a day":       # no source says how many grams a cup holds, so grams are not compared with the limit
        return None
    return float(q) / (16 if a.get("pellet_units") == "tablespoons a day" else 1)


def rubric_answers(a, p):
    m, lb = p.get("age_months", 24), core.weight_lb(a)
    top = p.get("adult_weight_lb", "").split("-")[-1]
    heavy = a.get("body_condition") in ("Overweight", "Obese")
    fw = min(lb, float(top)) if lb and heavy and top else lb          # overweight: feed for the top of the breed's usual weight. VALIDATE
    beh, sk = a.get("behaviors") or [], a.get("skin") or []
    r = dict(age_months=m, expecting=p["expecting"], weight_lb=lb, feed_lb=fw, bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")))
    r["medical_answered"] = any(a.get(k) for k in ("vac_rhd", "last_vet_visit", "conditions", "droppings"))
    r["no_vaccine"] = a.get("vac_rhd") in ("Overdue", "Never given", "Not sure")
    r["not_spayed"] = a.get("sex") == "Female" and a.get("spay_neuter") == "Not Spayed / Neutered" and m >= 12 and not p["expecting"]
    r["exam_months"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0)
    r["droppings"] = a.get("droppings") in ("Fewer or smaller", "None in 12 hours", "Soft and stuck to the bottom")
    r["hay"] = a.get("hay")
    cups = pellet_cups(a)
    r["pellets_high"] = m >= 12 and (r["bcs"] or 5) > 3 and not p["expecting"] and (a.get("pellet_units") == "Bowl always full" or bool(cups and lb and cups > fw * PELLET_CUPS_PER_LB * 1.25))   # 25% leeway
    r["pellet_mix"] = a.get("pellet_type") == "Mix with seeds, corn or dried fruit"
    r["alfalfa"] = m >= 12 and not p["expecting"] and (a.get("hay_type") in ("Alfalfa hay", "A mix of both") or a.get("pellet_type") == "Plain, alfalfa-based")
    r["greens"], r["sweets"], r["water_gaps"] = a.get("greens"), a.get("treats") == "Sweet or starchy treats most days", a.get("water") == "Sometimes runs out"
    if p["expecting"] or a.get("vet_rest") == "Yes":
        r["activity_unscored"] = p["expecting"] or "rest"
    elif a.get("run_space"):
        r["run_space"] = a["run_space"]
        r["caged"] = a.get("housing") in ("Cage most of the day", "Outdoor hutch")
    r["behavior_answered"] = bool(a.get("company") or beh or a.get("hiding_place"))
    r["alone"], r["with_pig"] = a.get("company") in ("No other rabbit", "Other rabbits, kept apart"), a.get("company") == "Shares with a guinea pig"
    r["aggressive"], r["sprays"], r["wires"] = "Bites, lunges or growls" in beh, "Sprays or mounts" in beh, "Chews wires or furniture" in beh
    r["fearful"], r["outside_box"], r["no_hide"] = any(x in beh for x in ("Hides most of the day", "Thumps or panics often")), "Pees or poops outside the box" in beh, a.get("hiding_place") == "No"
    r["hygiene_answered"] = any(a.get(k) not in (None, "") for k in ("litter_cleaning", "brushing", "nails", "bottom_check"))
    r["brush_target"] = 7 if p["coat"] == "Long" else 2
    if a.get("brushing") not in (None, ""):
        r["brushing"] = float(a["brushing"])
    r["nails_overdue"], r["bottom_never"], r["wire"] = a.get("nails") in ("Overdue or not sure", "Overgrown", "Broken or bleeding"), a.get("bottom_check") == "Rarely or never", a.get("floor") == "Wire"
    r["litter_dirty"], r["litter_unsafe"] = a.get("litter_cleaning") in ("A few times a week", "Weekly or less"), a.get("litter_type") in ("Wood shavings", "Clay or clumping litter")
    r["heels"] = "Sore or bare heels" in sk
    return r
