"""Horse: app answers -> breed profile -> rubric answers.

The horse counterpart of engine/dog/mapping.py. Every constant marked VALIDATE is DRAFT until an equine veterinarian signs it off.
"""
import csv, os
from ..dog import mapping as dog
from . import food_lookup, inputs

DATA = food_lookup.DATA
KG_TO_LB = dog.KG_TO_LB
age_months, weight_lb, MONTHS_FROM_VISIT = dog.age_months, dog.weight_lb, dog.MONTHS_FROM_VISIT

# VALIDATE: months at which each life stage BEGINS. Senior at 15: agreed by Dr. Anil (E40); PPID becomes common then (E10).
STAGES = [("Foal", 0), ("Weanling", 6), ("Yearling", 12), ("Young horse", 24), ("Adult", 60), ("Senior", 180)]
SENIOR_MONTHS = 180
GIRTH_DIVISOR = 330                      # E05, adult light horses
# VALIDATE: picture choice -> Henneke score
BCS_FROM_CHOICE = {"Extremely thin": 1, "Very thin": 2, "Thin": 3, "Ideal": 5, "Overweight": 7, "Obese": 8}
WORK_FACTOR = {"Rest or retired": 1.0, "Breeding only": 1.0, "Light work": 1.2, "Moderate work": 1.4, "Heavy work": 1.6}   # E03
EXERCISE_HOLD = ("Neurological disease", "Tying up", "Chronic foot problems", "Heart murmur")      # no general exercise advice: the vet sets the plan (Dr. Anil, E42)
RIDDEN = ("Light work", "Moderate work", "Heavy work", "Very heavy work")
VICES = ("Cribbing or wind-sucking", "Weaving", "Stall walking", "Wood chewing")
DANGEROUS = ("Biting", "Kicking", "Bucking", "Rearing")
CORE = (("vac_tetanus", "tetanus"), ("vac_eeewee", "EEE/WEE"), ("vac_wnv", "West Nile"), ("vac_rabies", "rabies"))
LIMITED_GRAZING_HOURS = 3                # VALIDATE: hours of grass a day that count as "limited" for a horse at laminitis risk
UNKNOWN_BREED = "mixed or unknown"


def breeds():
    with open(os.path.join(DATA, "horse-breeds.csv"), newline="", encoding="utf-8") as f:
        return {r["breed"].lower(): r for r in csv.DictReader(f)}


def search_breeds(text):
    t = text.strip().lower()
    names = [r["breed"] for r in breeds().values()]
    exact = [n for n in names if n.lower() == t]
    return exact or [n for n in names if t in n.lower()]


def life_stage(months):
    return [name for name, start in STAGES if months >= start][-1]


def repro(a):
    if a.get("sex") != "Mare":
        return None
    return {"In foal or might be": "pregnant", "Nursing a foal": "nursing", "In foal and nursing a foal": "both", "In season": "season"}.get(a.get("mare_status"))


def girth_weight(girth, length):
    return round(float(girth) ** 2 * float(length) / GIRTH_DIVISOR)


def profile(a):
    db = breeds()
    row = db.get((a.get("breed") or "").strip().lower()) or db[UNKNOWN_BREED]
    p = dict(row)
    p["display_breed"] = "Mixed breed" if row["breed"].lower() == UNKNOWN_BREED else row["breed"]
    p["horse_type"] = a.get("horse_type") or row["horse_type"]
    p["joint_risk"] = False               # used by the shared intake; horses have no breed joint list
    if "age" in a:
        p["age_months"] = age_months(a["age"])
        p["life_stage"] = life_stage(p["age_months"])
    if a.get("weight"):
        p["weight_lb"], p["weight_estimated"] = weight_lb(a["weight"]), a.get("weight_method") != "Scale"
    elif a.get("girth_in") and a.get("length_in"):
        p["weight_lb"], p["weight_estimated"] = girth_weight(a["girth_in"], a["length_in"]), True
    return p


def conditions(a):
    return [x for x in (a.get("conditions") or []) if x not in ("None", "Not sure")]


def listed(a, field):
    """The picks of a multi-choice question, without the "none" answers."""
    return [x for x in (a.get(field) or []) if x not in ("None", "Not sure", "None of these", "No other animals")]


def insulin_risk(a):
    """At raised risk of laminitis: a history, a hormone problem or a thick crest."""
    return any(x in conditions(a) for x in ("Laminitis (ever)", "EMS or insulin problems", "PPID (Cushing's)")) or a.get("neck_crest") in ("Thick and firm", "Large or drooping")


def ppid_signs(a):
    return a.get("slow_shedding") == "Yes"


def grazes(a):
    return "Pasture" in (a.get("forage_types") or []) and a.get("pasture_hours") not in (0, 0.0)


def risky_grazing(a):
    """E40: a horse at laminitis risk stays off grass until insulin is tested. Once tested, more than 3 hours without a muzzle still counts as open grazing."""
    return insulin_risk(a) and grazes(a) and (a.get("insulin_test") != "Within 12 months" or grazes_freely(a))


def grazes_freely(a):
    return "Pasture" in (a.get("forage_types") or []) and a.get("muzzle") != "Yes" and float(a.get("pasture_hours") if a.get("pasture_hours") not in (None, "") else 24) > LIMITED_GRAZING_HOURS


def forage(a, p):
    """Hay fed as a share of body weight, on a dry-matter basis. status: ok / unknown (with the reason) / free."""
    types = a.get("forage_types") or []
    if (a.get("hay_units") or "").startswith("Free choice"):
        return {"status": "free"}
    q, w = a.get("hay_quantity"), p.get("weight_lb")
    lb = None
    if a.get("hay_units") == "No hay":
        lb = 0.0 if "Pasture" not in types else None
        if lb is None:
            return {"status": "unknown", "why": "pasture can't be weighed"}
    elif q in (None, ""):
        return {"status": "unknown", "why": "no hay amount was given"}
    elif a.get("hay_units") == "flakes a day":
        if not a.get("flake_weight_lb"):
            return {"status": "unknown", "why": "the weight of one flake wasn't given"}
        lb = float(q) * float(a["flake_weight_lb"])
    else:
        lb = float(q)
    dm = food_lookup.dry_matter(types) if lb else 0.88
    if dm is None:
        return {"status": "unknown", "why": "the moisture in this forage varies" if "Haylage" in types else "the type of forage wasn't clear"}
    pct = lb * dm / w * 100 if w else None
    if pct is not None and "Pasture" in types and pct < 1.5:
        return {"status": "unknown", "why": "pasture adds an amount that can't be weighed", "hay_lb": lb}
    return {"status": "ok" if pct is not None else "unknown", "pct_dm": pct, "hay_lb": lb}


def grain_meal_pct(a, p):
    if a.get("grain_units") != "lb a day" or not a.get("grain_quantity") or not p.get("weight_lb"):
        return None
    return float(a["grain_quantity"]) / float(a.get("grain_meals") or 1) / p["weight_lb"] * 100


def _overdue(v):
    return v in ("Over 12 months ago", "Never / not sure")


def rubric_answers(a, p):
    m = p.get("age_months", 96)
    r = {"pet_name": a.get("pet_name"), "life_stage": p.get("life_stage"), "age_months": m, "repro": repro(a)}
    preg = r["repro"] in ("pregnant", "nursing", "both")
    beh = a.get("behaviors") or []
    if "weight_lb" in p:
        r["weight_lb"] = p["weight_lb"]
    # ---- Medical ----
    core = [a.get(k) for k, _ in CORE]
    r["medical_answered"] = any(core) or any(a.get(k) for k in ("vaccine_records", "coggins", "fec", "deworming", "last_vet_visit", "conditions"))
    if any(core):
        r["core_vaccines_current"] = all(c == "Up to date" for c in core)   # a core vaccine left blank counts as not confirmed
    if a.get("last_vet_visit"):
        r["months_since_wellness_exam"] = MONTHS_FROM_VISIT[a["last_vet_visit"]]
    r["exam_every"] = 6 if m >= SENIOR_MONTHS else 12                       # E40: seniors every 6 months
    r["laminitis_no_plan"] = "Laminitis (ever)" in conditions(a) and a.get("laminitis_plan") != "Yes"
    r["no_deworming"] = a.get("deworming") == "Not in the last year"
    r["fixed_deworming"] = a.get("deworming") in ("Every 2 months", "Rotating products") and m >= 12
    r["no_fec"] = _overdue(a.get("fec")) and m >= 12
    r["ppid_untested"] = m >= SENIOR_MONTHS and ppid_signs(a) and _overdue(a.get("acth_test")) and "PPID (Cushing's)" not in conditions(a)
    r["coggins_due"] = _overdue(a.get("coggins")) and any(x in (a.get("lifestyle") or []) for x in ("Shows or travels", "Boarded with other horses"))
    # ---- Nutrition: scored once body condition is known; no calorie match (pasture can't be weighed) ----
    bcs = BCS_FROM_CHOICE.get(a.get("body_condition"))
    if bcs:
        r["bcs"] = bcs
    fo = forage(a, p)
    r["forage"] = fo
    r["forage_target_pct"] = 1.25 if (bcs or 0) >= 7 and not preg else 1.5   # E17 allows 1.25% for weight loss; E03 1.5% for everyone else
    if fo.get("pct_dm") is not None and fo["status"] == "ok" and m >= 6:
        r["forage_pct_dm"] = round(fo["pct_dm"], 2)
    g = grain_meal_pct(a, p)
    if g is not None:
        r["grain_meal_pct"] = round(g, 2)
    r["thick_crest"] = a.get("neck_crest") in ("Thick and firm", "Large or drooping")
    r["risk_grazing"] = risky_grazing(a)
    r["water_gaps"] = a.get("water") not in (None, "Always available")
    r["no_salt"] = a.get("salt") == "No" and m >= 6
    if a.get("work_level"):
        r["work_level"], r["work_factor"] = a["work_level"], WORK_FACTOR.get(a["work_level"], 1.0)
    # ---- Activity: turnout, not riding ----
    if preg:
        r["activity_unscored"] = r["repro"]
    elif a.get("vet_rest") == "Yes":
        r["activity_unscored"] = "rest"
    elif a.get("turnout_hours") not in (None, ""):
        r["turnout_hours"] = float(a["turnout_hours"])
        sound = not any(x in conditions(a) for x in ("Laminitis (ever)", "Arthritis or lameness") + EXERCISE_HOLD) and "Lame at the walk" not in (a.get("concerns") or [])
        r["needs_exercise"] = (bcs or 0) >= 7 and sound and m >= 24 and a.get("work_days") not in (None, "") and float(a["work_days"]) == 0
    # ---- Behavior ----
    if a.get("company") or beh:
        r["behavior_answered"] = True
        r["no_company"] = a.get("company") in ("No contact", "Can only see other horses")
        r["dangerous"] = [x for x in beh if x in DANGEROUS]
        r["vices"] = [x for x in beh if x in VICES]
        r["hard_to_handle"] = "Hard to catch, load or shoe" in beh
        r["upset_alone"] = "Upset when alone" in beh
    # ---- Hygiene ----
    if any(a.get(k) not in (None, "") for k in ("farrier_weeks", "hoof_picking", "dental_exam", "grooming", "shelter")):
        r["hygiene_answered"] = True
        if a.get("farrier_weeks") not in (None, ""):
            r["farrier_weeks"] = float(a["farrier_weeks"])
        if a.get("dental_exam") and m >= 12:
            r["dental_months"] = MONTHS_FROM_VISIT[a["dental_exam"]]
        r["no_shelter"] = a.get("shelter") == "No"
        r["tack_never"] = a.get("tack_fit") == "Never / not sure" and a.get("work_level") in RIDDEN
        if a.get("hoof_picking") not in (None, ""):
            r["hoof_picking"] = float(a["hoof_picking"])
        if a.get("grooming") not in (None, ""):
            r["grooming"] = float(a["grooming"])
        r["no_fly_control"] = a.get("fly_control") == "No"
    return r
