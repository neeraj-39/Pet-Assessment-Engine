#!/usr/bin/env python3
"""Draft scoring for the Spencera Health Scorecard (horse).

ALL numbers here are DRAFT proposals (Horse Engine Design Note v0.1, approved by Neeraj 22 Dec 2026), not published values. No reference scorecard exists for horses.
Area = peer benchmark minus penalties (floor 0). A missing area is dropped and the weights renormalised.
Weights, peers and bands are the same as dog and cat; the penalties are horse-specific.
Horse-only rule: when any area is under 50, the overall label can't be better than "Needs attention". The number does not change.
"""
import json, sys
from ..dog import rubric as dog

WEIGHTS, PEER, BANDS = dog.WEIGHTS, dog.PEER, dog.BANDS
band, rnd = dog.band, dog.rnd
BCS_PEN = {1: 40, 2: 28, 3: 16, 4: 0, 5: 0, 6: 0, 7: 16, 8: 28, 9: 40}
TURNOUT_TARGET = 12          # hours a day. Weak evidence (E36, a student thesis): needs the vet's judgment
CAP_BELOW, CAP_LABEL = 50, "Needs attention"
EXPECTING = ("pregnant", "nursing", "both")

# (area, id, points, reason, test). One table feeds the score, the "Why" line and the review document, so they can't drift apart.
PENALTIES = [
    ("medical", "core", 10, "core vaccines not confirmed current", lambda r: r.get("core_vaccines_current") is False),
    ("medical", "laminitis_plan", 6, "past laminitis with no plan", lambda r: r.get("laminitis_no_plan")),
    ("medical", "exam", 5, "wellness exam overdue", lambda r: r.get("months_since_wellness_exam", 0) > r.get("exam_every", 12)),
    ("medical", "no_deworming", 5, "no deworming in the last year", lambda r: r.get("no_deworming")),
    ("medical", "no_fec", 4, "no fecal egg count in the last year", lambda r: r.get("no_fec")),
    ("medical", "ppid", 4, "signs of PPID with no recent test", lambda r: r.get("ppid_untested")),
    ("medical", "fixed_deworming", 3, "deworming by the calendar or by rotation", lambda r: r.get("fixed_deworming")),
    ("medical", "coggins", 3, "travels or boards without a Coggins test in 12 months", lambda r: r.get("coggins_due")),
    ("nutritional", "forage_very_low", 16, "hay under 1% of body weight", lambda r: r.get("forage_pct_dm", 9) < 1.0),
    ("nutritional", "forage_low", 10, "not enough hay for the body weight", lambda r: 1.0 <= r.get("forage_pct_dm", 9) < r.get("forage_target_pct", 1.5)),
    ("nutritional", "grain_meal", 8, "grain meals too large", lambda r: r.get("grain_meal_pct", 0) > 0.5),
    ("nutritional", "crest", 8, "thick crest on the neck", lambda r: r.get("thick_crest")),
    ("nutritional", "risk_grazing", 8, "grazing with a laminitis risk", lambda r: r.get("risk_grazing")),
    ("nutritional", "water", 8, "water not always available", lambda r: r.get("water_gaps")),
    ("nutritional", "salt", 3, "no salt", lambda r: r.get("no_salt")),
    ("activity", "no_exercise", 5, "overweight and not exercised", lambda r: r.get("needs_exercise")),
    ("behavioral", "alone", 8, "no physical contact with other horses", lambda r: r.get("no_company")),
    ("behavioral", "dangerous", 8, "biting, kicking, bucking or rearing", lambda r: r.get("dangerous")),
    ("behavioral", "vice", 6, "a repeated stall habit", lambda r: r.get("vices")),
    ("behavioral", "handling", 4, "hard to catch, load or shoe", lambda r: r.get("hard_to_handle")),
    ("behavioral", "upset", 4, "upset when alone", lambda r: r.get("upset_alone")),
    ("hygiene", "farrier_long", 12, "farrier visit more than 12 weeks ago", lambda r: r.get("farrier_weeks", 0) > 12),
    ("hygiene", "farrier", 8, "farrier visit 9-12 weeks ago", lambda r: 8 < r.get("farrier_weeks", 0) <= 12),
    ("hygiene", "dental", 8, "dental exam overdue", lambda r: r.get("dental_months", 0) > 12),
    ("hygiene", "shelter", 4, "no shelter", lambda r: r.get("no_shelter")),
    ("hygiene", "tack", 4, "saddle fit never checked", lambda r: r.get("tack_never")),
    ("hygiene", "picking", 3, "feet picked out under 3 times a week", lambda r: r.get("hoof_picking", 9) < 3),
    ("hygiene", "grooming", 3, "groomed less than once a week", lambda r: r.get("grooming", 9) < 1),
    ("hygiene", "flies", 3, "no fly control", lambda r: r.get("no_fly_control")),
]


def turnout_penalty(hours):
    return min(20, rnd(max(0.0, (TURNOUT_TARGET - hours) / TURNOUT_TARGET) * 30))


def hits(area, r):
    """[(points, reason)] for one area."""
    out = []
    if area == "nutritional" and r.get("repro") not in EXPECTING and BCS_PEN.get(r.get("bcs"), 0):   # weight changes are expected in foal and nursing
        out.append((BCS_PEN[r["bcs"]], f"{'under' if r['bcs'] <= 3 else 'over'}weight (body condition {r['bcs']} of 9)"))
    if area == "activity" and turnout_penalty(r["turnout_hours"]):
        out.append((turnout_penalty(r["turnout_hours"]), f"{r['turnout_hours']:g} of {TURNOUT_TARGET} target hours of turnout a day"))
    return out + [(pts, why) for ar, _, pts, why, test in PENALTIES if ar == area and test(r)]


def scored(area, r):
    return {"medical": r.get("medical_answered", True), "nutritional": "bcs" in r, "activity": "turnout_hours" in r,
            "behavioral": r.get("behavior_answered"), "hygiene": r.get("hygiene_answered")}[area]


def feeding(r):
    """Daily targets for the report. VALIDATE. No calorie or weight-loss number for mares in foal or nursing, youngsters or very thin horses."""
    w = r.get("weight_lb")
    if not w:
        return None
    kg, bcs, expecting = w / 2.2046, r.get("bcs"), r.get("repro") in EXPECTING
    out = {"weight_lb": round(w), "water_gal_min": round(kg * (0.12 if r.get("repro") in ("nursing", "both") else 0.05) / 3.785, 1), "grain_meal_max_lb": round(w * 0.005, 1)}
    if r.get("repro") in ("nursing", "both"):
        out["water_gal_max"] = round(kg * 0.14 / 3.785, 1)                  # E40: 12-14 L per 100 kg while nursing
    if r.get("age_months", 96) < 24:
        out["none"] = "growing"
        return out
    if bcs in (1, 2):
        out["none"] = "very_thin"
        return out
    lo, hi = (1.4, 1.7) if (bcs or 5) >= 7 and not expecting else (1.5 / 0.88, 2.0 / 0.88)      # % of body weight, as fed (E17; E03)
    out.update(hay_low_lb=rnd(w * lo / 100), hay_high_lb=rnd(w * hi / 100), loss=(bcs or 5) >= 7 and not expecting,
               salt_oz=round(kg * 0.02 * 1.7 / 28.35, 1))
    if expecting:
        out["none"] = r["repro"]
    elif out["loss"]:
        out["loss_low_lb"], out["loss_high_lb"] = rnd(w * 0.005), rnd(w * 0.01)
    elif bcs and r.get("work_level"):
        base, f = (0.0363, 1.9) if r["work_level"] == "Very heavy work" else (0.0333, r["work_factor"])
        out["energy_mcal"] = round(kg * base * f, 1)
    return out


def main(r):
    out = {"areas": {}}
    for k in WEIGHTS:
        if scored(k, r):
            s = max(0, PEER[k] - sum(p for p, _ in hits(k, r)))
            out["areas"][k] = {"score": s, "peer": PEER[k], "weight": WEIGHTS[k], "band": band(s)}
    ar = out["areas"]
    out["areas_used"] = f"{len(ar)} of 5"
    if ar:
        tw = sum(WEIGHTS[k] for k in ar)
        out["overall"] = rnd(sum(v["score"] * WEIGHTS[k] for k, v in ar.items()) / tw)
        out["peer_overall"] = rnd(sum(v["peer"] * WEIGHTS[k] for k, v in ar.items()) / tw)
        out["gap"] = out["peer_overall"] - out["overall"]
        out["band"] = band(out["overall"])
        low = [k for k, v in ar.items() if v["score"] < CAP_BELOW]
        if low and out["overall"] >= 70:
            out["band"], out["label_capped_by"] = CAP_LABEL, low
        out["biggest_gap_area"] = max(ar, key=lambda k: ar[k]["peer"] - ar[k]["score"])
    out["activity_target_hours"] = TURNOUT_TARGET
    out["feeding"] = feeding(r)
    return out


if __name__ == "__main__":
    print(json.dumps(main(json.load(open(sys.argv[1]))), indent=2))
