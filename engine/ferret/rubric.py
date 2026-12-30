"""Draft points for the ferret engine. ALL numbers are Spencera proposals pending vet review (Clinical Review Small Mammals 2 v1.0, section 5)."""
from ..exotic import core, pocket
from .mapping import OUT_HOURS

# (area, answer flag in mapping.rubric_answers, points lost, reason in the report). Body condition points are shared: see BCS_PEN in engine/exotic/core.py
POINTS = [
    ("medical", "vaccine", 10, "rabies or distemper vaccine overdue or never given"),
    ("medical", "exam", 8, "check-up overdue"),
    ("medical", "heartworm", 6, "no year-round heartworm prevention"),
    ("medical", "weighing", 3, "rarely weighed"),
    ("nutritional", "no_dry", 15, "no complete dry food"),
    ("nutritional", "sweets", 8, "fruit, sweets or dairy"),
    ("nutritional", "raw", 4, "raw meat or whole prey"),
    ("nutritional", "treats", 4, "treats every day"),
    ("nutritional", "set_meals", 6, "food not always available"),
    ("nutritional", "water", 8, "water runs out"),
    ("activity", "small_cage", 10, "cage smaller than 3 x 3 x 2 feet"),
    ("behavioral", "not_proofed", 10, "play area not ferret-proof"),
    ("behavioral", "fights", 10, "fights with another ferret"),
    ("behavioral", "chews_rubber", 8, "chews or swallows rubber, foam or fabric"),
    ("behavioral", "no_hide", 6, "no hammock or sleeping place"),
    ("behavioral", "bites", 4, "bites hard"),
    ("behavioral", "alone", 3, "lives alone"),
    ("hygiene", "wire", 8, "bare wire floor"),
    ("hygiene", "bad_litter", 6, "clumping litter or wood chips"),
    ("hygiene", "litter_late", 5, "litter box not cleaned daily"),
    ("hygiene", "wash_late", 4, "bedding not washed weekly"),
    ("hygiene", "ears", 4, "dark or smelly ears"),
    ("hygiene", "nails", 3, "nails overgrown"),
]
PENALTIES = pocket.penalties(POINTS)
scored = pocket.scored


def extra(area, r):
    """Up to 20 points for too little time out of the cage: 1 hour = 10, none = 20."""
    if area != "activity" or r.get("out_hours") is None or r["out_hours"] >= OUT_HOURS:
        return []
    return [(core.rnd((OUT_HOURS - r["out_hours"]) / OUT_HOURS * 20), f"{r['out_hours']:g} hours a day out of the cage, {OUT_HOURS} needed")]


def targets(r):
    """Amounts and sizes shown in the report. No food amount for kits, thin, pregnant or nursing ferrets."""
    out = {"out_hours": OUT_HOURS, "cage": "3 x 3 x 2 feet"}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 12:
        out["food"] = "about half a cup"
    return out
