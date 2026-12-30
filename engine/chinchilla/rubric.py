"""Draft points for the chinchilla engine. ALL numbers are Spencera proposals pending vet review (Clinical Review Small Mammals 2 v1.0, section 5)."""
from ..shared import core, pocket
from .mapping import OUT_MINUTES

# (area, answer flag in mapping.rubric_answers, points lost, reason in the report). Body condition points are shared: see BCS_PEN in engine/shared/core.py
POINTS = [
    ("medical", "exam", 8, "check-up overdue"),
    ("medical", "weighing", 4, "rarely weighed"),
    ("medical", "ring_late", 3, "not checked for a hair ring in 3 months"),
    ("nutritional", "hay_none", 20, "little or no hay"),
    ("nutritional", "hay_short", 10, "hay runs out"),
    ("nutritional", "alfalfa", 5, "alfalfa hay for an adult"),
    ("nutritional", "pellets_many", 6, "too many pellets"),
    ("nutritional", "pellet_mix", 8, "pellet mix with seeds, nuts or dried fruit"),
    ("nutritional", "treats", 8, "sugary treats every day"),
    ("nutritional", "water", 8, "water runs out"),
    ("activity", "small_cage", 15, "small cage"),
    ("activity", "flat_cage", 5, "cage with only one level"),
    ("activity", "ball", 6, "uses an exercise ball"),
    ("activity", "bad_wheel", 6, "wire or small wheel"),
    ("behavioral", "fights", 14, "fights with another chinchilla"),
    ("behavioral", "mixed", 10, "shares with a rabbit or another animal"),
    ("behavioral", "no_hide", 8, "no hiding place"),
    ("behavioral", "chews_fur", 6, "chews fur"),
    ("behavioral", "alone", 4, "lives alone"),
    ("behavioral", "no_chews", 5, "nothing safe to chew"),
    ("hygiene", "hot", 10, "room often above 68°F"),
    ("hygiene", "no_dust", 8, "dust bath rarely or never"),
    ("hygiene", "dust_stays", 3, "dust left in the cage all the time"),
    ("hygiene", "wire", 8, "wire floor only"),
    ("hygiene", "bad_bedding", 6, "cedar, fresh pine or wood chips"),
    ("hygiene", "spot", 4, "wet bedding not removed daily"),
    ("hygiene", "clean_late", 4, "whole cage not cleaned weekly"),
]
PENALTIES = pocket.penalties(POINTS)
scored = pocket.scored


def extra(area, r):
    """Up to 10 points for too little time out of the cage: 30 minutes = 5, none = 10."""
    if area != "activity" or r.get("out_minutes") is None or r["out_minutes"] >= OUT_MINUTES:
        return []
    pts = core.rnd((OUT_MINUTES - r["out_minutes"]) / OUT_MINUTES * 10)
    return [(pts, f"{r['out_minutes']:g} minutes a day out of the cage, {OUT_MINUTES} needed")] if pts else []


def targets(r):
    """Amounts and sizes shown in the report. No pellet limit for kits, thin, pregnant or nursing chinchillas."""
    out = {"hay": "unlimited", "out_minutes": OUT_MINUTES}
    if not r["expecting"] and (r["bcs"] or 5) > 3 and r["age_months"] >= 8:
        out["pellets"] = "1 tablespoon" if (r["bcs"] or 5) >= 7 else "1-2 tablespoons"
    return out
