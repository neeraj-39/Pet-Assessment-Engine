"""Cat: app answers -> breed profile -> rubric answers.

The cat counterpart of engine/dog/mapping.py. Generic helpers (age, weight, units, diets) are reused from the dog module.
Every constant marked VALIDATE is DRAFT until the clinical team signs it off (Cat Clinical Review v1.2).
"""
import csv, os, re
from ..dog import mapping as dog

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KG_TO_LB, GRAMS_PER_OZ = dog.KG_TO_LB, dog.GRAMS_PER_OZ
age_months, weight_lb, diets, meds_text = dog.age_months, dog.weight_lb, dog.diets, dog.meds_text
BLOOD_THINNERS = dog.BLOOD_THINNERS
TREATS_HIGH = dog.TREATS_HIGH
MONTHS_FROM_VISIT = dog.MONTHS_FROM_VISIT

# VALIDATE: body-condition chip -> BCS, for older answers files only: the app now asks the three checks below
BCS_FROM_CHIP = dog.BCS_FROM_CHIP

# Body condition score, 1-9. The method, formula and rules are Dr. Anil's ("overweight calculation and BCS guide", 22 Dec 2026), carried over to
# cats at his request. AAHA 2021 covers dogs and cats. The findings are from the cat charts (WSAVA / Laflamme 1997, AAHA), because cats are judged on
# the belly fat pad as well as the tuck. VALIDATE: which scores each answer points to is an app decision.
BCS_LABELS = {**dog.BCS_LABELS, 4: "lean"}   # Dr. Anil's cat guide (24 Dec 2026): a stable 4 is lean and healthy
BCS_RIBS = {"Ribs, spine and hip bones stand out from a distance": (1, 1), "Ribs easy to see or feel, no fat felt": (2, 2),
            "Ribs easily felt with very little fat, spine easy to see": (3, 3),
            "Ribs easily felt under a thin layer": (4, 5), "Ribs felt with slight extra fat over them": (6, 6), "Ribs hard to feel": (7, 7),
            "Ribs can't be felt under the fat": (8, 9)}
BCS_WAIST = {"Very sharp, bony waist": (1, 2), "Very clear waist behind the ribs": (3, 4), "Waist easy to see, in proportion": (5, 5),
             "Waist visible but not obvious": (6, 6), "Waist hard to see": (7, 7), "No waist, broad back": (8, 9)}
BCS_TUCK = {"Belly tucks up sharply, no fat pad": (1, 2), "Slight belly tuck, little or no fat pad": (3, 4), "Small fat pad, belly in proportion": (5, 5),
            "No belly tuck, some fat pad": (6, 6), "Rounded belly with a clear fat pad": (7, 7), "Round belly with a large fat pad": (8, 8),
            "Belly bulges, with fat on the back, face or legs": (9, 9)}
BCS_QUESTIONS = (("bcs_ribs", BCS_RIBS), ("bcs_waist", BCS_WAIST), ("bcs_tuck", BCS_TUCK))


def bcs(a):
    """(score or None, source). source: vet, checks, chip (older answers), conflict, unknown. Same method as the dog module."""
    v = a.get("bcs_vet")
    if v not in (None, ""):
        return int(v), "vet"
    got = [m[a[k]] for k, m in BCS_QUESTIONS if a.get(k) in m]
    if len(got) >= 2:
        def off(s):
            d = [max(lo - s, 0, s - hi) for lo, hi in got]
            return sum(d), max(d), (5 - s if s <= 5 else -s)   # ties: nearer ideal when thin, the higher score when heavy
        best = min(range(1, 10), key=off)
        return (None, "conflict") if off(best)[1] > 1 else (best, "checks")
    if any(a.get(k) for k, _ in BCS_QUESTIONS):
        return None, "unknown"
    return (BCS_FROM_CHIP[a["body_condition"]], "chip") if a.get("body_condition") in BCS_FROM_CHIP else (None, "unknown")


bcs_group = dog.bcs_group


def bcs_text(a):
    """Body condition as shown to the owner: "6 of 9, mildly overweight (owner-estimated)"."""
    b, src = bcs(a)
    if not b:
        return "Answers point to different scores" if src == "conflict" else (a.get("body_condition") or ("Not sure" if any(a.get(k) for k, _ in BCS_QUESTIONS) else None))
    return f"{b} of 9, {BCS_LABELS[b]} ({'vet-scored' if src == 'vet' else 'owner-estimated'})"


losing_weight = dog.losing_weight

# "Is your cat eating?" (Dr. Anil's cat guide, rules 1 and 2): answer -> hours with nothing eaten
EATING = {"Yes": 0, "No, nothing for 12 hours": 12, "No, nothing for 24 hours": 24, "No, nothing for 2 days or more": 48}
_OLD_EATING = {"Not eating": 12, "Hasn't eaten anything in 24 hours": 24, "Hasn't eaten anything in 2 days or more": 48}   # signs in answers saved before 25 Dec 2026


def hours_not_eating(a):
    return max([EATING.get(a.get("eating"), 0)] + [_OLD_EATING.get(x, 0) for x in a.get("concerns") or []])


def not_eating_today(a):
    """Rule 2: an adult with nothing eaten for 24 hours, or a kitten for 12 hours. The body isn't scored and no weight or calorie number is shown."""
    h = hours_not_eating(a)
    return h >= 24 or (h >= 12 and "age" in a and age_months(a["age"]) < STAGES["Young adult"])


def weight_estimate(a, p):
    """Excess weight for an adult cat scored 6-9: each point above 5 is about 10% over ideal (AAHA 2021). Ideal weight to one decimal place
    (Dr. Anil's cat guide), because small errors matter in a small animal. None for kittens, pregnant or nursing cats, unexplained weight loss, or a score of 1-5."""
    b, _ = bcs(a)
    if not b or b <= 5 or p.get("life_stage") == "Kitten" or "weight_lb" not in p or repro(a) in ("pregnant", "nursing") or losing_weight(a) or not_eating_today(a):
        return None
    ideal = round(p["weight_lb"] / (1 + 0.1 * (b - 5)), 1)
    return {"bcs": b, "percent": (b - 5) * 10, "ideal_lb": ideal, "excess_lb": round(p["weight_lb"] - ideal, 1)}


def outside_breed_range(a, p):
    """Adult pedigree cat scored 4-5 whose weight is more than 10% outside the breed's range: a prompt to recheck the entry, nothing else.
    Domestic and mixed cats have no breed standard, so they are never flagged."""
    b, _ = bcs(a)
    if b not in (4, 5) or p.get("life_stage") == "Kitten" or p.get("group") != "Pedigree" or repro(a) in ("pregnant", "nursing") or losing_weight(a) or "weight_lb" not in p:
        return False
    lo, hi = (float(x) for x in p["adult_weight_lb"].split("-"))
    return not (lo * 0.9 <= p["weight_lb"] <= hi * 1.1)


# VALIDATE: months at which each cat life stage BEGINS (AAHA/AAFP 2021 life-stage groups, simplified; the same for every breed).
STAGES = {"Young adult": 12, "Mature adult": 84, "Senior": 120}
SENIOR_MONTHS = 120
# VALIDATE: energy factor x RER, for neutered / intact adult cats, by activity (Merck Veterinary Manual; Kitty sample uses 1.2 for a neutered adult)
ENERGY_FACTOR = {"Low": (1.0, 1.2), "Moderate": (1.2, 1.4), "High": (1.4, 1.6)}
# VALIDATE: activity chip -> play minutes a day when the owner gives no minutes
MINUTES_FROM_LEVEL = {"Low": 10, "Moderate": 20, "High": 30}
ACTIVITY_TARGET_MIN = 30   # AAFP/ISFM play guidance, shown in the Kitty sample: about 30 minutes in 2-3 sessions
# VALIDATE: coat type -> brushing sessions per week
BRUSH_TARGET = {"Short": 1, "Medium": 2, "Long": 3, "Hairless": 0}
JOINT_WORDS = ("dysplasia", "osteochondr", "patellar luxation")
MIXED_BREEDS = ("domestic shorthair", "domestic longhair", "domestic medium hair", "mixed or unknown")


def breeds():
    with open(os.path.join(DATA, "cat-breeds.csv"), newline="", encoding="utf-8") as f:
        return {r["breed"].lower(): r for r in csv.DictReader(f)}


def search_breeds(text):
    t = text.strip().lower()
    names = [r["breed"] for r in breeds().values()]
    exact = [n for n in names if n.lower() == t]
    return exact or [n for n in names if t in n.lower()]


def resolve_breed(name, db=None):
    db = db or breeds()
    n = (name or "").strip().lower()
    return db.get(n) or db["mixed or unknown"]


def life_stage(months):
    stage = "Kitten"
    for name in ("Young adult", "Mature adult", "Senior"):
        if months >= STAGES[name]:
            stage = name
    return stage


def is_joint_risk(row):
    return any(w in row["key_predispositions"].lower() for w in JOINT_WORDS)


def joint_conditions(text):
    """Only the joint-related items from the breed's predisposition list (e.g. 'hip dysplasia'), in the list's order."""
    parts = [x.strip() for x in (text or "").split(";")]
    out = [x for x in parts if any(w in x.lower() for w in JOINT_WORDS)]
    return [x if x[:2].isupper() else x[:1].lower() + x[1:] for x in out]


def join_words(items):
    items = list(items)
    if not items:
        return "joint problems"
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def joints_to_check(text):
    t = (text or "").lower()
    found = [w for k, w in (("patella", "kneecaps"), ("hip", "hips"), ("osteochondr", "joints")) if k in t] or ["hips", "knees"]
    return found[0] if len(found) == 1 else ", ".join(found[:-1]) + " and " + found[-1]


def profile(a):
    db = breeds()
    row = resolve_breed(a.get("breed"), db)
    p = {k: row[k] for k in ("breed", "group", "size_class", "adult_weight_lb", "lifespan_yr", "brachycephalic", "key_predispositions", "recommended_screening", "review_status")}
    if a.get("sex") == "Female":   # "blockage in males" is not for a female cat
        p["key_predispositions"] = re.sub(r",? and blockage in males", "", p["key_predispositions"])
    p["mdr1_risk"] = "no"
    p["display_breed"] = "Mixed breed" if row["breed"] == "Mixed or unknown" else row["breed"]
    p["joint_risk"] = is_joint_risk(p)
    if "age" in a:
        p["age_months"] = age_months(a["age"])
        p["life_stage"] = life_stage(p["age_months"])
    if "weight" in a:
        p["weight_lb"] = weight_lb(a["weight"])
    return p


REPRO_VALUES = {"Pregnant or might be": "pregnant", "Yes": "pregnant", "Unsure": "pregnant", "Nursing kittens": "nursing", "In heat (yowling, restless)": "heat"}


def repro_states(a):
    """Every state ticked, most important first. The question takes more than one answer; older answers files hold a single value."""
    v = a.get("pregnant")
    got = {REPRO_VALUES[x] for x in (v if isinstance(v, list) else [v]) if x in REPRO_VALUES}
    return [x for x in ("pregnant", "nursing", "heat") if x in got]


def repro(a):
    """'pregnant', 'nursing', 'heat' or None."""
    return (repro_states(a) or [None])[0]


# ---------- food ----------
def food_catalog():
    with open(os.path.join(DATA, "cat-food-catalog.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


_FILLER = ("and", "for", "the", "with", "formula", "recipe", "cat", "cats", "food", "kitten", "feline", "adult")


def search_food(brand, product):
    b, words = (brand or "").lower(), [w for w in (product or "").lower().replace("&", " ").split() if len(w) > 2]
    return [r for r in food_catalog() if b and b in r["brand"].lower()
            and all(w in (r["product"] + " " + r["variant"]).lower() or w in _FILLER for w in words)]


def _fed(q, u, k):
    if q in (None, ""):
        return None
    q = float(q)
    if u == "kcal/day":
        return q
    if not k:
        return None
    k = float(k)
    if u == "grams/day":
        return q / 1000 * k
    if u == "ounces/day":
        return q * GRAMS_PER_OZ / 1000 * k
    return q * k  # cups or cans: kcal per unit


def kcal_fed(a):
    """Daily kcal from the main food plus any second food (for example dry plus a can of wet). None when one of them cannot be worked out."""
    first = _fed(a.get("food_quantity"), a.get("food_units"), a.get("food_kcal_per_unit"))
    if first is None:
        return None
    if a.get("second_food") == "Yes" and a.get("food2_quantity") not in (None, ""):
        second = _fed(a.get("food2_quantity"), a.get("food2_units"), a.get("food2_kcal_per_unit"))
        if second is None:
            return None
        return first + second
    return first


def food_stage_mismatch(a, p):
    """VALIDATE: label life stage vs the cat's life stage."""
    ls = a.get("food_life_stage") or ""
    if not ls or ls.startswith("Not sure"):
        return False
    kitten = p.get("life_stage") == "Kitten"
    if kitten and ls.startswith("Adult"):
        return True
    if not kitten and ls.startswith("Growth") and repro(a) not in ("pregnant", "nursing"):   # kitten or all-life-stages food is what pregnant and nursing cats need
        return True
    return False


def kcal_plan(a, p):
    """VALIDATE: factor x resting energy on the ideal weight. Returns the factor and basis, or why no number is shown."""
    if repro(a) in ("pregnant", "nursing"):
        return {"none": repro(a)}
    if "Prescription" in diets(a):
        return {"none": "prescription"}
    if not_eating_today(a):
        return {"none": "not_eating"}
    m = p.get("age_months", 48)
    b, _ = bcs(a)
    if p.get("life_stage") == "Kitten":
        return {"factor": 2.5 if m < 4 else 2.0, "basis": "growing kitten" + (" under 4 months" if m < 4 else ""), "ideal_div": 1.0}
    if not b:
        return {"none": "no_bcs"}
    if b >= 6 and losing_weight(a):
        return {"none": "losing_weight"}   # unexplained weight loss comes first: no weight-loss plan until a vet has looked
    if b >= 6:   # Dr. Anil: 1.0 x resting energy at ideal weight, ideal = current / (1 + 0.1 x (BCS - 5)). Was 1.2 (the Kitty sample) until v1.1. Applies to cats that are eating
        return {"factor": 1.0, "basis": "weight-loss plan, on the estimated ideal weight", "ideal_div": 1 + 0.1 * (b - 5), "loss": True}
    level = a.get("activity_level") if a.get("activity_level") in ENERGY_FACTOR else "Moderate"
    intact = a.get("spay_neuter") in ("Not Spayed / Neutered", "Scheduled")
    f = ENERGY_FACTOR[level][1 if intact else 0]
    basis = f"{'intact' if intact else ('spayed' if a.get('sex') == 'Female' else 'neutered')} adult, {level.lower()} activity"
    return {"factor": f, "basis": basis, "ideal_div": 1.0, "underweight": b <= 3}


def kcal_factor(a, p):
    return kcal_plan(a, p).get("factor")


def rubric_answers(a, p):
    r = {"pet_name": a.get("pet_name"), "group": p["group"], "life_stage": p.get("life_stage"), "age_months": p.get("age_months", 48)}
    if "weight_lb" in p:
        r["weight_lb"] = p["weight_lb"]
    # Medical
    r["heartworm_months_missed"] = 12 if a.get("heartworm") == "No" else int(a.get("hw_months_missed") or 0)
    core = [a.get(k) for k in ("vac_fvrcp", "vac_rabies")]
    if p.get("life_stage") == "Kitten":
        core.append(a.get("vac_felv"))   # FeLV is core for kittens
    if any(core):
        r["core_vaccines_current"] = all(c == "Up to date" for c in core if c is not None)
    if a.get("flea_tick"):
        r["flea_tick_current"] = a["flea_tick"] == "Yes"
    if a.get("last_vet_visit"):
        r["months_since_wellness_exam"] = MONTHS_FROM_VISIT[a["last_vet_visit"]]
    if a.get("retrovirus_status"):
        r["retrovirus_unknown"] = a["retrovirus_status"] == "Never tested or not sure"
    r["joint_risk_breed"] = p["joint_risk"]
    r["joint_plan"] = a.get("joint_plan") == "Yes"
    # Nutrition
    b, _ = bcs(a)
    if not b and repro(a) in ("pregnant", "nursing"):
        b = 5   # body condition is not asked or scored now; the rest of the nutrition area still is
    if b and not a.get("_nutrition_unscored") and not not_eating_today(a):
        r["bcs"] = b
    r["losing_weight"] = losing_weight(a)
    r["kcal_plan"] = kcal_plan(a, p)
    r["no_treats"] = a.get("treats") == "None"
    if a.get("complete_balanced") in ("Yes", "No"):
        r["complete_balanced_food"] = a["complete_balanced"] == "Yes"
    r["treats_over_10pct"] = a.get("treats") in TREATS_HIGH
    fed = kcal_fed(a)
    if fed is not None:
        r["kcal_fed"] = round(fed)
    r["food_stage_mismatch"] = food_stage_mismatch(a, p)
    f = kcal_factor(a, p)
    if f is not None:
        r["kcal_factor"] = f
    # Activity
    mins = a.get("activity_minutes")
    if mins in (None, "") and a.get("activity_level") in MINUTES_FROM_LEVEL:
        mins = MINUTES_FROM_LEVEL[a["activity_level"]]
        r["activity_minutes_estimated"] = True
    r["repro"] = repro(a)
    if r["repro"] in ("pregnant", "nursing"):
        r["activity_unscored"] = r["repro"]   # activity drops during pregnancy and nursing, so it is not scored until weaning
    elif mins not in (None, ""):
        r["activity_min_per_day"] = float(mins)
    # Reported health concerns (Dr. Anil: relevant concerns count, not every symptom)
    from . import urgency
    r["concern_points"], r["concern_names"] = urgency.concern_points(a, p)
    # Behavior: scored once the litter boxes are known
    beh = a.get("cat_behaviors") or []
    if a.get("litter_boxes") not in (None, ""):
        r["litter_boxes"] = int(float(a["litter_boxes"]))
        r["cats_in_home"] = int(float(a.get("cats_in_home") or 1))
        r["hours_alone"] = float(a.get("hours_alone") or 0)
        r["scratches_furniture"] = "Scratch the furniture" in beh
        r["night_activity"] = "Have night-time zoomies or wake you early" in beh
        r["outside_box"] = "Pee or poop outside the litter box" in beh
        r["fear_or_aggression"] = "Show fear or aggression" in beh
        r["stress_signs"] = any(x in beh for x in ("Overgroom or pull out fur", "Hide a lot", "Yowl or cry a lot"))
        r["not_carrier_trained"] = a.get("carrier_trained") == "No"
    # Hygiene
    if a.get("coat_brushing") not in (None, ""):
        r["brushes_per_week"] = float(a["coat_brushing"])
        r["brushing_target_per_week"] = BRUSH_TARGET.get(a.get("coat_type"), 1)
        r["nails_overdue"] = a.get("nails") == "Overdue/unsure"
        dr = a.get("dental_routine") or []
        r["dental_routine"] = bool(dr) and "None" not in dr
        r["ears_never_checked"] = a.get("ear_checks") == "Never"
    return r
