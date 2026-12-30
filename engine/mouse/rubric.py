"""Draft points for the mouse engine. ALL numbers are Spencera proposals pending vet review (Clinical Review Small Mammals 2 v1.0, section 5)."""
from ..shared import core, pocket

# (area, answer flag in mapping.rubric_answers, points lost, reason in the report). Body condition points are shared: see BCS_PEN in engine/shared/core.py
POINTS = [
    ("medical", "exam", 8, "check-up overdue"),
    ("medical", "weighing", 4, "rarely weighed"),
    ("medical", "both_sexes", 6, "males and females live together"),
    ("nutritional", "no_pellets", 15, "no pellets or lab blocks"),
    ("nutritional", "seeds_too", 3, "seeds as well as pellets"),
    ("nutritional", "sugary", 6, "sugary or fatty treats"),
    ("nutritional", "treats", 5, "treats every day"),
    ("nutritional", "bowl", 3, "too much dry food"),
    ("nutritional", "water", 12, "water runs out"),
    ("activity", "no_wheel", 8, "no wheel"),
    ("activity", "wire_wheel", 6, "wire or mesh wheel"),
    ("behavioral", "fights", 14, "fights with another mouse"),
    ("behavioral", "mixed", 10, "shares with another kind of animal"),
    ("behavioral", "alone", 8, "a female living alone"),
    ("behavioral", "no_nest", 6, "no nest box, or no nesting material"),
    ("behavioral", "pulls_fur", 4, "chews fur"),
    ("behavioral", "quiet_nights", 5, "barely comes out at night"),
    ("behavioral", "no_chews", 3, "nothing safe to chew"),
    ("hygiene", "bad_bedding", 8, "pine or cedar bedding"),
    ("hygiene", "wire", 8, "wire floor"),
    ("hygiene", "spot", 5, "wet bedding not removed daily"),
    ("hygiene", "clean_late", 5, "whole cage not cleaned weekly"),
    ("hygiene", "nails", 3, "nails overgrown"),
]
PENALTIES = pocket.penalties(POINTS)
scored = pocket.scored


def extra(area, r):
    """Up to 15 points for a small cage, in proportion: 10% too small = 2, half the size = 11."""
    if area != "activity" or "cage_sqin" not in r:
        return []
    pts = core.shortfall(r["cage_sqin"], r["floor_need"], 15)
    return [(pts, f"cage floor of {r['cage_sqin']} sq in, {r['floor_need']} needed")] if pts else []


def targets(r):
    """Amounts and sizes shown in the report. No food amount for pups, thin, pregnant or nursing mice."""
    out = {"cage_sqin": r["floor_need"]}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 3:
        out["food"] = "3-5 g"
    return out
