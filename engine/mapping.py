"""App answers -> breed profile -> rubric answers.

Every constant in this file is listed in the clinical logic document; those marked VALIDATE are
highlighted in blue there and are DRAFT until the clinical team signs them off.
Values marked "Dr. Anil" come from his edits to the Dog v2.1 review and his three guides (22-23 Dec 2026).
"""
import csv, os, re

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KG_TO_LB = 2.2046

# Life stages (Dr. Anil, "Dog breed puppy and senior ages", 23 Dec 2026). They replace "puppy under 12 months, senior from 7 years for every size".
#   Senior age    = 0.75 x expected lifespan, rounded to half a year (AAHA 2019: the last 25% of life).
#   Puppy until   = the end of growth for the breed's size class.
# Breeds in data/dog-breed-ages.csv use their own row. Everything else uses the size group of the expected adult weight.
MATURE_MONTHS = 36
SENIOR_YR_BY_GROUP = {"Toy": 10, "Small": 10, "Medium": 9.5, "Large": 8.5, "Giant": 7}      # sheet "Size groups"
PUPPY_MONTHS_BY_GROUP = {"Toy": 10, "Small": 10, "Medium": 12, "Large": 15, "Giant": 24}    # sheet "Puppy age rules"
GROUP_FROM_SIZE = {"small": "Small", "medium": "Medium", "large": "Large", "giant": "Giant"}
TINY_ADULT_KG = 5.5   # "toy and very small breeds" for the low-blood-sugar advice (Toy group in the sheet: under 5.5 kg)
# Clinical Review v1.2 section 5.1: energy factor x RER, by activity, for neutered / intact adult dogs
ENERGY_FACTOR = {"Low": (1.2, 1.4), "Moderate": (1.4, 1.6), "High": (1.6, 1.8), "Very High": (2.0, 2.0)}
# Treat answers that mean treats are likely over 10% of calories
TREATS_HIGH = ("More than five", "Table food often", "More than 10% of daily food")
BLOOD_THINNERS = ("clopidogrel", "aspirin", "warfarin", "rivaroxaban")
SIZE_FROM_CHOICE = {"Small (under 20 lb)": "small", "Medium (20-50 lb)": "medium", "Large (51-90 lb)": "large", "Giant (over 90 lb)": "giant"}
MIXED_ROW = {"small": "Mixed Breed - Small (<20 lb)", "medium": "Mixed Breed - Medium (20-50 lb)",
             "large": "Mixed Breed - Large (51-90 lb)", "giant": "Mixed Breed - Giant (>90 lb)"}

# VALIDATE: body-condition chip -> BCS (1-9)
BCS_FROM_CHIP = {"Underweight": 3, "Lean": 4, "Ideal": 5, "Overweight": 6, "Obese": 8}   # older answers files only: the app now asks the three checks below

# Body condition score, 1-9 (Dr. Anil, "Dog overweight calculation and BCS guide", 22 Dec 2026). The owner answers three plain
# questions and the app works out the score. The findings come from the guide's table; which scores each answer points to is an
# app decision, so the vet panel should confirm it (the guide says the same).
BCS_LABELS = {1: "severely underweight", 2: "very underweight", 3: "underweight", 4: "ideal, lean", 5: "ideal", 6: "mildly overweight",
              7: "overweight", 8: "obese", 9: "severely obese"}
BCS_RIBS = {"Ribs, spine and hips stand out from a distance": (1, 1), "Ribs easily seen, no fat felt": (2, 2), "Ribs easily felt with no fat, hip bones starting to show": (3, 3),
            "Ribs easily felt under a thin layer": (4, 5), "Ribs felt with slight extra fat over them": (6, 6), "Ribs hard to feel": (7, 7),
            "Ribs felt only with firm pressure, or not at all": (8, 9)}
BCS_WAIST = {"Bony, with a very sharp waist": (1, 2), "Very clear waist": (3, 4), "Waist easy to see": (5, 5), "Waist visible but not prominent": (6, 6),
             "Waist barely visible or gone": (7, 7), "No waist, broad back": (8, 9)}
BCS_TUCK = {"Belly tucks up very sharply": (1, 3), "Belly tucks up": (4, 5), "Slight belly tuck": (6, 7), "No belly tuck": (7, 8), "Belly hangs or bulges": (9, 9)}
BCS_QUESTIONS = (("bcs_ribs", BCS_RIBS), ("bcs_waist", BCS_WAIST), ("bcs_tuck", BCS_TUCK))


def bcs(a):
    """(score or None, source). source: vet, checks, chip (older answers), conflict, unknown."""
    v = a.get("bcs_vet")
    if v not in (None, ""):
        return int(v), "vet"
    got = [m[a[k]] for k, m in BCS_QUESTIONS if a.get(k) in m]
    if len(got) >= 2:
        def off(s):
            d = [max(lo - s, 0, s - hi) for lo, hi in got]
            return sum(d), max(d), (5 - s if s <= 5 else -s)   # ties: nearer ideal when thin, the higher score when heavy (owners often score too low)
        best = min(range(1, 10), key=off)
        return (None, "conflict") if off(best)[1] > 1 else (best, "checks")
    if any(a.get(k) for k, _ in BCS_QUESTIONS):
        return None, "unknown"
    return (BCS_FROM_CHIP[a["body_condition"]], "chip") if a.get("body_condition") in BCS_FROM_CHIP else (None, "unknown")


def bcs_group(b):
    """Underweight 1-3, Ideal 4-5, Overweight 6-7, Obese 8-9."""
    return None if not b else "Underweight" if b <= 3 else "Ideal" if b <= 5 else "Overweight" if b <= 7 else "Obese"


def bcs_text(a):
    """Body condition as shown to the owner: "6 of 9, mildly overweight (owner-estimated)"."""
    b, src = bcs(a)
    if not b:
        return "Answers point to different scores" if src == "conflict" else (a.get("body_condition") or ("Not sure" if any(a.get(k) for k, _ in BCS_QUESTIONS) else None))
    return f"{b} of 9, {BCS_LABELS[b]} ({'vet-scored' if src == 'vet' else 'owner-estimated'})"


def losing_weight(a):
    return "Losing weight" in (a.get("concerns") or [])


CANCER_NOW = "Active cancer or on treatment"


def active_cancer(a):
    """Dr. Anil, 28 Dec 2026: these dogs need an individual nutrition plan, so no weight-loss target, calorie number or diet change is given."""
    return CANCER_NOW in (a.get("conditions") or [])


def weight_estimate(a, p):
    """Excess weight for an adult scored 6-9: each point above 5 is about 10% over ideal (AAHA 2021). None when the formula must not be used:
    puppies, pregnant or nursing dogs, unexplained weight loss, or a score of 1-5."""
    b, _ = bcs(a)
    if not b or b <= 5 or p.get("life_stage") == "Puppy" or "weight_lb" not in p or repro(a) in ("pregnant", "nursing") or losing_weight(a) or active_cancer(a):
        return None
    ideal = p["weight_lb"] / (1 + 0.1 * (b - 5))
    return {"bcs": b, "percent": (b - 5) * 10, "ideal_lb": ideal, "excess_lb": p["weight_lb"] - ideal}


def outside_breed_range(a, p):
    """Adult purebred scored 4-5 whose weight is more than 10% outside the breed's range: a prompt to recheck the entry, nothing else."""
    b, _ = bcs(a)
    if b not in (4, 5) or p.get("life_stage") == "Puppy" or p.get("no_breed_range") or repro(a) in ("pregnant", "nursing") or losing_weight(a) or "weight_lb" not in p:
        return False
    lo, hi = p["weight_range_lb"]
    return not ((lo or 0) * 0.9 <= p["weight_lb"] <= hi * 1.1)

# VALIDATE: activity chip -> minutes/day when the owner gives no minutes
MINUTES_FROM_LEVEL = {"Low": 15, "Moderate": 35, "High": 60, "Very High": 90}
# VALIDATE: last-visit chip -> months since wellness exam
MONTHS_FROM_VISIT = {"Within 6 months": 3, "6-12 months ago": 9, "1-2 years ago": 18, "Over 2 years ago": 30, "Never / not sure": 30}
# VALIDATE: coat type -> brushing sessions per week
BRUSH_TARGET = {"Short": 1, "Medium": 2, "Long or double": 3, "Curly (poodle-type)": 3, "Hairless": 0}
# VALIDATE: words in the breed predispositions that make a breed "joint-risk"
# Hip or elbow dysplasia, cruciate disease, a slipping kneecap or joint cartilage disease ("kidney dysplasia" must not match)
JOINT_WORDS = ("hip dysplasia", "elbow dysplasia", "cruciate", "patellar luxation", "kneecap", "osteochondr", "joint cartilage")

# Dr. Anil's MDR1 table (family pet guide, 24 Dec 2026): breed -> (how common, advice)
MDR1_TABLE = {"Collie": ("About 70% of Collies carry", "test"), "Whippet": ("About 50-65% of long-haired Whippets carry", "test"),
              "Australian Shepherd": ("About 50% of Australian Shepherds carry", "test"), "Miniature American Shepherd": ("About 50% of Miniature American Shepherds carry", "test"),
              "Shetland Sheepdog": ("About 15% of Shetland Sheepdogs carry", "test"), "German Shepherd": ("About 10% of German Shepherds carry", "test"),
              "Old English Sheepdog": ("About 5% of Old English Sheepdogs carry", "test"), "Border Collie": ("Under 5% of Border Collies carry", "test"),
              "Belgian Malinois": ("", "unconfirmed")}
HERDING_CROSS = ("About 10% of herding-breed crosses carry", "test")


# VALIDATE: grams and ounces convert with kcal per kg; 1 oz = 28.35 g
GRAMS_PER_OZ = 28.35


def food_catalog():
    with open(os.path.join(DATA, "food-catalog.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def search_food(brand, product):
    b, words = (brand or "").lower(), [w for w in (product or "").lower().replace("&", " ").split() if len(w) > 2]
    return [r for r in food_catalog() if b and b in r["brand"].lower()
            and all(w in (r["product"] + " " + r["variant"]).lower() or w in ("and", "for", "the", "with", "formula", "recipe", "dog", "dogs", "food") for w in words)]


def kcal_fed(a):
    """Daily kcal from food quantity, units and label calories. None when it cannot be worked out."""
    q, u, k = a.get("food_quantity"), a.get("food_units"), a.get("food_kcal_per_unit")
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
    return q * k  # cups, cans, scoops: kcal per unit


def food_stage_mismatch(a, p):
    """VALIDATE: label life stage vs the dog's life stage."""
    ls = a.get("food_life_stage") or ""
    if not ls or ls.startswith("Not sure"):
        return False
    puppy = p.get("life_stage") == "Puppy"
    if puppy and ls.startswith("Adult"):
        return True
    if puppy and p["size_class"] in ("large", "giant") and ls.startswith("All life stages") and "large-breed" not in ls:
        return True
    if not puppy and ls.startswith("Growth") and repro(a) not in ("pregnant", "nursing"):   # growth or all-life-stages food is what pregnant and nursing dogs need
        return True
    return False


def breed_ages():
    """Dr. Anil's table: 120 breeds with senior age, puppy age and adult weight."""
    with open(os.path.join(DATA, "dog-breed-ages.csv"), newline="", encoding="utf-8") as f:
        return {r["breed"].lower(): r for r in csv.DictReader(f)}


_KEEP_CAPITAL = ("Addison", "Cushing", "Fanconi", "Legg-Calve-Perthes", "Shar-Pei", "Scottie", "Collie")


def _low(s):
    """First letter to lower case, except names (Addison disease, MDR1, L-2-HGA)."""
    s = s.strip()
    return s if not s or s.startswith(_KEEP_CAPITAL) or not s[1:2].islower() else s[0].lower() + s[1:]


def breed_health():
    """Dr. Anil's family pet guide (24 Dec 2026), 119 breeds: what to watch for, what to ask, home care and when to get help."""
    with open(os.path.join(DATA, "dog-breed-health.csv"), newline="", encoding="utf-8") as f:
        out = {}
        for r in csv.DictReader(f):
            checks = r["vet_checks"].replace("Heart", "heart").replace("heart listening at yearly visit; scan if advised", "heart listening, and a scan if advised").replace(" at yearly visit", "")
            extra = " ".join(x for x in re.split(r"(?<=[.;])\s+", r["extra_check"]) if x and not re.match(r"(?i)see MDR1 tab|breed link unconfirmed", x))
            parts = lambda s: [_low(x) for x in s.split(";") if x.strip()]
            out[r["breed"].lower()] = {"risks": parts(r["health_risks"]), "checks": parts(checks), "extra": extra, "home": parts(r["home_care"]), "help": r["get_help"],
                                       "dna": r["dna_test"] if "before surgery" in r["dna_test"] else ""}
        return out


def breeds():
    """Breed rows. The health risks come from Dr. Anil's family pet guide. A breed that isn't in it (Affenpinscher)
    borrows the health-risk text of its size (generic = yes), and the report says so."""
    with open(os.path.join(DATA, "dog-breeds.csv"), newline="", encoding="utf-8") as f:
        db = {r["breed"].lower(): dict(r, generic="", age_only="") for r in csv.DictReader(f)}
    for r in breed_ages().values():
        if not r["engine_breed"]:
            size = {"Toy": "small"}.get(r["growth_class"], r["growth_class"].lower())
            db[r["breed"].lower()] = dict(db[MIXED_ROW[size].lower()], breed=r["breed"], group=r["akc_group"], size_class=size, generic="yes", age_only="yes",
                                          adult_weight_lb=f"{r['min_adult_lb']}-{r['max_adult_lb']}", lifespan_yr=f"{r['lifespan_min_yr']}-{r['lifespan_max_yr']}",
                                          brachycephalic=r["flat_face"], mdr1_risk=r["mdr1"])
    guide = breed_health()
    for r in breed_ages().values():
        g, row = guide.get(r["breed"].lower()), db.get((r["engine_breed"] or r["breed"]).lower())
        if g and row:
            row.update(guide=g, generic="", key_predispositions="; ".join(g["risks"]), recommended_screening="; ".join(g["checks"]))
    return db


# Names the app's breed list uses -> rows in dog-breeds.csv (VALIDATE with product)
BREED_ALIASES = {"bulldog": "Bulldog (English)", "cocker spaniel": "Cocker Spaniel (American)",
                 "collie": "Collie (Rough/Smooth)", "pit bull terrier": "Staffordshire/Pit Bull-type Terrier"}
BREED_ALIASES.update({r["breed"].lower(): r["engine_breed"] for r in breed_ages().values() if r["engine_breed"] and r["engine_breed"] != r["breed"]})
# "Poodle" has no size in the app: adults are sized by weight; puppies default to Miniature.
# Dr. Anil: Toy 4-6 lb, Miniature 10-15 lb, Standard 40-70 lb. A weight between two ranges goes to the nearer one.
POODLE_MAX_LB = {"Poodle (Toy)": 8, "Poodle (Miniature)": 27.5}


def resolve_breed(name, a, db=None):
    """App breed name -> breed row, or None (not listed / mixed / unknown)."""
    db = db or breeds()
    n = (name or "").strip().lower()
    if n in db:
        return db[n]
    if n in BREED_ALIASES:
        return db[BREED_ALIASES[n].lower()]
    if n == "poodle":
        pick = "Poodle (Miniature)"
        if "age" in a and "weight" in a and age_months(a["age"]) >= 12:
            lb = weight_lb(a["weight"])
            pick = "Poodle (Toy)" if lb <= POODLE_MAX_LB["Poodle (Toy)"] else (
                "Poodle (Miniature)" if lb <= POODLE_MAX_LB["Poodle (Miniature)"] else "Poodle (Standard)")
        return db[pick.lower()]
    return None


def search_breeds(text):
    t = text.strip().lower()
    names = [r["breed"] for r in breeds().values() if not r["breed"].startswith("Mixed Breed")]
    exact = [n for n in names if n.lower() == t]
    return exact or [n for n in names if t in n.lower()]


def age_months(age):
    if isinstance(age, (int, float)):
        return int(age)
    return int(age.get("years", 0)) * 12 + int(age.get("months", 0))


def weight_lb(w):
    if isinstance(w, (int, float)):
        return float(w)
    v = float(w["value"])
    return round(v * KG_TO_LB, 1) if w.get("unit", "lb") == "kg" else v


def growth_group(kg):
    """Dr. Anil's size classes by average adult weight; exactly 45 kg counts as Giant."""
    return "Giant" if kg >= 45 else "Large" if kg > 25 else "Medium" if kg > 10 else "Small" if kg > 4 else "Toy"


def _age_row(engine_breed):
    n = (engine_breed or "").lower()
    return next((r for r in breed_ages().values() if n and n in (r["engine_breed"].lower(), r["breed"].lower())), None)


def stage_limits(row, size=None):
    """(puppy until months, senior from months, basis). Breed row first, then size group. For a cross, pass the size the owner picked:
    Dr. Anil said never to average the parents' weights (28 Dec 2026)."""
    r1 = _age_row(row["breed"])
    if r1 and not size:
        return int(r1["puppy_max_months"]), int(float(r1["senior_age_yr"]) * 12), "breed"
    g = GROUP_FROM_SIZE[size or row["size_class"]]
    return PUPPY_MONTHS_BY_GROUP[g], int(SENIOR_YR_BY_GROUP[g] * 12), f"{g.lower()}-size cross" if size else f"{g.lower()} size"


def life_stage(months, puppy_until, senior_from):
    if months < puppy_until:
        return "Puppy"
    if months >= senior_from:
        return "Senior"
    return "Mature adult" if months >= MATURE_MONTHS else "Young adult"


def is_joint_risk(row):
    return any(w in row["key_predispositions"].lower() for w in JOINT_WORDS)


def joints_to_check(text):
    """Joints named in a breed's predispositions, in plain words: kneecaps, hips, elbows, knee ligaments."""
    t = (text or "").lower()
    found = [w for k, w in (("patella", "kneecaps"), ("kneecap", "kneecaps"), ("hip", "hips"), ("elbow", "elbows"), ("cruciate", "knee ligaments")) if k in t]
    found = list(dict.fromkeys(found)) or ["hips", "elbows"]
    return found[0] if len(found) == 1 else ", ".join(found[:-1]) + " and " + found[-1]


def _mdr1(row, second, display):
    """(how common, advice) from Dr. Anil's MDR1 table: test, ask (mixed breeds) or unconfirmed; None for other breeds."""
    name = lambda r: (_age_row(r["breed"]) or r)["breed"] if r else None
    hits = [n for n in (name(row), name(second)) if n in MDR1_TABLE]
    if display == "Mixed breed":
        return ("About 5% of mixed-breed dogs carry", "ask")
    if not hits:
        return None
    if not second:
        return MDR1_TABLE[hits[0]]
    tested = [n for n in hits if MDR1_TABLE[n][1] == "test"]
    return MDR1_TABLE[hits[0]] if not tested else MDR1_TABLE["Whippet"] if tested == ["Whippet"] else HERDING_CROSS


def profile(a):
    """Breed row(s) + derived values. Works on partial answers (used during intake)."""
    db = breeds()
    row = resolve_breed(a.get("breed"), a, db)
    if a.get("breed_type") == "Mixed / unknown" or row is None:
        size = SIZE_FROM_CHOICE.get(a.get("size_class"), "medium")
        row = db[MIXED_ROW[size].lower()]
    p = {k: row[k] for k in ("breed", "group", "size_class", "adult_weight_lb", "lifespan_yr", "brachycephalic", "mdr1_risk",
                             "key_predispositions", "recommended_screening", "review_status")}
    p["generic"] = bool(row["generic"])
    p["display_breed"] = row["breed"] if row["group"] != "Mixed" else "Mixed breed"
    second = resolve_breed(a.get("breed_secondary"), a, db)
    if second:
        p["display_breed"] = f"{p['breed']} x {second['breed']}"
        for k in ("key_predispositions", "recommended_screening"):
            p[k] = "; ".join(dict.fromkeys(x.strip() for x in (p[k] + "; " + second[k]).split(";")))
        for k in ("brachycephalic", "mdr1_risk"):
            if second[k] in ("yes", "mild", "partial") and p[k] == "no":
                p[k] = second[k]
    p["guide"] = row.get("guide")
    if second and second.get("guide") and p["guide"]:   # a cross of two known breeds: both parents' lists
        g1, g2 = p["guide"], second["guide"]
        both = lambda k: list(dict.fromkeys(g1[k] + g2[k]))
        text = lambda k: " ".join(dict.fromkeys(x for x in re.split(r"(?<=\.)\s+", f"{g1[k]} {g2[k]}".strip()) if x))
        p["guide"] = {"risks": both("risks"), "checks": both("checks"), "home": both("home"), "extra": text("extra"), "help": text("help"), "dna": "; ".join(dict.fromkeys(x for x in (g1["dna"], g2["dna"]) if x))}
    p["mdr1"] = _mdr1(row, second, p["display_breed"])
    p["joint_risk"] = is_joint_risk(p)
    cross = row["group"] != "Mixed" and (bool(second) or a.get("breed_type") == "Crossbreed (known parents)")
    if cross:   # the owner's answer to "Size when grown"; an old answers file without it uses the bigger parent
        sizes = ["small", "medium", "large", "giant"]
        parents = [x["size_class"] for x in (row, second) if x]
        p["size_class"] = SIZE_FROM_CHOICE.get(a.get("size_class")) or max(parents, key=lambda x: sizes.index(x) if x in sizes else 0)
    p["puppy_until"], p["senior_from"], p["stage_basis"] = stage_limits(row, p["size_class"] if cross else None)
    # Weight range for the "recheck the entry" prompt: the widest of our breed row and Dr. Anil's sheet. One published figure is treated as a maximum.
    ar = _age_row(row["breed"])
    lo, hi = (float(x) for x in row["adult_weight_lb"].split("-"))
    if ar:
        lo2, hi2 = float(ar["min_adult_lb"]), float(ar["max_adult_lb"])
        if row["age_only"]:
            lo, hi = lo2, hi2
        else:
            lo, hi = (lo if lo2 == hi2 else min(lo, lo2)), max(hi, hi2)
    p["weight_range_lb"] = (None if lo == hi else lo, hi)
    p["no_breed_range"] = row["group"] in ("Mixed", "Designer") or cross
    p["tiny"] = float(ar["avg_adult_kg"]) < TINY_ADULT_KG if ar and not cross else (row["group"] == "Mixed" or cross) and p["size_class"] == "small"
    if "age" in a:
        p["age_months"] = age_months(a["age"])
        p["life_stage"] = life_stage(p["age_months"], p["puppy_until"], p["senior_from"])
    if "weight" in a:
        p["weight_lb"] = weight_lb(a["weight"])
    return p


def diets(a):
    d = a.get("diet_type")
    return d if isinstance(d, list) else ([d] if d else [])


REPRO_VALUES = {"Pregnant or might be": "pregnant", "Yes": "pregnant", "Unsure": "pregnant", "Nursing puppies": "nursing",
                "In heat (estrus)": "heat", "In heat (spotting blood)": "heat"}


def repro_states(a):
    """Every state ticked, most important first. The question takes more than one answer (Abhishek's workflow, 22 Dec 2026);
    older answers files hold a single value."""
    v = a.get("pregnant")
    got = {REPRO_VALUES[x] for x in (v if isinstance(v, list) else [v]) if x in REPRO_VALUES}
    return [x for x in ("pregnant", "nursing", "heat") if x in got]


def repro(a):
    """'pregnant', 'nursing', 'heat' or None."""
    return (repro_states(a) or [None])[0]


def meds_text(a):
    return " ".join(a.get("medications") or []).lower()


def kcal_plan(a, p):
    """VALIDATE: Clinical Review v1.2 section 5.1. Returns the factor and the weight it applies to, or why no number is shown."""
    if repro(a) in ("pregnant", "nursing"):
        return {"none": repro(a)}
    if active_cancer(a):
        return {"none": "cancer"}
    if "Prescription" in diets(a):
        return {"none": "prescription"}
    m = p.get("age_months", 36)
    b, _ = bcs(a)
    if p.get("life_stage") == "Puppy":
        return {"factor": 3.0 if m < 4 else 2.0, "basis": "growing puppy" + (" under 4 months" if m < 4 else ""), "ideal_div": 1.0}
    if not b:
        return {"none": "no_bcs"}
    if b >= 6 and losing_weight(a):
        return {"none": "losing_weight"}   # unexplained weight loss comes first: no weight-loss plan until a vet has looked
    if b >= 6:   # Dr. Anil: 1.0 x resting energy at ideal weight, ideal = current / (1 + 0.1 x (BCS - 5)); no extra senior factor
        return {"factor": 1.0, "basis": "weight-loss plan, on the estimated ideal weight", "ideal_div": 1 + 0.1 * (b - 5), "loss": True}
    level = a.get("activity_level") if a.get("activity_level") in ENERGY_FACTOR else "Moderate"
    intact = a.get("spay_neuter") in ("Not Spayed / Neutered", "Scheduled")  # unknown counts as neutered
    f = ENERGY_FACTOR[level][1 if intact else 0]
    basis = f"{'intact' if intact else ('spayed' if a.get('sex') == 'Female' else 'neutered')} adult, {level.lower()} activity"
    if m >= p.get("senior_from", 10 ** 6) and level not in ("High", "Very High"):
        f, basis = round(f * 0.9, 2), basis + ", senior x 0.9"
    return {"factor": f, "basis": basis, "ideal_div": 1.0, "underweight": b <= 3}


def kcal_factor(a, p):
    k = kcal_plan(a, p)
    return k.get("factor")


def rubric_answers(a, p):
    """Translate app answers into the keys scripts/score.py expects. Missing inputs drop that area."""
    r = {"pet_name": a.get("pet_name"), "group": p["group"], "life_stage": p.get("life_stage"), "age_months": p.get("age_months", 36)}
    if "weight_lb" in p:
        r["weight_lb"] = p["weight_lb"]
    # Medical
    r["heartworm_months_missed"] = 12 if a.get("heartworm") == "No" else int(a.get("hw_months_missed") or 0)
    core = [a.get(k) for k in ("vac_dapp", "vac_rabies", "vac_lepto")]
    if any(core):
        r["core_vaccines_current"] = all(c == "Up to date" for c in core)  # VALIDATE: "Not sure" counts as not current
    if a.get("flea_tick"):
        r["flea_tick_current"] = a["flea_tick"] == "Yes"
    if a.get("last_vet_visit"):
        r["months_since_wellness_exam"] = MONTHS_FROM_VISIT[a["last_vet_visit"]]
    r["joint_risk_breed"] = p["joint_risk"]
    r["joint_plan"] = a.get("joint_plan") == "Yes"
    # Nutrition
    b, _ = bcs(a)
    if not b and repro(a) in ("pregnant", "nursing"):
        b = 5   # body condition is not asked or scored now; the rest of the nutrition area still is
    if b and not a.get("_nutrition_unscored"):
        r["bcs"] = b
    r["losing_weight"] = losing_weight(a)
    r["active_cancer"] = active_cancer(a)
    r["tiny_puppy"] = bool(p.get("tiny")) and p.get("life_stage") == "Puppy"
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
    # Reported health concerns (Dr. Anil, open question 6: relevant concerns count, not every symptom)
    from . import urgency
    r["concern_points"], r["concern_names"] = urgency.concern_points(a, p)
    # Behavior
    beh = a.get("alone_behaviors") or []
    if a.get("hours_alone") not in (None, ""):
        r["hours_alone"] = float(a["hours_alone"])
        r["destructive_when_alone"] = "Chews/destroys things" in beh
        r["separation_anxiety_signs"] = "Howls/drools/scratches doors" in beh
        r["fear_or_aggression"] = "Fear or aggression" in beh
        r["not_crate_trained"] = a.get("crate_trained") == "No"
        r["no_basic_training"] = a.get("training_level") == "None"
    # Hygiene
    if a.get("coat_brushing") not in (None, ""):
        r["brushes_per_week"] = float(a["coat_brushing"])
        r["brushing_target_per_week"] = BRUSH_TARGET.get(a.get("coat_type"), 1)
        r["nails_overdue"] = a.get("nails") == "Overdue/unsure"
        dr = a.get("dental_routine") or []
        r["dental_routine"] = bool(dr) and "None" not in dr
        r["floppy_ears"] = a.get("ear_shape") == "Floppy"
        r["ears_checked_weekly"] = a.get("ear_checks") == "Weekly"
    return r
