#!/usr/bin/env python3
"""Draft scoring for the Spencera Health Scorecard (cat).

ALL numbers here are DRAFT. They were calibrated to the Kitty sample scorecard (69/100, healthy peer 87); with Dr. Anil's lighter behavior
points (24 Dec 2026) Kitty scores 70.
The method and weights are still waiting for vet-panel approval. Owners see "a guide, not a diagnosis" instead (31 Dec 2026).
Area = peer benchmark minus penalties (floor 0). Missing area (None) is dropped and weights renormalised.
Weights, peers and bands are the same as the dog scorecard; the penalties are cat-specific.
"""
import json, sys
from ..dog import rubric as dog

WEIGHTS, PEER, BANDS = dog.WEIGHTS, dog.PEER, dog.BANDS
band, rnd, r10 = dog.band, dog.rnd, dog.r10
BCS_PEN = {1: 40, 2: 28, 3: 16, 4: 0, 5: 0, 6: 12, 7: 20, 8: 28, 9: 36}   # DRAFT: lower than the dog table (cats gain weight in smaller steps)
ACTIVITY_TARGET_MIN = 30
NUTRIENTS_PER_1000KCAL = [  # AAFCO adult-maintenance minimums for cats, as printed in the Kitty sample: (name, per 1,000 kcal, unit)
    ("Protein", 65, "g"), ("Fat", 22.5, "g"), ("Calcium", 1.5, "g"), ("Phosphorus", 1.25, "g"), ("Zinc", 18.8, "mg"),
    ("Taurine (dry / wet food)", (250, 500), "mg"), ("Arachidonic acid", 50, "mg"), ("Vitamin A", 833, "IU"), ("Vitamin D", 70, "IU"), ("Vitamin E", 10, "IU")]


def r5(x):
    return int(x / 5 + 0.5) * 5


def half(x):
    return int(x * 2 + 0.5) / 2


def medical(a):
    p = 0
    p += min(6, 0.5 * a.get("heartworm_months_missed", 0))          # DRAFT: lower weight than the dog table; no treatment exists for cats, so prevention matters, but the sample caps it at 6
    if a.get("core_vaccines_current") is False: p += 10
    if a.get("flea_tick_current") is False: p += 5
    limit = 6 if a.get("life_stage") == "Senior" else 12
    if a.get("months_since_wellness_exam", 0) > limit: p += 5
    if a.get("retrovirus_unknown"): p += 3                           # FeLV / FIV status unknown
    if a.get("joint_risk_breed") and not a.get("joint_plan"): p += 4
    p += a.get("concern_points", 0)      # reported health concerns: see urgency.concern_points
    return int(p)


LOSING_WEIGHT_PEN = dog.LOSING_WEIGHT_PEN   # VALIDATE: Dr. Anil's rule 1 asks for a penalty but gives no number


def weight_penalty(a):
    """One weight penalty at most (Dr. Anil): none while pregnant or nursing; unexplained weight loss replaces the body-condition penalty."""
    if a.get("repro") in ("pregnant", "nursing"):
        return 0
    return LOSING_WEIGHT_PEN if a.get("losing_weight") else BCS_PEN.get(a["bcs"], 0)


def nutritional(a):
    p = weight_penalty(a)
    if a.get("complete_balanced_food") is False: p += 8
    if a.get("treats_over_10pct"): p += 4
    if a.get("food_stage_mismatch"): p += 5
    return p


def activity(a):
    target = ACTIVITY_TARGET_MIN
    short = max(0.0, (target - a["activity_min_per_day"]) / target)
    return min(25, rnd(short * 40)), target


def behavioral(a):
    p = 0
    # Dr. Anil, 24 Dec 2026: scratching and night-time activity are normal cat behavior, so they get advice and cost no points
    if a.get("litter_boxes", 0) < a.get("cats_in_home", 1) + 1: p += 2    # one box per cat, plus one (Dr. Anil: 2, was 4)
    if a.get("fear_or_aggression"): p += 8
    if a.get("outside_box"): p += 8
    if a.get("hours_alone", 0) > 12: p += 4
    if a.get("stress_signs"): p += 6
    if a.get("not_carrier_trained"): p += 2
    return p


def hygiene(a):
    p = 0
    if a.get("brushes_per_week", 0) < a.get("brushing_target_per_week", 1): p += 3
    if a.get("nails_overdue"): p += 4
    if not a.get("dental_routine", True): p += 10
    if a.get("ears_never_checked"): p += 2
    return p


def main(a):
    out = {"areas": {}}
    detail = {}
    pens = {"medical": medical(a) if a.get("medical_answered", True) else None,
            "nutritional": nutritional(a) if "bcs" in a else None,
            "hygiene": hygiene(a) if "brushes_per_week" in a else None,
            "behavioral": behavioral(a) if "litter_boxes" in a else None}
    if "activity_min_per_day" in a:
        pens["activity"], detail["activity_target_min"] = activity(a)
    else:
        pens["activity"] = None
    used = {k: v for k, v in pens.items() if v is not None}
    for k in WEIGHTS:
        if k in used:
            s = max(0, PEER[k] - used[k])
            out["areas"][k] = {"score": s, "peer": PEER[k], "weight": WEIGHTS[k], "band": band(s)}
    tw = sum(WEIGHTS[k] for k in out["areas"])
    ov = sum(v["score"] * WEIGHTS[k] for k, v in out["areas"].items()) / tw
    pv = sum(v["peer"] * WEIGHTS[k] for k, v in out["areas"].items()) / tw
    out["overall"], out["peer_overall"] = rnd(ov), rnd(pv)
    out["gap"] = out["peer_overall"] - out["overall"]
    out["band"] = band(out["overall"])
    out["areas_used"] = f"{len(out['areas'])} of 5"
    out["biggest_gap_area"] = max(out["areas"], key=lambda k: out["areas"][k]["peer"] - out["areas"][k]["score"])
    out.update(detail)
    plan = a.get("kcal_plan") or {}
    if "weight_lb" in a and plan.get("factor"):
        w = a["weight_lb"]
        iw = round(w / plan.get("ideal_div", 1.0), 1)      # ideal weight to one decimal place (Dr. Anil's cat guide)
        kg = iw / 2.2046
        rer = 70 * kg ** 0.75
        factor = plan["factor"]
        total = r5(rer * factor) if rer * factor < 1000 else r10(rer * factor)
        treats = 0 if a.get("no_treats") else total * 0.10
        meals = total - treats
        meals_n = 4 if a.get("life_stage") == "Kitten" and a.get("age_months", 48) < 6 else 3
        out["nutrition"] = {"ideal_weight_lb": int(iw) if iw == int(iw) else iw, "ideal_weight_estimated": plan.get("ideal_div", 1.0) != 1.0,
            "overweight_lb": round(w - iw, 1) if (w - iw) % 1 else int(w - iw), "rer_kcal": round(rer), "kcal_factor": factor, "kcal_basis": plan.get("basis", ""),
            "weight_loss": bool(plan.get("loss")), "underweight": bool(plan.get("underweight")),
            "total_kcal": total, "range_low": r5(total * 0.8), "range_high": r5(total * 1.2),
            "meal_kcal": round(total - round(treats)), "meal_kcal_exact": meals, "meals_per_day": meals_n, "per_meal_kcal": r5(meals / meals_n),
            "treat_kcal": round(treats), "water_floz": half(total / 29.57), "water_upper_floz": round(iw),
            "nutrients": [{"name": n, "per_1000": v, "unit": u,
                           "daily": tuple(round(x * total / 1000, 0) for x in v) if isinstance(v, tuple) else round(v * total / 1000, 2 if v < 5 else 1 if v < 100 else 0)}
                          for n, v, u in NUTRIENTS_PER_1000KCAL]}
    elif plan.get("none"):
        out["nutrition_none"] = plan["none"]
    n = out.get("nutrition")
    if n and a.get("kcal_fed") and "nutritional" in out["areas"]:
        diff = (a["kcal_fed"] - n["meal_kcal_exact"]) / n["meal_kcal_exact"]
        n["kcal_fed"], n["kcal_fed_diff_pct"] = a["kcal_fed"], round(diff * 100)
        if abs(diff) > 0.15:
            ar = out["areas"]["nutritional"]
            ar["score"] = max(0, ar["score"] - 8)
            ar["band"] = band(ar["score"])
            tw = sum(WEIGHTS[k] for k in out["areas"])
            out["overall"] = rnd(sum(v["score"] * WEIGHTS[k] for k, v in out["areas"].items()) / tw)
            out["gap"], out["band"] = out["peer_overall"] - out["overall"], band(out["overall"])
            out["biggest_gap_area"] = max(out["areas"], key=lambda k: out["areas"][k]["peer"] - out["areas"][k]["score"])
    return out


if __name__ == "__main__":
    print(json.dumps(main(json.load(open(sys.argv[1]))), indent=2))
