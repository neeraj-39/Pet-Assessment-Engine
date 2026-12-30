"""Build the Health Scorecard (Output format) from app answers: profile -> rubric -> rules -> render."""
import csv, datetime, os, re
from .. import render
from . import careplan, food_lookup, mapping, rubric, rules, scorecard, urgency

AREAS = ["medical", "nutritional", "activity", "behavioral", "hygiene"]
# The five long sections start closed on screen and open on a tap; printing and PDFs always show everything (Dr. Anil, open question on report length)
COLLAPSE_AREAS = True


# Claim-level references for statements printed in every dog report (draft: Dr. Anil / Abhishek to confirm before launch).
CLAIM_REFERENCES = [
    "Reference for a specific claim: AAFCO Dog Food Nutrient Profiles (adult maintenance, per 1,000 kcal ME)",
    "Reference for a specific claim: American Heartworm Society, year-round prevention and annual testing",
    "Reference for a specific claim: FDA CVM fact sheet on isoxazoline flea and tick products (2018, updated 2019)",
    "Reference for a specific claim: 2022 AAHA Canine Vaccination Guidelines (2024 update: leptospirosis core for all dogs)",
    "Reference for a specific claim: AAHA 2019 Canine Life Stage Guidelines (spay and neuter timing)",
    "Reference for a specific claim: Hart et al. 2020, Front Vet Sci 7:388 (age of neutering, 35 breeds, UC Davis)",
    "Reference for a specific claim: Montoya et al. 2023, Front Vet Sci 10:1082102 (life expectancy by size group, used for the senior age)",
    "Reference for a specific claim: 2021 AAHA Nutrition and Weight Management Guidelines (each body-condition point above 5 is about 10% over ideal weight)",
    "Reference for a specific claim: Hoffman, Creevy & Promislow 2013, PLOS ONE (reproductive status, lifespan and cause of death in dogs; University of Georgia data)",
    "Reference for a specific claim: Egenvall et al. 2001, J Vet Intern Med (pyometra incidence in insured Swedish dogs)",
    "Reference for a specific claim: Barbeau-Gregoire et al. 2022, Int J Mol Sci (nutraceuticals in canine osteoarthritis)",
    "Reference for a specific claim: Kealy et al. 2002, JAVMA (diet restriction, life span and age-related changes in dogs)",
    "Reference for a specific claim: AVSAB position statement on humane dog training (2021); AVMA policy on canine devocalization",
    "Reference for a specific claim: ASPCA Animal Poison Control and AKC lists of people foods to avoid or allow",
    "Reference for a specific claim: Tufts Petfoodology / AAHA Trends on home-cooked diets; Texas A&M and Dog Aging Project 2025 study",
]


def library():
    with open(os.path.join(mapping.DATA, "reference-library.csv"), newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


class Ctx:
    def __init__(self, a, p, r, s):
        self.a, self.p, self.r, self.s = a, p, r, s
        self.name = a.get("pet_name") or "Your dog"
        female = a.get("sex") == "Female"
        self.he, self.his, self.him = ("she", "her", "her") if female else ("he", "his", "him")
        self.fixed = "spayed" if female else "neutered"
        self.fix, self.fixing = ("spay", "spaying") if female else ("neuter", "neutering")
        self.repro = mapping.repro(a)
        self.repros = mapping.repro_states(a)
        self.preg = self.repro in ("pregnant", "nursing")
        self.stage = p.get("life_stage", "Mature adult")
        self.weight = round(p.get("weight_lb", 0))
        b = p["display_breed"]
        base = re.sub(r"\s*\(.*?\)", "", b).strip()
        self.breed_plural = "Mixed-breed dogs of this size" if b == "Mixed breed" else "Dogs this size" if p.get("generic") else (base + "s" if not base.endswith("s") else base)
        self.group_label = {"Mixed": f"{p['size_class']} mixed-breed", "Designer": "doodle-type"}.get(p["group"], p["group"])


def _unscored(k, a, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is {'pregnant' if r['activity_unscored'] == 'pregnant' else 'nursing'}"
    if k == "nutritional" and a.get("_nutrition_unscored"):
        return "Not scored: " + a["_nutrition_unscored"]
    return "Not scored"


def drivers(area, r, s):
    """Plain-English reasons behind each penalty (mirrors rubric.py)."""
    d = []
    if area == "medical":
        if r.get("heartworm_months_missed"):
            d.append(f"heartworm preventive missed {r['heartworm_months_missed']} of last 12 months" if r["heartworm_months_missed"] < 12 else "no heartworm prevention")
        if r.get("core_vaccines_current") is False: d.append("core vaccines not confirmed current")
        if r.get("flea_tick_current") is False: d.append("no flea and tick prevention")
        lim = 6 if r.get("life_stage") in ("Senior", "Geriatric") else 12
        if r.get("months_since_wellness_exam", 0) > lim: d.append("wellness exam overdue")
        if r.get("joint_risk_breed") and not r.get("joint_plan"): d.append("no joint plan yet")
        if r.get("concern_points"): d.append("signs you reported: " + ", ".join(r["concern_names"]))
    elif area == "nutritional":
        n, b = s.get("nutrition"), r.get("bcs")
        if r.get("repro") in ("pregnant", "nursing"): pass
        elif r.get("losing_weight"): d.append("unexplained weight loss")
        elif b and b >= 6 and r.get("active_cancer"): pass
        elif b and b >= 6 and not n: d.append(f"body condition {b} of 9")
        elif b and b >= 6: d.append(f"about {n['overweight_lb']} lb over ideal weight; body condition {b} of 9")
        elif b and b <= 3: d.append(f"underweight; body condition {b} of 9")
        if r.get("complete_balanced_food") is False: d.append("food not complete and balanced")
        if r.get("treats_over_10pct"): d.append("treats over 10% of calories")
        if r.get("food_stage_mismatch"): d.append("food life stage does not match")
        if n and n.get("kcal_fed") and abs(n["kcal_fed_diff_pct"]) > 15: d.append(f"feeding {abs(n['kcal_fed_diff_pct'])}% {'over' if n['kcal_fed_diff_pct'] > 0 else 'under'} the calorie target")
    elif area == "activity":
        t, m = s.get("activity_target_min"), r.get("activity_min_per_day", 0)
        if t and m < t: d.append(f"about {int(m)} of {t} target minutes a day")
    elif area == "behavioral":
        for k, label in (("hours_alone", None), ("destructive_when_alone", "destructive when alone"), ("separation_anxiety_signs", "signs of separation stress"),
                         ("fear_or_aggression", "fear or aggression"), ("not_crate_trained", "not crate trained"), ("no_basic_training", "no basic training")):
            if k == "hours_alone":
                if r.get(k, 0) > 8: d.append(f"alone {int(r[k])} hours a day")
            elif r.get(k): d.append(label)
    elif area == "hygiene":
        if r.get("brushes_per_week", 9) < r.get("brushing_target_per_week", 0): d.append(f"coat brushed {int(r['brushes_per_week'])}x a week (target {r['brushing_target_per_week']}x)")
        if r.get("nails_overdue"): d.append("nails overdue")
        if r.get("dental_routine") is False: d.append("no home dental care")
        if r.get("floppy_ears") and not r.get("ears_checked_weekly"): d.append("floppy ears not checked weekly")
    txt = "; ".join(d) if d else "no gaps found in your answers"
    return txt[0].upper() + txt[1:]


def _subtitle(a, p, c, now):
    years, months = divmod(p.get("age_months", 0), 12)
    age_txt = f"{years} year{'s' if years != 1 else ''}" if years else f"{months} month{'s' if months != 1 else ''}"
    sex = (a.get("sex") or "").lower()
    fixed = {"Spayed / Neutered": f", {c.fixed}", "Not Spayed / Neutered": ", intact"}.get(a.get("spay_neuter"), "")
    return age_txt, f"{p['display_breed']} · {age_txt} · {sex}{fixed} · assessed {now:%b %d, %Y}"


def aborted(a, now=None):
    """Any U1 finding: the report is the emergency and nothing else (Clinical Review v1.2, section 2, step 5)."""
    now = now or datetime.datetime.now()
    p = mapping.profile(a)
    fs = [f for f in urgency.findings(a, p) if f["band"] == "U1"]
    if not fs:
        return None
    c = Ctx(a, p, {}, {})
    _, sub = _subtitle(a, p, c, now)
    fmt = dict(name=c.name, him=c.him)
    tips = [t.format(**fmt) for t in urgency.ON_THE_WAY] + [urgency.EXTRA_TIPS[f["id"]].format(**fmt) for f in fs if f["id"] in urgency.EXTRA_TIPS]
    reported = list(dict.fromkeys(m for f in fs for m in f["matched"]))
    content = {"aborted": True, "status": urgency.ABORT_STATUS, "pet": {"name": c.name, "subtitle": sub},
               "urgency": {"verdict": {"band": "U1", "label": urgency.BANDS["U1"]}, "findings": fs, "gaps": [],
                           "headline": urgency.EMERGENCY_HEADLINE.format(**fmt), "message": urgency.EMERGENCY_MESSAGE,
                           "reported": reported, "on_the_way": tips, "resume": urgency.RESUME_NOTE.format(**fmt)},
               "data_as_of": f"{now:%b %d, %Y, %I:%M %p}"}
    return {"content": content, "profile": p, "rubric_answers": {}, "scores": None, "rules_fired": [f["id"] for f in fs], "aborted": True}


def build(a, now=None, allow_web=True):
    now = now or datetime.datetime.now()
    a = dict(a)
    ab = aborted(a, now)
    if ab:
        return ab
    food = None
    if a.get("food_brand") and a.get("food_product"):
        row, status, alts = food_lookup.resolve(a["food_brand"], a["food_product"], allow_web=allow_web)
        food = {"status": status, "row": row, "alternatives": [f"{h['product']} - {h['variant']}" for h in alts]}
        if row:
            k = food_lookup.per_unit(row, a.get("food_units"))
            if k:
                a["food_kcal_per_unit"] = k
            a["food_life_stage"] = food_lookup.life_stage(row)
    a["_food"] = food
    # Nutrition is scored only when calories fed are known: a matched product with a calorie value for the
    # owner's unit, or a quantity entered in kcal/day. Otherwise the area is left out and the weights renormalise.
    if a.get("food_units") != "kcal/day" and not a.get("food_kcal_per_unit"):
        a["_nutrition_unscored"] = {"ambiguous": "the product name matches more than one recipe",
                                    "no_key": "the product is not in the food catalog and web lookup is off",
                                    "not_found": "no calorie data was found for the product"}.get(
            (food or {}).get("status"), "no food brand and product name were given" if not food else "the product's calories were not available for the units used")
    p = mapping.profile(a)
    r = mapping.rubric_answers(a, p)
    s = rubric.main(r)
    c = Ctx(a, p, r, s)
    lib = library()
    fired, used_src = {}, []
    for ru in rules.RULES:
        body = ru["fn"](c)
        if body:
            fired[ru["id"]] = body
            used_src += [x for x in ru["sources"] if x not in used_src]
    plan = careplan.build(c)
    secs = scorecard.build(c, fired, plan, AREAS)
    areas = []
    for k in AREAS:
        dr = drivers(k, r, s) if k in s["areas"] else _unscored(k, a, r, c)
        areas.append({"key": k, "driver": dr, "why": dr + ".", "intro": secs[k]["intro"], "blocks": secs[k]["blocks"]})
    age_txt, subtitle = _subtitle(a, p, c, now)
    for card in plan:
        used_src += [x for x in card["sources"] if x not in used_src]
    fs = urgency.findings(a, p)
    gs = urgency.gaps(a, (food or {}).get("status"))
    used_src += [x for x in ("R27",) if fs and x not in used_src]
    used_src += [x for x in ("R30",) if any(f["band"] == "U2" for f in fs) and x not in used_src]
    peer = "mixed-breed dog" if p["display_breed"] == "Mixed breed" else p["display_breed"]
    src = []
    for i in used_src:
        e = lib.get(i)
        if e:
            label = f"{e['source']} ({e['abbreviation']})"
            src.append((f"[{label}]({e['url']})" if e["url"] else label) + " {{red}}")
    pyo = a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered" and not c.preg   # same test as the pyometra line in the spay / neuter section
    src += [r + " {{red}}" for r in CLAIM_REFERENCES if pyo or "pyometra" not in r]
    content = {
        "disclaimer": scorecard.DISCLAIMER,
        "pet": {"name": c.name, "subtitle": subtitle,
                "peer_label": f"{age_txt.replace(' ', '-').replace('years', 'year').replace('months', 'month')}-old {peer}",
                "peer_label_short": peer, "pronoun_poss": c.his,
                "notes": ([f"Nutrition is not scored because {a['_nutrition_unscored']}. Add the exact food brand and product name to include it."] if a.get("_nutrition_unscored") else [])
                         + ([f"Activity is not scored while {c.name} is {'pregnant (or might be)' if r['activity_unscored'] == 'pregnant' else 'nursing'}: it is expected to drop, so it says little about how fit {c.he} is. It is scored again after the puppies are weaned."]
                            if r.get("activity_unscored") else [])},
        "urgency": {"verdict": urgency.verdict(fs, gs), "findings": fs, "gaps": gs},
        "careplan": {"cards": plan, "note": getattr(c, "careplan_note", "")},
        "collapsible": COLLAPSE_AREAS,
        "scores": s, "areas": areas, "sources": src, "data_as_of": f"{now:%b %d, %Y, %I:%M %p}",
    }
    return {"content": content, "profile": p, "rubric_answers": r, "scores": s,
            "rules_fired": list(fired), "findings": [f["id"] for f in fs], "aborted": False}


def to_html(result):
    return render.render(result["content"])
