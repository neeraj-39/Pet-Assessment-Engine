"""Points for guinea pigs. Spencera proposals; Dr. Anil found the points reasonable (December 2026). There is no sample scorecard to calibrate to."""

C_ADULT, C_MORE = (10, 25), 30        # GP17: mg of vitamin C per kg a day for adults; at least 30 when growing, pregnant, nursing or ill
from ..exotic import core

PENALTIES = [
    ("medical", "exam", 8, "check-up overdue", lambda r: r["exam_months"] > 12),
    ("medical", "unsafe_mix", 8, "males and females together", lambda r: r["unsafe_mix"]),
    ("medical", "signs", 5, "signs a vet should check", lambda r: r["vet_signs"]),
    ("medical", "weighing", 4, "rarely weighed", lambda r: r["weighing_rare"]),
    ("nutritional", "vitamin_c", 15, "no reliable vitamin C", lambda r: r["no_c"]),
    ("nutritional", "hay_none", 20, "little or no hay", lambda r: r["hay"] == "Little or none"),
    ("nutritional", "hay_some", 10, "hay runs out", lambda r: r["hay"] == "Some, but it runs out"),
    ("nutritional", "greens_rare", 6, "few or no greens", lambda r: r["greens"] == "Rarely or never"),
    ("nutritional", "greens_some", 3, "greens not daily", lambda r: r["greens"] == "A few times a week"),
    ("nutritional", "pellets", 5, "too many pellets", lambda r: r["pellets_high"]),
    ("nutritional", "pellet_wrong", 5, "wrong kind of pellets", lambda r: r["pellet_wrong"]),
    ("nutritional", "alfalfa", 5, "alfalfa for an adult", lambda r: r["alfalfa"]),
    ("nutritional", "sweets", 5, "sweet treats most days", lambda r: r["sweets"]),
    ("nutritional", "water", 8, "water runs out", lambda r: r["water_gaps"]),
    ("activity", "floor_some", 4, "floor time not daily", lambda r: r.get("floor_time") == "A few times a week"),
    ("activity", "floor_rare", 10, "little or no floor time", lambda r: r.get("floor_time") == "Rarely or never"),
    ("behavioral", "alone", 8, "lives alone", lambda r: r["alone"]),
    ("behavioral", "with_rabbit", 8, "shares with a rabbit", lambda r: r["with_rabbit"]),
    ("behavioral", "fights", 6, "fights with cage mates", lambda r: r["fights"]),
    ("behavioral", "fearful", 5, "hides most of the day", lambda r: r["fearful"]),
    ("behavioral", "no_hide", 5, "no hiding place", lambda r: r["no_hide"]),
    ("behavioral", "bites", 4, "bites or chatters at people", lambda r: r["bites"]),
    ("behavioral", "barbers", 4, "chews fur", lambda r: r["barbers"]),
    ("behavioral", "bars", 3, "chews the bars", lambda r: r["bars"]),
    ("hygiene", "wire", 8, "wire floor", lambda r: r["wire"]),
    ("hygiene", "sore_feet", 5, "sore feet", lambda r: r["sore_feet"]),
    ("hygiene", "feet_never", 5, "feet rarely checked", lambda r: r["feet_never"]),
    ("hygiene", "spot", 5, "wet bedding not removed daily", lambda r: r["spot_late"]),
    ("hygiene", "clean", 4, "whole cage not cleaned weekly", lambda r: r["clean_late"]),
    ("hygiene", "bedding", 5, "unsafe bedding", lambda r: r["bad_bedding"]),
    ("hygiene", "nails", 4, "nails overdue", lambda r: r["nails_overdue"]),
    ("hygiene", "brushing", 3, "brushing below target", lambda r: r.get("brushing", 99) < r["brush_target"]),
]


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": bool(r.get("floor_time")), "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def extra(area, r):
    if area != "activity" or "cage_sqft" not in r:
        return []
    pts = core.shortfall(r["cage_sqft"], r["cage_need"], 15)
    return [(pts, f"cage of {r['cage_sqft']:g} sq ft, {r['cage_need']:g} needed")] if pts else []


def targets(r):
    """Vitamin C and food amounts for the report."""
    out = {"cage_need": r["cage_need"]}
    lb = r.get("weight_lb")
    if lb:
        kg = lb / 2.20462
        out["vitamin_c_ill_mg"] = core.rnd(kg * C_MORE)
        if r["expecting"] or r["age_months"] < 6:
            out["vitamin_c_mg"] = out["vitamin_c_ill_mg"]
        else:
            out["vitamin_c_mg"], out["vitamin_c_max_mg"] = (core.rnd(kg * x) for x in C_ADULT)
        out["greens_cups"] = max(0.25, round(lb / 4 * 4) / 4)                                 # GP03: 1/2 cup per 2 lb
    if r["age_months"] >= 6 and not r["expecting"] and (r["bcs"] or 5) > 3:
        out["pellet_tbsp"] = "1" if (r["bcs"] or 5) >= 7 else "1-2"
    return out
