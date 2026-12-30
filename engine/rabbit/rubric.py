"""Points for rabbits. Spencera proposals; Dr. Anil found the points reasonable (December 2026). There is no sample scorecard to calibrate to."""
from ..shared import core

PENALTIES = [
    ("medical", "vaccine", 10, "RHDV2 vaccine not confirmed", lambda r: r["no_vaccine"]),
    ("medical", "not_spayed", 6, "not spayed", lambda r: r["not_spayed"]),
    ("medical", "exam", 5, "check-up overdue", lambda r: r["exam_months"] > 12),
    ("medical", "droppings", 5, "droppings not normal", lambda r: r["droppings"]),
    ("nutritional", "hay_none", 20, "little or no hay", lambda r: r["hay"] == "Little or none"),
    ("nutritional", "hay_some", 10, "hay runs out", lambda r: r["hay"] == "Some, but it runs out"),
    ("nutritional", "pellets", 6, "too many pellets", lambda r: r["pellets_high"]),
    ("nutritional", "mix", 6, "pellet mix with seeds or fruit", lambda r: r["pellet_mix"]),
    ("nutritional", "alfalfa", 5, "alfalfa for an adult", lambda r: r["alfalfa"]),
    ("nutritional", "greens_rare", 6, "few or no greens", lambda r: r["greens"] == "Rarely or never"),
    ("nutritional", "greens_some", 3, "greens not daily", lambda r: r["greens"] == "A few times a week"),
    ("nutritional", "sweets", 6, "sweet or starchy treats most days", lambda r: r["sweets"]),
    ("nutritional", "water", 8, "water runs out", lambda r: r["water_gaps"]),
    ("activity", "run_rare", 20, "rarely has room to run, stretch and stand up", lambda r: r.get("run_space") == "Rarely or never"),
    ("activity", "run_part", 10, "room to run only part of the day", lambda r: r.get("run_space") == "Only part of the day"),      # VALIDATE: replaces the 4-hour target he turned down
    ("activity", "caged", 5, "caged most of the day", lambda r: r.get("caged")),
    ("behavioral", "aggressive", 6, "bites, lunges or growls", lambda r: r["aggressive"]),
    ("behavioral", "fearful", 5, "hides or panics a lot", lambda r: r["fearful"]),
    ("behavioral", "alone", 5, "no rabbit friend", lambda r: r["alone"]),
    ("behavioral", "with_pig", 5, "shares with a guinea pig", lambda r: r["with_pig"]),
    ("behavioral", "wires", 4, "chews wires or furniture", lambda r: r["wires"]),
    ("behavioral", "no_hide", 4, "no hiding place", lambda r: r["no_hide"]),
    ("behavioral", "sprays", 3, "sprays or mounts", lambda r: r["sprays"]),
    ("behavioral", "outside_box", 2, "toilets outside the box", lambda r: r["outside_box"]),
    ("hygiene", "bottom", 6, "bottom and feet rarely checked", lambda r: r["bottom_never"]),
    ("hygiene", "wire", 6, "wire floor", lambda r: r["wire"]),
    ("hygiene", "heels", 4, "sore or bare heels", lambda r: r["heels"]),
    ("hygiene", "litter_dirty", 4, "litter not cleaned daily", lambda r: r["litter_dirty"]),
    ("hygiene", "litter_unsafe", 4, "unsafe litter", lambda r: r["litter_unsafe"]),
    ("hygiene", "nails", 4, "nails overdue", lambda r: r["nails_overdue"]),
    ("hygiene", "brushing", 3, "brushing below target", lambda r: r.get("brushing", 99) < r["brush_target"]),
]


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": "run_space" in r, "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def extra(area, r):
    return []


def targets(r):
    """Daily amounts for the report. No pellet limit for juniors, pregnant or nursing rabbits."""
    lb = r.get("feed_lb")
    if not lb:
        return {}
    out = {"feed_lb": lb, "greens_cups": max(0.5, round(lb / 2 * 2) / 2)}
    if r["age_months"] >= 12 and not r["expecting"] and (r["bcs"] or 5) > 3:
        out["pellet_tbsp"] = max(1, core.rnd(lb * 0.05 * 16))
    return out
