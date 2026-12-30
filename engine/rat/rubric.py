"""Draft points for the rat engine. ALL numbers are Spencera proposals pending vet review (Clinical Review Small Mammals 2 v1.0, section 5)."""
from ..shared import core, pocket
from .mapping import OUT_MINUTES

# (area, answer flag in mapping.rubric_answers, points lost, reason in the report). Body condition points are shared: see BCS_PEN in engine/shared/core.py
POINTS = [
    ("medical", "exam", 8, "check-up overdue"),
    ("medical", "weighing", 4, "rarely weighed"),
    ("medical", "smoke", 6, "smoke or sprays near the cage"),
    ("nutritional", "no_pellets", 15, "no pellets or lab blocks"),
    ("nutritional", "seeds_too", 3, "seeds as well as pellets"),
    ("nutritional", "sugary", 6, "sugary or fatty treats"),
    ("nutritional", "treats", 5, "treats every day"),
    ("nutritional", "bowl", 4, "too much dry food"),
    ("nutritional", "water", 8, "water runs out"),
    ("activity", "wire_wheel", 6, "wire or mesh wheel"),
    ("activity", "small_wheel", 4, "wheel under 12 inches"),
    ("behavioral", "alone", 12, "lives alone"),
    ("behavioral", "fights", 12, "fights with another rat"),
    ("behavioral", "mixed", 10, "shares with another kind of animal"),
    ("behavioral", "no_hide", 6, "no nest box or hiding place"),
    ("behavioral", "pulls_fur", 4, "pulls out fur"),
    ("behavioral", "no_chews", 3, "nothing safe to chew"),
    ("hygiene", "bad_bedding", 10, "pine, cedar or other wood shavings"),
    ("hygiene", "glass", 6, "glass tank or plastic bin"),
    ("hygiene", "wire", 8, "wire floor"),
    ("hygiene", "spot", 6, "wet bedding not removed daily"),
    ("hygiene", "clean_late", 5, "whole cage not cleaned weekly"),
    ("hygiene", "nails", 3, "nails overgrown"),
]
PENALTIES = pocket.penalties(POINTS)
scored = pocket.scored


def extra(area, r):
    """Up to 15 points for a small cage, in proportion (10% too small = 2, half the size = 11), and up to 10 for too little time out (15 minutes = 5, none = 10)."""
    out = []
    if area == "activity":
        pts = core.shortfall(r.get("cage_share", 1.0), 1.0, 15)
        if pts:
            out.append((pts, f"cage floor of {r['cage_sqin']} sq in, {r['floor_need']} needed" if r["cage_sqin"] < r["floor_need"] else "cage too low, 24 inches needed"))
        if r.get("out_minutes") is not None and r["out_minutes"] < OUT_MINUTES:
            out.append((core.rnd((OUT_MINUTES - r["out_minutes"]) / OUT_MINUTES * 10), f"{r['out_minutes']:g} minutes a day out of the cage, {OUT_MINUTES} needed"))
    return [x for x in out if x[0]]


def targets(r):
    """Amounts and sizes shown in the report. No food amount for pups, thin, pregnant or nursing rats."""
    out = {"cage_sqin": r["floor_need"], "out_minutes": OUT_MINUTES}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 3:
        out["food"] = "about 15-20 g"
    return out
