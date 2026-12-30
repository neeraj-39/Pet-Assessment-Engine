"""Draft points for reptiles. ALL numbers are Spencera proposals pending vet review; there is no sample scorecard to calibrate to."""
from ..shared import core

PENALTIES = [
    ("medical", "exam", 8, "check-up overdue", lambda r: r["exam_months"] > 12),
    ("medical", "fecal_never", 5, "droppings never tested for parasites", lambda r: r["fecal_never"]),
    ("medical", "fecal_late", 3, "parasite test over a year ago", lambda r: r["fecal_late"]),
    ("medical", "wild", 6, "caught in the wild", lambda r: r["wild"]),
    ("medical", "new_mixed", 6, "new reptile not kept apart", lambda r: r["new_mixed"]),
    ("medical", "not_weighed", 3, "rarely weighed", lambda r: r["not_weighed"]),
    ("medical", "hands", 4, "hands not always washed", lambda r: r["hands"]),
    ("medical", "kitchen", 5, "cleaned in the kitchen sink", lambda r: r["kitchen"]),
    ("medical", "brumate", 5, "brumation without a vet check", lambda r: r["brumate_unchecked"]),
    ("nutritional", "greens_rare", 10, "few or no fresh greens", lambda r: r["greens"] == "Rarely or never"),
    ("nutritional", "greens_some", 4, "greens not daily", lambda r: r["greens"] == "A few times a week"),
    ("nutritional", "protein", 12, "animal protein for a plant eater", lambda r: r["protein_for_plant_eater"]),
    ("nutritional", "calcium", 10, "rarely any calcium powder", lambda r: r["no_calcium"]),
    ("nutritional", "vitamin", 4, "no multivitamin", lambda r: r["no_vitamin"]),
    ("nutritional", "gutload", 5, "insects not gut-loaded", lambda r: r["not_gutloaded"]),
    ("nutritional", "wild_bugs", 6, "wild-caught insects", lambda r: r["wild_bugs"]),
    ("nutritional", "feed_often", 5, "adult snake fed every few days", lambda r: r["feed_often"]),
    ("nutritional", "pyramid", 6, "pyramid-shaped shell growth", lambda r: r["pyramid"]),
    ("nutritional", "live_left", 10, "live prey left with the snake", lambda r: r["live_left"]),
    ("nutritional", "live_fed", 4, "live prey", lambda r: r["live_fed"] and not r["live_left"]),
    ("nutritional", "prey_big", 8, "prey too big", lambda r: r["prey_big"]),
    ("nutritional", "no_water", 10, "no water it can drink", lambda r: r["no_water"]),
    ("nutritional", "water_late", 5, "water not fresh daily", lambda r: r["water_late"]),
    ("nutritional", "water_small", 3, "water bowl too small to soak in", lambda r: r["water_small"]),
    ("activity", "no_dock", 15, "no dry basking spot", lambda r: r["no_dock"]),
    ("behavioral", "mixed", 12, "lives with another kind of reptile", lambda r: r["mixed_kinds"]),
    ("behavioral", "not_alone", 12, "a kind that should live alone shares", lambda r: r["not_alone"]),
    ("behavioral", "males", 10, "two males together", lambda r: r["males"]),
    ("behavioral", "no_hides", 10, "nowhere to hide", lambda r: r["no_hides"]),
    ("behavioral", "one_hide", 4, "only one hiding place", lambda r: r["one_hide"]),
    ("behavioral", "light", 8, "lights on day and night", lambda r: r["light"]),
    ("behavioral", "no_climb", 5, "nothing to climb or dig in", lambda r: r["no_climb"]),
    ("behavioral", "glass", 5, "rubs or pushes on the glass", lambda r: r["glass"]),
    ("behavioral", "hiding", 4, "hides all the time", lambda r: r["hiding"]),
    ("behavioral", "bites", 3, "bites, strikes or hisses", lambda r: r["bites"]),
    ("behavioral", "eats_bedding", 6, "eats its bedding", lambda r: r["eats_bedding"]),
    ("hygiene", "no_measure", 8, "temperature not measured", lambda r: r["no_measure"]),
    ("hygiene", "strip", 3, "stick-on thermometer only", lambda r: r["strip"]),
    ("hygiene", "too_hot", 14, "dangerously hot", lambda r: r["h"]["too_hot"]),
    ("hygiene", "warm_off", 8, "warm spot outside the target", lambda r: (r["h"]["warm_cold"] or r["h"]["warm_hot"]) and not r["h"]["too_hot"]),
    ("hygiene", "cool_cold", 4, "cool end too cold", lambda r: r["h"]["cool_cold"]),
    ("hygiene", "flat", 5, "no cooler end", lambda r: r["h"]["flat"] and not r["h"]["too_hot"]),
    ("hygiene", "water_temp", 8, "water temperature outside the target", lambda r: r["h"]["water_cold"] or r["h"]["water_hot"]),
    ("hygiene", "humidity", 5, "humidity outside the target", lambda r: r["h"]["hum_low"] or r["h"]["hum_high"]),
    ("hygiene", "no_heat", 12, "no heat source", lambda r: r["no_heat"]),
    ("hygiene", "no_water_heater", 6, "no water heater", lambda r: r["no_water_heater"]),
    ("hygiene", "loose_feed", 4, "fed on loose bedding", lambda r: r["loose_feed"]),
    ("hygiene", "no_humid_hide", 3, "no humid hide for shedding", lambda r: r["no_humid_hide"]),
    ("hygiene", "heat_rock", 10, "heat rock", lambda r: r["heat_rock"]),
    ("hygiene", "mat_raw", 8, "heat mat with no thermostat", lambda r: r["mat_raw"]),
    ("hygiene", "touch", 6, "can touch the heater", lambda r: r["touch"]),
    ("hygiene", "no_uvb", 15, "no UVB light", lambda r: r["no_uvb"]),
    ("hygiene", "uvb_glass", 10, "UVB blocked by glass or plastic", lambda r: r["uvb_glass"]),
    ("hygiene", "uvb_old", 8, "UVB bulb over a year old", lambda r: r["uvb_old"]),
    ("hygiene", "uvb_unsure", 3, "UVB bulb age not known", lambda r: r["uvb_unsure"]),
    ("hygiene", "uvb_unknown", 5, "not sure if it has UVB", lambda r: r["uvb_unknown"]),
    ("hygiene", "heater_raw", 4, "water heater with no thermostat", lambda r: r["heater_raw"]),
    ("hygiene", "toxic_bedding", 10, "pine or cedar bedding", lambda r: r["toxic_bedding"]),
    ("hygiene", "swallow_bedding", 8, "bedding it can swallow", lambda r: r["swallow_bedding"]),
    ("hygiene", "sand", 6, "sand bedding", lambda r: r["sand"]),
    ("hygiene", "spot_late", 8, "droppings removed weekly or less", lambda r: r["spot_late"]),
    ("hygiene", "spot_some", 3, "droppings not removed daily", lambda r: r["spot_some"]),
    ("hygiene", "bedding_late", 4, "bedding replaced less than monthly", lambda r: r["bedding_late"]),
    ("hygiene", "no_filter", 12, "no water filter", lambda r: r["no_filter"]),
    ("hygiene", "water_change", 8, "water changed less than every 2 weeks", lambda r: r["water_change_late"]),
    ("hygiene", "stuck_shed", 5, "stuck shed", lambda r: r["stuck_shed"]),
    ("hygiene", "beak", 5, "overgrown beak or nails", lambda r: r["beak"]),
]
SPACE_MOST = 30        # most points lost for a small enclosure. VALIDATE


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": bool(r["space"]) and not r["rest"], "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def worst_space(r):
    """The size rule that falls furthest short: (what, have, need, unit, points), or None."""
    out = [(w, have, need, unit, core.shortfall(have, need, SPACE_MOST)) for w, have, need, unit in r["space"] if need]
    out = [x for x in out if x[4]]
    return max(out, key=lambda x: x[4]) if out else None


WHAT = {"water": "gallons of water", "enclosure": "gallons of space", "length": "inches of length to stretch out", "height": "inches of height to climb", "floor": "square inches of floor"}


def extra(area, r):
    if area != "activity":
        return []
    w = worst_space(r)
    return [(w[4], f"{w[1]:g} of the {w[2]:g} {WHAT[w[0]]} it needs")] if w else []


def targets(r):
    need = {w: need for w, _, need, _ in r["space"]}
    return {"space": need, "light_hours": "10-14 hours"}
