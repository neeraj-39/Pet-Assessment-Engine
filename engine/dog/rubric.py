#!/usr/bin/env python3
"""Draft scoring for the Spencera Health Scorecard (dog).

Usage: score.py answers.json   -> JSON with area scores, peer reference, overall, band, biggest gap,
                                  ideal weight, calories, water, treat budget, nutrient minimums.
ALL numbers here are DRAFT, calibrated to reproduce the sample scorecard (Milo 73/100).
The method and weights are still waiting for vet-panel approval. Owners see "a guide, not a diagnosis" instead (31 Dec 2026).
Area = peer benchmark minus penalties (floor 0). Missing area (None) is dropped and weights renormalised.
"""
import json, sys

WEIGHTS = {"medical": 25, "nutritional": 25, "activity": 20, "behavioral": 15, "hygiene": 15}
PEER = {"medical": 88, "nutritional": 88, "activity": 85, "behavioral": 85, "hygiene": 85}  # illustrative benchmarks
BANDS = [(85, "Doing well"), (70, "Good, a few to-dos"), (50, "Needs attention"), (0, "Talk to your vet")]
BCS_PEN = {1: 40, 2: 28, 3: 16, 4: 0, 5: 0, 6: 16, 7: 24, 8: 32, 9: 40}
ACTIVITY_TARGET_MIN = {"Sporting": 60, "Herding": 60, "Working": 60, "Hound": 60, "Terrier": 60, "Non-Sporting": 40, "Toy": 30, "Mixed": 45, "Designer": 60}
NUTRIENTS_PER_1000KCAL = [  # AAFCO adult maintenance minimums as printed in the template
    ("Protein", 45, "g"), ("Fat", 13.8, "g"), ("Calcium", 1.25, "g"), ("Phosphorus", 1.0, "g"),
    ("Zinc", 20, "mg"), ("Vitamin A", 1250, "IU"), ("Vitamin D", 125, "IU"), ("Vitamin E", 12.5, "IU")]


def band(s):
    return next(label for lo, label in BANDS if s >= lo)


def r5(x):
    return int(x / 5 + 0.5) * 5


def rnd(x):
    return int(x + 0.5)


def r10(x):
    """Round calories to about 2%: whole kcal under 100, nearest 5 under 1,000, nearest 10 above.
    Rounding everything to 10 was up to 8% off for toy dogs and small puppies."""
    step = 1 if x < 100 else 5 if x < 1000 else 10
    return int(x / step + 0.5) * step


def medical(a):
    p = 0
    p += min(12, 3 * a.get("heartworm_months_missed", 0))
    if a.get("core_vaccines_current") is False: p += 10
    if a.get("flea_tick_current") is False: p += 5
    limit = 6 if a.get("life_stage") in ("Senior", "Geriatric") else 12
    if a.get("months_since_wellness_exam", 0) > limit: p += 5
    if a.get("joint_risk_breed") and not a.get("joint_plan"): p += 4
    p += a.get("concern_points", 0)      # reported health concerns: see urgency.concern_points
    return p


LOSING_WEIGHT_PEN = 16   # VALIDATE: same as one step off ideal. Dr. Anil's rule 1 asks for a penalty but gives no number


def weight_penalty(a):
    """One weight penalty at most (Dr. Anil): none while pregnant or nursing; unexplained weight loss replaces the body-condition penalty."""
    if a.get("repro") in ("pregnant", "nursing"):
        return 0
    if a.get("active_cancer") and (a["bcs"] or 0) >= 6 and not a.get("losing_weight"):
        return 0   # active cancer: extra weight is the vet's or oncologist's call, so it costs no points
    return LOSING_WEIGHT_PEN if a.get("losing_weight") else BCS_PEN.get(a["bcs"], 0)


def nutritional(a):
    p = weight_penalty(a)
    if a.get("complete_balanced_food") is False: p += 8
    if a.get("treats_over_10pct"): p += 4
    if a.get("food_stage_mismatch"): p += 5          # DRAFT: food life stage does not match the dog
    return p


def activity(a):
    target = a.get("activity_target_min") or ACTIVITY_TARGET_MIN.get(a.get("group", "Mixed"), 45)
    short = max(0.0, (target - a["activity_min_per_day"]) / target)
    return min(30, rnd(short * 48)), target


def behavioral(a):
    p = 0
    if a.get("destructive_when_alone"): p += 3
    if a.get("hours_alone", 0) > 8: p += 4
    if a.get("not_crate_trained"): p += 2
    if a.get("fear_or_aggression"): p += 8
    if a.get("no_basic_training"): p += 4
    if a.get("separation_anxiety_signs"): p += 8
    return p


def hygiene(a):
    p = 0
    if a.get("brushes_per_week", 0) < a.get("brushing_target_per_week", 1): p += 7
    if a.get("nails_overdue"): p += 8
    if not a.get("dental_routine", True): p += 10
    if a.get("floppy_ears") and not a.get("ears_checked_weekly", True): p += 3
    return p


def ideal_weight(w, bcs):
    if bcs in (4, 5): return w
    step = 0.10
    return w / (1 + step * (bcs - 5)) if bcs > 5 else w / (1 - step * (5 - bcs))


def main(a):
    out = {"areas": {}}
    detail = {}
    pens = {"medical": medical(a) if a.get("medical_answered", True) else None,
            "nutritional": nutritional(a) if "bcs" in a else None,
            "hygiene": hygiene(a) if "brushes_per_week" in a else None,
            "behavioral": behavioral(a) if "hours_alone" in a else None}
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
    if "weight_lb" in a and plan.get("factor"):  # nutrition numbers: Clinical Review v1.2 section 5.1
        w = a["weight_lb"]
        iw = w / plan.get("ideal_div", 1.0)
        kg = iw / 2.2046
        rer = 70 * kg ** 0.75
        factor = plan["factor"]
        total = rer * factor
        treats = 0 if a.get("no_treats") else total * 0.10
        months = a.get("age_months", 36)
        meals_n = 4 if a.get("tiny_puppy") and months < 4 else 3 if a.get("life_stage") == "Puppy" and months <= 5 else 2   # tiny puppies: 3-4 small meals (Dr. Anil)
        out["nutrition"] = {"ideal_weight_lb": round(iw), "ideal_weight_estimated": plan.get("ideal_div", 1.0) != 1.0,
            "overweight_lb": round(w - iw), "rer_kcal": r10(rer), "kcal_factor": factor, "kcal_basis": plan.get("basis", ""),
            "weight_loss": bool(plan.get("loss")), "underweight": bool(plan.get("underweight")),
            "total_kcal": r10(total), "range_low": r10(total * 0.8), "range_high": r10(total * 1.2),
            "meal_kcal": r10(total - treats), "meal_kcal_exact": total - treats, "meals_per_day": meals_n, "per_meal_kcal": r10((total - treats) / meals_n),
            "treat_kcal": r10(treats), "water_floz": rnd(total / 29.57), "water_upper_floz": rnd(iw),
            "nutrients": [{"name": n, "per_1000": v, "daily": round(v * total / 1000, 1 if v < 100 else 0), "unit": u} for n, v, u in NUTRIENTS_PER_1000KCAL]}
    elif plan.get("none"):
        out["nutrition_none"] = plan["none"]
    # DRAFT: calories fed more than 15% above or below the meal target costs 8 nutrition points
    n = out.get("nutrition")
    if n and a.get("kcal_fed") and "nutritional" in out["areas"]:
        diff = (a["kcal_fed"] - n["meal_kcal_exact"]) / n["meal_kcal_exact"]  # exact target, so rounding never flips the penalty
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
