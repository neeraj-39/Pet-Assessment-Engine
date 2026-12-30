"""Reptile: app answers -> profile -> rubric answers. Constants marked VALIDATE are DRAFT.

One engine for turtles and tortoises, snakes and lizards. Each kind's numbers (temperatures, humidity, space, lifespan) come from
data/reptile-species.csv, and each number names its source there. "Other ..." kinds have no numbers, so their habitat is not judged.
"""
import os
from ..exotic import core

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
FAMILY = {"Aquatic turtle": "turtle", "Box turtle": "turtle", "Tortoise": "turtle", "Snake": "snake", "Lizard": "lizard"}
GAL_PER_SHELL_INCH = 10                     # RP16: 10 gallons of water per inch of shell
TEMP_SLACK = 2                              # VALIDATE: degrees F outside the range before we flag it
TEMP_FAR = 10                               # RP01: 10°F above the safe limit can kill; also used for "far too cold". VALIDATE for cold
HUM_SLACK = 5                               # VALIDATE: humidity points outside the range before we flag it
ENCLOSURE = {                               # snakes and lizards. answer: (gallons, inside length in inches). Typical tank sizes. VALIDATE the conversions
    "Under 2 feet long": (10, 20),
    "About 2.5 feet long (often sold as 20 gallons)": (20, 30),
    "About 3 feet long (often sold as 40 gallons)": (40, 36),
    "About 4 feet long and 1.5 feet deep (often sold as 75 gallons)": (75, 48),
    "About 4 feet long and 2 feet deep (4 x 2 x 2 feet, often sold as 120 gallons)": (120, 48),
    "5 to 6 feet long": (300, 72),
    "Bigger than 6 feet, or a whole room": (800, 96),
}
LAND = {                                    # tortoises and box turtles. answer: floor area in square inches
    "Smaller than 2.5 x 1 feet": 250,
    "About 2.5 x 1 feet (a 20-gallon long tank)": 360,
    "About 3 x 1.5 feet (a 40-gallon tank)": 648,
    "About 3 x 2 feet": 864,
    "About 4 x 2 feet": 1152,
    "About 4 x 4 feet, indoors or outdoors": 2304,
    "6 x 3 feet or bigger, indoors or outdoors": 2592,
}
NOT_SURE = "Not sure"
GROUPS = {"Snake": "Other snake", "Lizard": "Other lizard", "Turtle or tortoise": "Other tortoise or land turtle"}
GROUP_OF = {"snake": "Snake", "lizard": "Lizard", "turtle": "Turtle or tortoise"}
DEFAULT = "other lizard"


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "reptile-species.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def kinds(group_answer):
    """The pick-list for one group, in the table's order (most popular first, "Other" last)."""
    fam = {v: k for k, v in GROUP_OF.items()}.get(group_answer)
    return [r["breed"] for r in breeds().values() if fam is None or FAMILY[r["group"]] == fam]


def row(a):
    db = breeds()
    hit = db.get((a.get("breed") or "").strip().lower())
    if hit and (not a.get("reptile_group") or GROUP_OF[FAMILY[hit["group"]]] == a["reptile_group"]):
        return hit
    return db[GROUPS.get(a.get("reptile_group"), "Other lizard").lower()]


def group(a):
    return row(a)["group"]


def family(a):
    return FAMILY[group(a)]


def num(v):
    return None if v in (None, "") else float(v)


def length_in(a):
    """Snakes are measured in feet, the others in inches."""
    if a.get("length_ft") not in (None, ""):
        return float(a["length_ft"]) * 12
    return num(a.get("length_in"))


def expecting(a):
    return "gravid" if a.get("sex") != "Male" and a.get("eggs") == "Carrying eggs, or digging to lay" else None


def adult(a, r):
    """Turtles and tortoises go by shell length when the table gives an adult size; the others by age."""
    shell, cut = length_in(a), num(r["adult_shell_in"])
    if FAMILY[r["group"]] == "turtle" and cut:
        return shell is None or shell >= cut
    m, cut = core.months(a), num(r["adult_months"])
    return m is None or cut is None or m >= cut


def profile(a):
    r = row(a)
    p = dict(r, joint_risk=False, expecting=expecting(a), family=FAMILY[r["group"]], known=r["review_status"] == "source_checked")
    if "age" in a:
        p["age_months"] = core.months(a)
    p["adult"] = adult(a, r)
    p["max"] = num(r["max_f"]) or ((num(r["warm_high_f"]) or 0) + TEMP_FAR if r["warm_high_f"] else None)
    return p


def space(a, p):
    """[(what, have, need, unit)] for every size rule that applies and can be checked. Empty when nothing is known."""
    out, adult_ = [], p["adult"]
    if p["group"] == "Aquatic turtle":
        need = num(p["min_gal_adult"])
        shell = length_in(a)
        need = max(need or 0, GAL_PER_SHELL_INCH * shell) if shell else need
        have = num(a.get("water_gal"))
        if need and have is not None:
            out.append(("water", have, need, "gallons"))
        return out
    if p["group"] in ("Tortoise", "Box turtle"):
        need = num(p["min_floor_adult_sqin"] if adult_ or not p["min_floor_young_sqin"] else p["min_floor_young_sqin"])
        have = LAND.get(a.get("land_enclosure"))
        if need is not None and have is not None:
            out.append(("floor", have, need, "square inches"))
        return out
    have_gal, have_len = ENCLOSURE.get(a.get("enclosure"), (None, None))
    need = num(p["min_gal_adult"] if adult_ or not p["min_gal_young"] else p["min_gal_young"])
    if need is not None and have_gal is not None:
        out.append(("enclosure", have_gal, need, "gallons"))
    if p["family"] == "snake" and have_len is not None and length_in(a):
        out.append(("length", have_len, length_in(a), "inches"))                # RP12, RP13: room to stretch out fully
    h = num(p["min_height_adult_in"] if adult_ or not p["min_height_young_in"] else p["min_height_young_in"])
    if h is not None and num(a.get("height_in")) is not None:
        out.append(("height", num(a["height_in"]), h, "inches"))
    return out


def habitat(a, p):
    """How far each reading is outside the kind's range, in degrees or points. 0 = fine or unknown."""
    lo, hi, cool, mx = (num(p[k]) for k in ("warm_low_f", "warm_high_f", "cool_low_f", "max_f")) if p["known"] else (None,) * 4
    mx = p["max"] if p["known"] else None
    w, c, wt, h = (num(a.get(k)) for k in ("warm_f", "cool_f", "water_f", "humidity"))
    wlo, whi, hlo, hhi = (num(p[k]) for k in ("water_low_f", "water_high_f", "humidity_low", "humidity_high"))
    d = dict(warm_cold=0, warm_hot=0, too_hot=False, cool_cold=0, flat=False, water_cold=0, water_hot=0, hum_low=0, hum_high=0)
    if w is not None and lo is not None:
        d["warm_cold"] = max(0, lo - TEMP_SLACK - w)
        d["warm_hot"] = max(0, w - hi - TEMP_SLACK)
        d["too_hot"] = mx is not None and w >= mx
    if c is not None and cool is not None:
        d["cool_cold"] = max(0, cool - TEMP_SLACK - c)
    if w is not None and c is not None and lo is not None:
        d["flat"] = c >= lo                                                     # no cooler place to go
    if c is not None and mx is not None and c >= mx:
        d["too_hot"] = True
    if wt is not None and wlo is not None:
        d["water_cold"], d["water_hot"] = max(0, wlo - TEMP_SLACK - wt), max(0, wt - whi - TEMP_SLACK)
    if h is not None and p["known"]:
        d["hum_low"] = max(0, hlo - HUM_SLACK - h) if hlo is not None else 0
        d["hum_high"] = max(0, h - hhi - HUM_SLACK) if hhi is not None else 0
    return d


def adult_or_none(a, p):
    return p["adult"]


def rubric_answers(a, p):
    g, fam, foods, beh = p["group"], p["family"], a.get("foods") or [], a.get("behaviors") or []
    r = dict(age_months=p.get("age_months", 24), expecting=p["expecting"], group=g, family=fam, diet=p["diet"], bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")), h=habitat(a, p))
    r["medical_answered"] = any(a.get(k) for k in ("last_vet_visit", "fecal", "origin", "new_reptile", "weighing", "handwash"))
    r["exam_months"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0)
    r["fecal_never"], r["fecal_late"] = a.get("fecal") == "Never or not sure", a.get("fecal") == "Over a year ago"
    r["wild"], r["new_mixed"], r["not_weighed"] = a.get("origin") == "Caught in the wild", a.get("new_reptile") == "Yes, in the same room or enclosure", a.get("weighing") == "Rarely or never"
    r["hands"], r["kitchen"] = a.get("handwash") in ("Sometimes", "Rarely"), a.get("cleaned_where") == "Kitchen sink"
    r["brumate_unchecked"] = a.get("brumation") == "Yes, without a vet check"
    plants = p["diet"] in ("Omnivore", "Herbivore")
    r["greens"] = a.get("greens") if plants else None
    r["protein_for_plant_eater"] = p["diet"] == "Herbivore" and any(x in foods for x in ("Live insects", "Insects or worms", "Feeder fish", "Frozen-thawed mice"))
    r["no_calcium"] = fam != "snake" and a.get("calcium") in ("Rarely or never", "Neither")
    r["no_vitamin"] = fam != "snake" and a.get("multivitamin") == "Rarely or never"
    r["not_gutloaded"] = "Live insects" in foods and a.get("gutload") in ("No", "Not sure what this means")
    r["wild_bugs"] = "Wild-caught bugs" in (a.get("insects") or [])
    r["feed_often"] = fam == "snake" and adult_or_none(a, p) and a.get("feed_every") == "Every few days" and p["breed"] != "Garter snake"
    r["loose_feed"] = a.get("feed_where") == "In its enclosure, on loose bedding"
    r["live_left"] = "Live mice or rats" in foods and a.get("live_prey") == "Left in the enclosure"
    r["live_fed"] = "Live mice or rats" in foods
    r["prey_big"] = a.get("prey_size") == "Clearly bigger"
    wat = a.get("water")
    r["water_late"] = wat in ("Less than daily", "Changed less than daily", "Misted once a day or less", "Regular soaks, no dish")
    r["no_water"] = wat in ("No water bowl", "No water dish", "Water bowl only")
    r["water_small"] = wat in ("Clean bowl daily, too small to soak in", "Dish too small to soak in")
    r["space"], r["rest"] = space(a, p), a.get("vet_rest") == "Yes"
    r["no_dock"] = g == "Aquatic turtle" and a.get("basking_dock") == "No"
    r["behavior_answered"] = bool(a.get("housing_with") or a.get("hides") or a.get("light") or beh)
    kept = a.get("housing_with")
    r["mixed_kinds"] = kept == "With another kind of reptile"
    r["not_alone"] = kept == "With others of its kind" and p["solitary"] == "yes"
    r["males"] = kept == "With others of its kind" and p["solitary"] != "yes" and a.get("males_together") == "Yes"
    r["no_hides"], r["one_hide"] = a.get("hides") == "None", a.get("hides") == "Only one"
    r["light"] = a.get("light") == "No, they stay on day and night"
    r["no_climb"] = a.get("climb") == "None"
    r["no_humid_hide"] = a.get("humid_hide") == "No"
    r["glass"] = any(x in beh for x in ("Rubs its nose or runs at the glass", "Pushes on the lid or glass", "Scratches or paces at the glass"))
    r["hiding"] = "Hides all the time" in beh
    r["bites"] = any(x in beh for x in ("Strikes or bites", "Hisses or balls up when handled", "Bites or whips its tail", "Bites"))
    r["eats_bedding"] = any(x in beh for x in ("Eats its bedding", "Eats bedding or gravel"))
    r["hygiene_answered"] = any(a.get(k) for k in ("thermometer", "heat", "uvb", "substrate", "spot_clean"))
    r["no_measure"], r["strip"] = a.get("thermometer") == "I don't measure", a.get("thermometer") == "Stick-on strip or dial"
    heat = a.get("heat")
    r["heat_rock"], r["mat_raw"], r["touch"] = heat == "Heat rock", heat == "Heat mat with no thermostat", a.get("heat_guard") == "Yes"
    r["no_heat"] = heat in ("No heat source", "No basking lamp")
    r["no_water_heater"] = g == "Aquatic turtle" and a.get("water_heater") == "No"
    r["heater_raw"] = g == "Aquatic turtle" and a.get("water_heater") == "Yes, but no thermostat"
    bulb, need_uvb = a.get("uvb") == "UVB tube or bulb", p["uvb"] == "required"
    r["no_uvb"] = need_uvb and a.get("uvb") == "No UVB light"
    r["uvb_unknown"] = need_uvb and a.get("uvb") == "Not sure"
    r["uvb_old"], r["uvb_unsure"] = bulb and a.get("uvb_age") == "Over a year", bulb and a.get("uvb_age") == "Not sure"
    r["uvb_glass"] = bulb and need_uvb and a.get("uvb_glass") == "Yes"
    sub = a.get("substrate")
    r["toxic_bedding"] = sub == "Pine or cedar shavings"
    r["swallow_bedding"] = sub in ("Calcium sand, walnut shell or corncob", "Walnut shell or corncob", "Small gravel")
    r["sand"] = sub == "Sand"
    r["spot_late"], r["spot_some"] = a.get("spot_clean") == "Weekly or less", a.get("spot_clean") == "Every few days"
    r["bedding_late"] = a.get("deep_clean") == "Less often than monthly"
    r["no_filter"], r["water_change_late"] = g == "Aquatic turtle" and a.get("filter") == "No", g == "Aquatic turtle" and a.get("water_change") == "Less often"
    r["stuck_shed"], r["beak"] = "stuck" in (a.get("shed") or "").lower(), a.get("beak") == "Overgrown"
    r["pyramid"] = a.get("shell") == "Bumpy, pyramid-shaped plates"
    return r
