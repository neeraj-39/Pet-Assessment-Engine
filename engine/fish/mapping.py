"""Fish: app answers -> profile -> rubric answers. Constants marked VALIDATE are DRAFT."""
import os
from ..shared import core

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
TEMP = {"Freshwater": (72, 82), "Saltwater": (74, 80)}                       # used when a kind has no range of its own (FS17, FS18, FS22, FS24)
PH = {"Freshwater": (6.5, 9.0), "Saltwater": (7.8, 8.3)}                     # FS04
GRAVITY = (1.020, 1.025)                                                    # FS18, FS24
NITRATE_LIMIT = {"Freshwater": "under 20", "Saltwater": "under 70"}          # FS04
GAL_PER_INCH = {"Freshwater": 1, "Saltwater": 5}                             # FS17 (tetras), FS02
OWN_GAL_PER_INCH = {"Goldfish": 5, "Koi": 10}                                # FS15, FS19
TEMP_FAR = 5                                                                # VALIDATE: degrees F outside the range that make it "see a vet today"
NITRATE = ["Under 20", "20 to 69", "70 or more", "Don't know"]
AMMONIA = ["0", "Above 0, under 2", "2 or more", "Don't know"]
NO_FILTER = "No filter"


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "fish-species.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def row(a):
    db = breeds()
    return db.get((a.get("breed") or "").strip().lower()) or db["other or mixed freshwater fish"]


def num(v):
    return None if v in (None, "") else float(v)


def temp_range(r):
    return (int(r["temp_low_f"]), int(r["temp_high_f"])) if r["temp_low_f"] else TEMP[r["water"]]


def profile(a):
    r = row(a)
    p = dict(r, joint_risk=False, expecting=None, temp=temp_range(r))
    if "age" in a:
        p["age_months"] = core.months(a)
    return p


def gallons_needed(a, p):
    """The larger of the smallest tank for this kind and the space all the fish need by length. None when neither is known."""
    per = OWN_GAL_PER_INCH.get(p["breed"], GAL_PER_INCH[p["water"]])
    out = [x for x in (num(p["min_tank_gal"]), (num(a.get("fish_inches")) or 0) * per) if x]
    return max(out) if out else None


def water_problems(a, p):
    """Which readings are outside the target. Unknown readings are never a problem."""
    lo, hi = p["temp"]
    t, ph, sg = num(a.get("temp_f")), num(a.get("ph")), num(a.get("gravity"))
    n, pond = a.get("nitrate"), a.get("housing") == "Outdoor pond"          # pond water follows the season, so cold is not a fault there
    return dict(ammonia=a.get("ammonia") in AMMONIA[1:3], ammonia_high=a.get("ammonia") == AMMONIA[2], nitrite=a.get("nitrite") == "Above 0",
                temp=0 if t is None else max(0 if pond else lo - t, t - hi, 0), cold=not pond and t is not None and t < lo, ph=ph is not None and not PH[p["water"]][0] <= ph <= PH[p["water"]][1], ph_crash=ph is not None and ph < 6,
                gravity=sg is not None and p["water"] == "Saltwater" and not GRAVITY[0] <= sg <= GRAVITY[1], nitrate=n == "70 or more" or (n == "20 to 69" and p["water"] == "Freshwater"))


def rubric_answers(a, p):
    g = a.get
    beh, w = g("behaviors") or [], water_problems(a, p)
    r = dict(age_months=p.get("age_months", 12), expecting=None, water=p["water"], bcs=core.BCS_FROM_CHOICE.get(g("body_condition")), w=w)
    r["medical_answered"] = any(g(k) for k in ("quarantine", "new_fish", "deaths", "conditions", "otc_antibiotics", "fish_vet"))
    r["no_quarantine"], r["short_quarantine"], r["new_mixed"] = g("quarantine") == "No", g("quarantine") == "Yes, but under 30 days", g("new_fish") == "Yes, straight into this tank"
    r["one_death"], r["deaths"], r["otc"], r["no_vet"] = g("deaths") == "One", g("deaths") == "Two or more", g("otc_antibiotics") == "Yes", g("fish_vet") == "No"
    r["leftovers"], r["often"], r["one_food"], r["old_food"] = g("leftovers") == "Often some left", g("feeds") == "4 or more times a day", g("variety") == "Always the same food", g("food_age") == "Over 2 months"
    r["gallons"], r["need"] = num(g("tank_gallons")), gallons_needed(a, p)
    r["activity_unscored"] = g("vet_rest") == "Yes" and "rest"
    r["behavior_answered"] = bool(g("company") or beh or g("hiding") or g("light"))
    r["small_school"] = p["school"] == "yes" and (num(g("same_kind")) or 5) < 5
    r["no_hiding"], r["light"], r["sun"] = g("hiding") == "No", g("light") == "Lights on all day and night", g("sun") == "Yes"
    r["bullied"], r["pacing"] = "Chased or nipped by other fish" in beh, "Swims up and down the glass for hours" in beh
    r["hygiene_answered"] = any(g(k) for k in ("change_every", "filter", "conditioner", "last_test"))
    r["nofilter"], r["filter_off"] = g("filter") == NO_FILTER, g("filter") == "Yes, but switched off at times"
    r["no_conditioner"], r["sometimes_conditioner"] = g("conditioner") == "No", g("conditioner") == "Sometimes"
    r["change_late"], r["change_never"] = g("change_every") == "Less often than monthly", g("change_every") == "Never, only topped up"
    r["change_all"] = g("change_share") == "All of it"
    r["test_late"], r["test_never"] = g("last_test") == "Over a month ago", g("last_test") == "Never"
    r["new_tank"] = g("tank_age") == "Under 6 weeks"
    return r
