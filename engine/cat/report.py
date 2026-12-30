"""Cat: build the Health Scorecard (Output format) from app answers: profile -> rubric -> rules -> render.

The cat counterpart of engine/dog/report.py. build() and aborted() return the same dict, with content["animal"] = "cat",
so the shared renderer (engine/render.py) prints cat wording.
"""
import csv, datetime, os, re
from .. import render
from . import careplan, food_lookup, mapping, rubric, rules, scorecard, urgency

AREAS = ["medical", "nutritional", "activity", "behavioral", "hygiene"]
from ..dog.report import COLLAPSE_AREAS   # the five long sections start closed on screen; printing and PDFs show everything (same switch as the dog report)
# Cat reference-library rows printed in every cat report because fixed text relies on them (draft: Dr. Anil to confirm before launch)
ALWAYS_SOURCES = ["C01", "C02", "C03", "C04", "C07", "C08", "C09", "C10", "C15", "C16", "C17", "C18", "C22"]


def library():
    with open(os.path.join(mapping.DATA, "cat-reference-library.csv"), newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


class Ctx:
    def __init__(self, a, p, r, s):
        self.a, self.p, self.r, self.s = a, p, r, s
        self.name = a.get("pet_name") or "Your cat"
        female = a.get("sex") == "Female"
        self.he, self.his, self.him = ("she", "her", "her") if female else ("he", "his", "him")
        self.fixed = "spayed" if female else "neutered"
        self.fix, self.fixing = ("spay", "spaying") if female else ("neuter", "neutering")
        self.repro = mapping.repro(a)
        self.repros = mapping.repro_states(a)
        self.preg = self.repro in ("pregnant", "nursing")
        self.stage = p.get("life_stage", "Mature adult")
        self.weight = round(p.get("weight_lb", 0), 1) if p.get("weight_lb", 0) % 1 else int(p.get("weight_lb", 0))
        b = p["display_breed"]
        self.mixed = b == "Mixed breed"
        base = re.sub(r"\s*\(.*?\)", "", b).strip()
        self.breed_plural = "Mixed-breed cats" if self.mixed else (base + "s" if not base.endswith("s") else base)
        self.group_label = "mixed-breed" if p["group"] == "Domestic" else p["group"]


def _oz(lb):
    return round(lb * 16)


def _unscored(k, a, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is {'pregnant' if r['activity_unscored'] == 'pregnant' else 'nursing'}"
    if k == "nutritional" and a.get("_nutrition_unscored"):
        return "Not scored: " + a["_nutrition_unscored"]
    return "Not scored"


def drivers(area, r, s, a=None):
    """Plain-English reasons behind each penalty (mirrors rubric.py)."""
    d = []
    a = a or {}
    if area == "medical":
        if r.get("heartworm_months_missed"):
            d.append(f"heartworm preventive missed {r['heartworm_months_missed']} of last 12 months" if r["heartworm_months_missed"] < 12 else "no heartworm prevention")
        if r.get("core_vaccines_current") is False: d.append("core vaccines not confirmed current")
        if r.get("flea_tick_current") is False: d.append("no flea prevention")
        lim = 6 if r.get("life_stage") == "Senior" else 12
        if r.get("months_since_wellness_exam", 0) > lim: d.append(f"wellness exam overdue ({r['months_since_wellness_exam']} months)")
        if r.get("retrovirus_unknown"): d.append("FeLV/FIV status unknown")
        if r.get("joint_risk_breed") and not r.get("joint_plan"): d.append("no joint plan yet")
        if r.get("concern_points"): d.append("signs you reported: " + ", ".join(r["concern_names"]))
    elif area == "nutritional":
        n, b = s.get("nutrition"), r.get("bcs")
        if r.get("repro") in ("pregnant", "nursing"): pass
        elif r.get("losing_weight"): d.append("unexplained weight loss")
        elif b and b >= 6 and not n: d.append(f"body condition {b} of 9")
        elif b and b >= 6: d.append(f"about {n['overweight_lb']:g} lb over ideal weight (body condition {b} of 9)")
        elif b and b <= 3: d.append(f"underweight (body condition {b} of 9)")
        if r.get("complete_balanced_food") is False: d.append("food not complete and balanced")
        if r.get("treats_over_10pct"): d.append("treats over 10% of calories")
        if r.get("food_stage_mismatch"): d.append("food life stage does not match")
        if n and n.get("kcal_fed") and abs(n["kcal_fed_diff_pct"]) > 15:
            free = "free-fed dry food, " if (a.get("feeding_method") or "").startswith("Dry food left out") else ""
            d.append(f"{free}about {abs(n['kcal_fed_diff_pct'])}% {'over' if n['kcal_fed_diff_pct'] > 0 else 'under'} the meal calories")
    elif area == "activity":
        t, m = s.get("activity_target_min"), r.get("activity_min_per_day", 0)
        if t and m < t: d.append(f"about {int(m)} of {t} target minutes of play a day")
    elif area == "behavioral":
        for k, label in (("scratches_furniture", "scratches the furniture"), ("night_activity", "night-time zoomies or early wake-ups"), ("fear_or_aggression", "fear or aggression"),
                         ("outside_box", "pees or poops outside the litter box"), ("stress_signs", "signs of stress"), ("not_carrier_trained", "not comfortable in a carrier")):
            if r.get(k): d.append(label)
        if r.get("hours_alone", 0) > 12: d.append(f"alone {int(r['hours_alone'])} hours a day")
        if r.get("litter_boxes", 9) < r.get("cats_in_home", 1) + 1:
            d.append(f"{r['litter_boxes']} litter box{'es' if r['litter_boxes'] != 1 else ''} for {r.get('cats_in_home', 1)} cat{'s' if r.get('cats_in_home', 1) != 1 else ''} (needs {r.get('cats_in_home', 1) + 1})")
    elif area == "hygiene":
        if r.get("brushes_per_week", 9) < r.get("brushing_target_per_week", 0): d.append(f"coat brushed {int(r['brushes_per_week'])}x a week (target {r['brushing_target_per_week']}x)")
        if r.get("nails_overdue"): d.append("nails overdue")
        if r.get("dental_routine") is False: d.append("no home dental care")
        if r.get("ears_never_checked"): d.append("ears never checked")
    txt = "; ".join(d) if d else "no gaps found in your answers"
    return txt[0].upper() + txt[1:]


def _subtitle(a, p, c, now):
    years, months = divmod(p.get("age_months", 0), 12)
    age_txt = f"{years} year{'s' if years != 1 else ''}" if years else f"{months} month{'s' if months != 1 else ''}"
    sex = (a.get("sex") or "").lower()
    fixed = {"Spayed / Neutered": f", {c.fixed}", "Not Spayed / Neutered": ", intact"}.get(a.get("spay_neuter"), "")
    living = {"Indoors only": " · indoor only", "Mostly indoors": " · mostly indoors", "Indoors and outdoors": " · indoors and outdoors", "Mostly outdoors": " · mostly outdoors"}.get(a.get("living"), "")
    return age_txt, f"{p['display_breed']} · {age_txt} · {sex}{fixed}{living} · assessed {now:%b %d, %Y}"


def aborted(a, now=None):
    """Any U1 finding: the report is the emergency and nothing else."""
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
    content = {"animal": "cat", "aborted": True, "status": urgency.ABORT_STATUS, "pet": {"name": c.name, "subtitle": sub},
               "urgency": {"verdict": {"band": "U1", "label": urgency.BANDS["U1"]}, "findings": fs, "gaps": [],
                           "headline": urgency.EMERGENCY_HEADLINE.format(**fmt), "message": urgency.EMERGENCY_MESSAGE,
                           "reported": reported, "on_the_way": tips, "resume": urgency.RESUME_NOTE.format(**fmt)},
               "data_as_of": f"{now:%b %d, %Y, %I:%M %p}"}
    return {"content": content, "profile": p, "rubric_answers": {}, "scores": None, "rules_fired": [f["id"] for f in fs], "aborted": True}


def _resolve(a, brand, product, allow_web):
    row, status, alts = food_lookup.resolve(a[brand], a[product], allow_web=allow_web)
    return {"status": status, "row": row, "alternatives": [f"{h['product']} - {h['variant']}" for h in alts]}


def build(a, now=None, allow_web=True):
    now = now or datetime.datetime.now()
    a = dict(a)
    ab = aborted(a, now)
    if ab:
        return ab
    food = food2 = None
    if a.get("food_brand") and a.get("food_product"):
        food = _resolve(a, "food_brand", "food_product", allow_web)
        row = food["row"]
        if row:
            k = food_lookup.per_unit(row, a.get("food_units"))
            if k:
                a["food_kcal_per_unit"] = k
            a["food_life_stage"] = food_lookup.life_stage(row)
    a["_food"] = food
    if a.get("second_food") == "Yes" and a.get("food2_brand") and a.get("food2_product"):
        food2 = _resolve(a, "food2_brand", "food2_product", allow_web)
        if food2["row"]:
            k = food_lookup.per_unit(food2["row"], a.get("food2_units"))
            if k:
                a["food2_kcal_per_unit"] = k
    a["_food2"] = food2
    # Nutrition is scored only when calories fed are known for every food given. Otherwise the area is left out and the weights renormalise.
    why = None
    if a.get("food_units") != "kcal/day" and not a.get("food_kcal_per_unit"):
        why = {"ambiguous": "the product name matches more than one recipe", "no_key": "the product is not in the food catalog and web lookup is off",
               "not_found": "no calorie data was found for the product"}.get((food or {}).get("status"), "no food brand and product were given" if not food else "the product's calories were not available for the units used")
    elif a.get("second_food") == "Yes" and a.get("food2_units") != "kcal/day" and not a.get("food2_kcal_per_unit"):
        why = "the calories of the second food were not available"
    if mapping.not_eating_today(a):   # Dr. Anil's cat guide, rule 2: a vet today, and no body score, weight or calorie number
        why = f"{(a.get('pet_name') or 'your cat')} isn't eating and needs a vet today"
        for k in ("body_condition", "bcs_vet") + tuple(q for q, _ in mapping.BCS_QUESTIONS):
            a.pop(k, None)
    if why:
        a["_nutrition_unscored"] = why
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
        dr = drivers(k, r, s, a) if k in s["areas"] else _unscored(k, a, r, c)
        areas.append({"key": k, "driver": dr, "why": dr + ".", "intro": secs[k]["intro"], "blocks": secs[k]["blocks"]})
    age_txt, subtitle = _subtitle(a, p, c, now)
    for cd in plan:
        used_src += [x for x in cd["sources"] if x not in used_src]
    fs = urgency.findings(a, p)
    gs = urgency.gaps(a, (food or {}).get("status"))
    used_src += [x for x in ("C23",) if fs and x not in used_src]
    used_src += [x for x in ("C27",) if any(f["band"] == "U2" for f in fs) and x not in used_src]
    used_src += [x for x in ALWAYS_SOURCES if x not in used_src and not (x == "C16" and a.get("sex") != "Female")]   # C16 = spay age and mammary cancer: a female-only claim
    if a.get("food_brand") or a.get("food2_brand"):
        used_src += [x for x in ("C19",) if x not in used_src]
    peer_breed = "mixed-breed cat" if p["display_breed"] == "Mixed breed" else p["display_breed"]
    indoor = "indoor " if a.get("living") == "Indoors only" else ""
    src = []
    for i in sorted(used_src, key=lambda z: int(z[1:])):
        e = lib.get(i)
        if e:
            label = f"{e['source']}" if e["abbreviation"] in e["source"] else f"{e['source']} ({e['abbreviation']})"
            src.append((f"[{label}]({e['url']})" if e["url"] else label) + f" · read status: {e['read_status']} {{{{red}}}}")
    content = {
        "animal": "cat",
        "disclaimer": scorecard.DISCLAIMER,
        "pet": {"name": c.name, "subtitle": subtitle,
                "peer_label": f"{age_txt.replace(' ', '-').replace('years', 'year').replace('months', 'month')}-old {indoor}{peer_breed}",
                "peer_label_short": peer_breed, "pronoun_poss": c.his,
                "notes": ([f"Nutrition is not scored because {a['_nutrition_unscored']}. {'It can be scored once ' + c.he + ' is eating again.' if mapping.not_eating_today(a) else 'Add the exact food brand and product name to include it.'}"] if a.get("_nutrition_unscored") else [])
                         + ([f"Activity is not scored while {c.name} is {'pregnant (or might be)' if r['activity_unscored'] == 'pregnant' else 'nursing'}: it is expected to drop, so it says little about how fit {c.he} is. It is scored again after the kittens are weaned."]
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
