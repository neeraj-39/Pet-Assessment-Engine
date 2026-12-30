"""Draft points for the gerbil engine. ALL numbers are Spencera proposals pending vet review (Clinical Review Small Mammals 2 v1.0, section 5)."""
from ..exotic import core, pocket

# (area, answer flag in mapping.rubric_answers, points lost, reason in the report). Body condition points are shared: see BCS_PEN in engine/exotic/core.py
POINTS = [
    ("medical", "exam", 8, "check-up overdue"),
    ("medical", "weighing", 4, "rarely weighed"),
    ("medical", "tail_lift", 8, "picked up by the tail"),
    ("nutritional", "seeds_only", 15, "no pellets or complete food"),
    ("nutritional", "mix", 6, "seed and pellet mix"),
    ("nutritional", "sugary", 6, "sugary treats"),
    ("nutritional", "treats", 5, "treats every day"),
    ("nutritional", "bowl", 3, "too much dry food"),
    ("nutritional", "water", 8, "water runs out"),
    ("activity", "no_wheel", 6, "no wheel"),
    ("activity", "wire_wheel", 8, "slatted, wire or mesh wheel"),
    ("behavioral", "fights", 14, "fights with another gerbil"),
    ("behavioral", "mixed", 10, "shares with another kind of animal"),
    ("behavioral", "alone", 6, "lives alone"),
    ("behavioral", "thin_bedding", 8, "bedding too thin to dig in"),
    ("behavioral", "no_hide", 5, "no nest box or hiding place"),
    ("behavioral", "bars", 4, "chews the bars or digs in one corner for hours"),
    ("behavioral", "no_chews", 4, "nothing safe to chew"),
    ("hygiene", "damp", 6, "humidity of 50% or more"),
    ("hygiene", "bad_bedding", 8, "unsafe bedding"),
    ("hygiene", "wire", 8, "wire or mesh floor"),
    ("hygiene", "no_sand", 4, "no sand bath"),
    ("hygiene", "spot", 3, "wet bedding not removed daily"),
    ("hygiene", "clean_late", 4, "tank not cleaned every 3 weeks"),
    ("hygiene", "nails", 3, "nails overgrown"),
]
PENALTIES = pocket.penalties(POINTS)
scored = pocket.scored


def extra(area, r):
    """Up to 15 points for a small tank, in proportion: 10% too small = 2, half the size = 11."""
    if area != "activity" or "tank" not in r:
        return []
    pts = core.shortfall(r["tank"], r["tank_need"], 15)
    return [(pts, f"tank of {r['tank']:g} gallons, {r['tank_need']} needed")] if pts else []


def targets(r):
    """Amounts and sizes shown in the report. No food amount for pups, thin, pregnant or nursing gerbils."""
    out = {"tank_gallons": r["tank_need"]}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 3:
        out["food"] = "5-8 g"
    return out
