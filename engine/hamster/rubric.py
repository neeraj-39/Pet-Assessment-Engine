"""Points for hamsters. Spencera proposals; Dr. Anil found the points reasonable (December 2026). There is no sample scorecard to calibrate to."""
from ..shared import core
from .mapping import CAGE_SQIN, FOOD_G

PENALTIES = [
    ("medical", "exam", 8, "check-up overdue", lambda r: r["exam_months"] > 12),
    ("medical", "weighing", 4, "rarely weighed", lambda r: r["weighing_rare"]),
    ("nutritional", "seeds_only", 15, "mostly seeds, no pellets or complete food", lambda r: r["seeds_only"]),
    ("nutritional", "no_complete", 15, "no pellets or complete food", lambda r: r["no_complete"]),
    ("nutritional", "seeds_too", 3, "seeds as well as pellets", lambda r: r["seeds_too"]),
    ("nutritional", "sugary", 6, "sugary treats", lambda r: r["sugary"]),
    ("nutritional", "treats", 5, "treats every day", lambda r: r["treats_daily"]),
    ("nutritional", "bowl", 3, "too much dry food", lambda r: r["bowl_full"]),
    ("nutritional", "water", 8, "water runs out", lambda r: r["water_gaps"]),
    ("activity", "no_wheel", 10, "no wheel", lambda r: r.get("wheel") == "No wheel"),
    ("activity", "wire_wheel", 8, "wire or mesh wheel", lambda r: r.get("wheel") == "Wire or mesh"),
    ("activity", "small_wheel", 6, "wheel too small", lambda r: r.get("wheel") == "Solid, but small"),
    ("activity", "ball", 4, "uses an exercise ball", lambda r: r.get("ball")),      # VALIDATE: was only for long or unwatched time; Dr. Anil advises against balls
    ("behavioral", "fights", 14, "fights with another hamster", lambda r: r["fights"]),
    ("behavioral", "mixed", 10, "shares with another kind of animal", lambda r: r["mixed"]),
    ("behavioral", "shares", 6, "lives with another hamster", lambda r: r["shares"]),
    ("behavioral", "no_hide", 6, "no nest box or hiding place", lambda r: r["no_hide"]),
    ("behavioral", "thin_bedding", 5, "bedding too thin to dig in", lambda r: r["thin_bedding"]),
    ("behavioral", "quiet_nights", 5, "barely comes out at night", lambda r: r["quiet_nights"]),
    ("behavioral", "bars", 4, "chews the bars or tries to escape", lambda r: r["bars"]),
    ("behavioral", "bites", 4, "bites or lunges", lambda r: r["bites"]),
    ("behavioral", "no_chews", 3, "nothing safe to chew", lambda r: r["no_chews"]),
    ("hygiene", "bedding", 8, "unsafe bedding", lambda r: r["bad_bedding"]),
    ("hygiene", "wire", 8, "wire floor", lambda r: r["wire"]),
    ("hygiene", "dirty", 5, "wet or dirty bottom", lambda r: r["dirty"]),
    ("hygiene", "spot", 5, "wet bedding not removed daily", lambda r: r["spot_late"]),
    ("hygiene", "clean", 4, "whole cage not cleaned weekly", lambda r: r["clean_late"]),
    ("hygiene", "nails", 3, "nails overgrown", lambda r: r["nails_overdue"]),
]


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": bool(r.get("wheel")), "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def extra(area, r):
    if area != "activity" or "cage_sqin" not in r:
        return []
    pts = core.shortfall(r["cage_sqin"], CAGE_SQIN, 15)
    return [(pts, f"cage floor of {r['cage_sqin']} sq in, {CAGE_SQIN} needed")] if pts else []


def targets(r):
    """Amounts and sizes shown in the report."""
    out = {"cage_sqin": CAGE_SQIN, "wheel_in": r["wheel_in"]}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 3:
        heavy = (r["bcs"] or 5) >= 7
        if r["group"] in FOOD_G:
            out["food"] = "a little under 1 tablespoon (10 g)" if heavy else "about 1 tablespoon (10 g)"
        else:
            out["food"] = "about 5 g (about 1 teaspoon)" if heavy else "5-8 g (about 1 teaspoon)"
    return out
