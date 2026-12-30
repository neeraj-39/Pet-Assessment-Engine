"""Points for birds. ALL numbers are Spencera proposals. Dr. Anil changed none of them in his review (30 December 2026); there is no sample scorecard to calibrate to."""
from ..exotic import core
from .mapping import OUT_TARGET

PENALTIES = [
    ("medical", "nonstick", 8, "nonstick fumes possible at home", lambda r: r["nonstick"]),
    ("medical", "exam", 8, "check-up overdue", lambda r: r["exam_months"] > 12),
    ("medical", "kitchen", 6, "cage near the kitchen", lambda r: r["kitchen"]),
    ("medical", "smoke", 5, "smoke, candles or sprays nearby", lambda r: r["smoke"]),
    ("medical", "new_bird", 5, "new bird not kept apart", lambda r: r["new_bird"]),
    ("medical", "not_weighed", 4, "rarely weighed", lambda r: r["not_weighed"]),
    ("nutritional", "seed_only", 20, "mostly seeds", lambda r: r["seed_only"]),
    ("nutritional", "wrong_lory", 20, "no nectar diet for a lory", lambda r: r["wrong_lory"]),
    ("nutritional", "half_seed", 8, "too few pellets", lambda r: r["half_seed"]),
    ("nutritional", "seed_small", 6, "seeds only", lambda r: r["seed_small"]),
    ("nutritional", "veg_rare", 8, "few or no vegetables", lambda r: r["veg"] == "Rarely or never"),
    ("nutritional", "veg_some", 3, "vegetables not daily", lambda r: r["veg"] == "A few times a week"),
    ("nutritional", "junk", 6, "salty, sugary or fatty food", lambda r: r["junk"]),
    ("nutritional", "water", 5, "water not changed daily", lambda r: r["water_old"]),
    ("nutritional", "calcium", 3, "no calcium source", lambda r: r["no_calcium"]),
    ("activity", "room_no", 15, "cage too small to flap", lambda r: r["room"] == "No"),
    ("activity", "room_tight", 7, "cage only just big enough", lambda r: r["room"] == "Only just"),
    ("behavioral", "plucks", 10, "plucks or chews feathers", lambda r: r["plucks"]),
    ("behavioral", "lonely", 8, "often home alone", lambda r: r["lonely"]),
    ("behavioral", "sleep", 6, "under 10 hours of sleep", lambda r: r["short_sleep"]),
    ("behavioral", "toys", 6, "no toys", lambda r: r["no_toys"]),
    ("behavioral", "pacing", 6, "repeats the same movement", lambda r: r["pacing"]),
    ("behavioral", "screams", 5, "screams for long periods", lambda r: r["screams"]),
    ("behavioral", "bites", 3, "bites", lambda r: r["bites"]),
    ("behavioral", "afraid", 3, "afraid of people or hands", lambda r: r["afraid"]),
    ("hygiene", "sandpaper", 6, "sandpaper perches", lambda r: r["bad_perch"]),
    ("hygiene", "same_perch", 4, "all perches the same", lambda r: r["same_perch"]),
    ("hygiene", "dishes", 5, "dishes not washed daily", lambda r: r["dishes_late"]),
    ("hygiene", "liner", 5, "liner not changed daily", lambda r: r["liner_late"]),
    ("hygiene", "liner_type", 4, "unsafe cage liner", lambda r: r["bad_liner"]),
    ("hygiene", "scrub", 4, "cage rarely scrubbed", lambda r: r["scrub_late"]),
    ("hygiene", "bath", 4, "rarely offered a bath", lambda r: r["bath_rare"]),
    ("hygiene", "nails", 4, "nails overgrown", lambda r: r["nails_long"]),
    ("hygiene", "home_trim", 3, "wings trimmed at home", lambda r: r["home_trim"]),
]


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": bool(r.get("room")) and not r.get("activity_unscored"), "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def extra(area, r):
    pts = core.shortfall(r["out_hours"], OUT_TARGET, 15) if area == "activity" and "out_hours" in r else 0
    return [(pts, f"{r['out_hours']:g} of {OUT_TARGET} target hours out of the cage")] if pts else []


SHARES = {     # group: (pellets, vegetables and fruit, seeds, note). BD10 medium and large parrots; BD24 cockatiels; BD27 pigeons and doves; BD17 lories
    "Small parrot": ("75-80%", "20-25% at most", "a very small part", ""), "Medium parrot": ("75-80%", "15-20%", "treats only", ""), "Large parrot": ("75-80%", "15-20%", "treats only", ""),
    "Nectar parrot": ("none, unless your vet says so", "fresh fruit every day", "none", "The main food is a special powdered or liquid diet made for lories"), "Finch or canary": ("at least 70%", "about 20%", "the rest, up to 1 level teaspoon a day", "Use small-size pellets"),
    "Dove or pigeon": ("about half", "a small amount every day", "a small part", "Use small-size pellets"), "Other": ("ask your vet", "some every day", "ask your vet", "Your vet can name the species and its diet")}


BY_KIND = {    # kinds with their own shares: BD32 budgies, BD33 lovebirds, BD18 parrotlets, BD25 canaries. Finches (BD26) use the group row above
    "Budgie (parakeet)": ("60-80%", "20-25% at most", "a very small part", ""), "Lovebird": ("75-80%", "20-25%", "a very small part", ""),
    "Parrotlet": ("75-80%", "20-25%", "a very small part", ""), "Canary": ("75-80%", "20-25%", "a small part", "Use small-size pellets")}


def targets(r):
    p, v, s, n = BY_KIND.get(r["kind"]) or SHARES[r["group"]]
    return {"pellets": p, "veg": v, "seeds": s, "diet_note": n, "out_hours": None if r["group"] == "Finch or canary" else OUT_TARGET}
