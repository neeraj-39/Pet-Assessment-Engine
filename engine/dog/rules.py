"""Recommendation rules. Each rule: id, area, title, when (plain-English condition, shown in the
logic document), test(c) -> bool, body(c) -> list of paragraphs, sources (Reference Library ids).
Every rule is DRAFT until the clinical team validates its condition, wording and source.
{{red}} in text = pending vet-panel review (shown as a red dot in the report).
"""
from . import mapping

RULES = []


def rule(id, area, title, when, sources):
    def wrap(fn):
        RULES.append(dict(id=id, area=area, title=title, when=when, sources=sources, fn=fn))
        return fn
    return wrap


def _any(lst, *vals):
    return any(v in (lst or []) for v in vals)


# ------------------------------ MEDICAL ------------------------------
@rule("M01", "medical", "Core vaccines", "Always", ["R02"])
def m01(c):
    out = [f"Keep {c.name}'s **core vaccines** current: **DAPP**, **rabies** (required by law) and **leptospirosis**."]
    if c.p.get("age_months", 36) < 12:
        out.append("Puppies need a series: DAPP every 2-4 weeks until at least 16 weeks old, rabies at 12-16 weeks, and 2 leptospirosis doses 2-4 weeks apart. Your vet sets the dates. {{red}}")
    late = [n for k, n in (("vac_dapp", "DAPP"), ("vac_rabies", "rabies"), ("vac_lepto", "leptospirosis")) if c.a.get(k) in ("Overdue", "Not sure")]
    if late:
        out.append(f"**{(lambda t: t[0].upper() + t[1:])(', '.join(late))}** {'is' if len(late) == 1 else 'are'} overdue or not confirmed. Check {c.his} records and book a visit to catch up. {{{{red}}}}")
    elif c.a.get("vac_dapp"):
        out.append(f"{c.name}'s core vaccines are up to date. Adults usually need DAPP every 3 years and leptospirosis every year; rabies follows your local law. {{{{red}}}}")
    return out


@rule("M02", "medical", "Lifestyle vaccines", "Lifestyle includes dog parks, daycare/boarding, travel, hiking or swimming", ["R02"])
def m02(c):
    if not _any(c.a.get("lifestyle"), "Dog parks", "Daycare/boarding/grooming", "Travel", "Hiking/trails", "Swimming/water", "Hunting/working"):
        return None
    out = []
    if _any(c.a.get("lifestyle"), "Dog parks", "Daycare/boarding/grooming", "Travel"):
        out.append("Dog parks, daycare, boarding and travel: ask your vet about **Bordetella** (kennel cough) and **canine influenza**.")
    if _any(c.a.get("lifestyle"), "Hiking/trails", "Hunting/working"):
        out.append("Trails and woods: ask about **Lyme** vaccine where ticks carry Lyme disease, on top of tick prevention.")
    if _any(c.a.get("lifestyle"), "Swimming/water", "Hiking/trails"):
        out.append("Lakes, puddles and wildlife areas raise **leptospirosis** risk, so keep that vaccine on schedule.")
    return out + ["{{red}}"]


@rule("M03", "medical", "Heartworm", "Heartworm prevention = Yes and 0 months missed", ["R03"])
def m03(c):
    if c.a.get("heartworm") != "Yes" or c.r.get("heartworm_months_missed", 0):
        return None
    return ["Give heartworm prevention **12 months a year** and test **every 12 months**, as the American Heartworm Society recommends.",
            f"{c.name} has not missed a dose. Set a monthly reminder so it stays that way."]


@rule("M04", "medical", "Heartworm", "Heartworm prevention = Yes and 1 or more months missed", ["R03"])
def m04(c):
    n = c.r.get("heartworm_months_missed", 0)
    if c.a.get("heartworm") != "Yes" or not n:
        return None
    return ["Give heartworm prevention **12 months a year** and test **every 12 months**, as the American Heartworm Society recommends.",
            f"{c.name} missed **{n}** of the last 12 months. **Ask your vet before restarting**; they may want a test first, because giving preventive to an infected dog can cause a serious reaction. {{{{red}}}}"]


@rule("M05", "medical", "Heartworm", "Heartworm prevention = No", ["R03"])
def m05(c):
    if c.a.get("heartworm") != "No":
        return None
    return [f"{c.name} is not on heartworm prevention. Heartworm spreads through mosquito bites and can damage the heart and lungs.",
            "**Talk to your vet before starting a preventive.** Dogs 7 months and older usually need a heartworm test first. {{red}}"]


@rule("M06", "medical", "Flea & tick protection", "Flea & tick prevention = Yes and no fleas seen", ["R07"])
def m06(c):
    if c.a.get("flea_tick") != "Yes" or _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        return None
    return [f"Keep {c.name} protected **all year**. Fleas and ticks spread Lyme disease, ehrlichiosis and tapeworms."]


@rule("M07", "medical", "Flea & tick protection", "Flea & tick prevention = No, or Coat & Skin includes Fleas / Parasites", ["R07"])
def m07(c):
    if c.a.get("flea_tick") != "No" and not _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        return None
    out = []
    if _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        out.append(f"You noticed fleas or parasites on {c.name}. Treat every pet in the home and wash bedding; ask your vet which product fits.")
    if c.a.get("flea_tick") == "No":
        out.append(f"{c.name} is not on flea and tick prevention. Most vets recommend it **all year**. Many options are prescription only, so ask your vet which suits your area. {{{{red}}}}")
    return out


@rule("M08", "medical", "Joints", "Breed predispositions mention dysplasia, cruciate disease or patellar luxation", ["R01", "R14"])
def m08(c):
    if not c.p["joint_risk"]:
        return None
    out = [f"{c.breed_plural} are prone to joint problems, so joint care starts now.",
           f"**Keeping {c.name} lean protects {c.his} joints more than any supplement does.** Omega-3 fish oil (EPA + DHA) has the best evidence for joint comfort. Ask your vet whether it suits {c.him} and how much to give. {{{{red}}}}"]
    out.append("A 2022 review found glucosamine/chondroitin showed little benefit. If you use any supplement, choose products with an NASC quality seal, and ask your vet for the dose; Spencera won't set it.")
    if c.a.get("joint_plan") != "Yes":
        out.append(f"Ask your vet for a joint plan at the next visit: target weight, exercise type and when to check {c.his} {mapping.joints_to_check(c.p['key_predispositions'])}.")
    return out


GENERAL_CHECKS = "joints if limping or stiff; heart listening; eyes; teeth; skin and ears; weight; new lumps, weight loss, tiredness"


@rule("M09", "medical", "Breed watch list", "Always (Dr. Anil's family pet guide, 24 December 2026)", ["R13", "R14"])
def m09(c):
    g = c.p.get("guide")
    if not g:   # mixed breeds, doodles, and a breed that isn't in the guide: one general checklist
        risks = "; ".join(mapping._low(x) for x in c.p["key_predispositions"].split(";") if not x.strip().lower().startswith(("consider", "inherits")))
        who = f"{c.breed_plural[0].lower() if c.breed_plural.startswith(('Mixed', 'Dogs')) else c.breed_plural[0]}{c.breed_plural[1:]}"
        first = f"We don't have a reviewed health-risk list for the {c.p['display_breed']} yet. " if c.p.get("generic") else ""
        return [f"{first}Conditions seen more often in {who}: {risks}. This is what to watch for, not a prediction for {c.name}.", f"**Ask at the yearly visit:** {GENERAL_CHECKS}. {{{{red}}}}"]
    out = [f"Things to watch for in {c.breed_plural}: {'; '.join(g['risks'])}. This is not a diagnosis, or a prediction for {c.name}.", f"**Ask at the yearly visit:** {'; '.join(g['checks'])}. {{{{red}}}}"]
    if g["extra"]:
        out.append(f"**Extra for this breed:** {g['extra']}")
    if g["dna"]:
        out.append(f"**DNA test worth asking about:** {g['dna']}.")
    home = ["small frequent meals" if x == "small frequent meals for puppies" else x for x in g["home"] if c.stage == "Puppy" or "puppies" not in x]
    if home:
        out.append(f"**At home:** {'; '.join(home)}.")
    if g["help"]:
        out.append(f"**Get help quickly:** {g['help']}")
    return out


@rule("M10", "medical", "Medicine sensitivity (MDR1)", "Dr. Anil's MDR1 table: breeds to test, herding-breed crosses, and mixed breeds (ask first)", ["R35", "R36", "R37"])
def m10(c):
    if not c.p.get("mdr1"):
        return None
    common, advice = c.p["mdr1"]
    if advice == "ask":
        return [f"{common} the **MDR1** gene change, which makes some medicines dangerous. Ask your vet, and test before any high-risk medicine, especially if {c.name} may have herding-breed parents. {{{{red}}}}"]
    out = ([f"{common} the **MDR1** gene change, which makes some medicines dangerous. Ask your vet about a simple cheek-swab or blood test for {c.name}, and tell every vet about it. {{{{red}}}}"] if advice == "test" else
           [f"The **MDR1** gene change makes some medicines dangerous. A link with the {c.p['display_breed']} is not confirmed, so ask your vet before any high-risk medicine. {{{{red}}}}"])
    return out + ["**Never give loperamide (Imodium).** Your vet must check the dose first for acepromazine, cyclosporine and cancer medicines. High doses of ivermectin, and livestock wormers, can poison the nervous system.",
                  "Don't stop heartworm prevention without asking your vet."]


@rule("M11", "medical", "Flat face (brachycephalic)", "Breed brachycephalic = yes or mild", ["R01"])
def m11(c):
    if c.p["brachycephalic"] not in ("yes", "mild"):
        return None
    return [f"Flat-faced dogs overheat and struggle to breathe more easily. Keep {c.name} cool, use a harness rather than a collar, and tell your vet about snoring, noisy breathing or tiring fast. {{{{red}}}}"]


@rule("M12", "medical", "Wellness exams", "Last wellness exam over 12 months ago (over 6 months for senior and geriatric)", ["R02"])
def m12(c):
    m = c.r.get("months_since_wellness_exam")
    limit = 6 if c.stage in ("Senior", "Geriatric") else 12
    if m is None or m <= limit:
        return None
    every = "every 6 months" if limit == 6 else "once a year"
    return [f"{c.name} is due for a wellness exam. AAHA advises a check-up {every} at {c.his} life stage ({c.stage.lower()}). {{{{red}}}}"]


@rule("M13", "medical", "Conditions and medicines on file", "Any condition, allergy, medication or supplement entered", [])
def m13(c):
    conds = [x for x in (c.a.get("conditions") or []) if x != "None"]
    meds, sup, alg = c.a.get("medications") or [], c.a.get("supplements") or [], c.a.get("allergies") or []
    if not (conds or meds or sup or alg):
        return None
    out = []
    if conds:
        out.append(f"Conditions on file: {', '.join(conds)}. **Your vet's treatment plan comes first**; the advice in this report is general.")
    if alg:
        out.append(f"Allergies on file: {', '.join(alg)}. Mention them at every visit and before any new food or medicine.")
    if meds or sup:
        out.append(f"Medicines and supplements on file: {', '.join(meds + sup)}. Spencera does not change medicines or doses; ask your vet before adding anything new.")
    return out


@rule("M14", "medical", "Spay or neuter", "Spay / Neuter = Not Spayed / Neutered and not pregnant", ["R02"])
def m14(c):
    if c.a.get("spay_neuter") != "Not Spayed / Neutered" or c.preg:
        return None
    return [f"{c.name} is not {c.fixed}. The best timing depends on breed, size and sex, so ask your vet about the pros and cons for {c.him}. {{{{red}}}}"]


@rule("M15", "medical", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing, or in heat in the last two months (asked on the first screen)", ["R01", "R16", "R28", "R29"])
def m15(c):
    out = []
    if not c.repros and c.a.get("recent_heat") == "Yes" and c.a.get("sex") == "Female" and c.a.get("spay_neuter") != "Spayed / Neutered":
        return [f"{c.name} was in heat in the last two months. This is when a serious womb infection (**pyometra**) most often develops, sometimes with no discharge you can see.",
                "**See a vet today (in-person or tele-advisory)** for fever, vomiting, a lot of thirst, a reduced appetite, or painful, hot or swollen teats. **Go to a vet now** for discharge with illness, a swollen belly, severe weakness or collapse."]
    if "pregnant" in c.repros:
        out += [f"Confirm the pregnancy with your vet, and ask before giving {c.name} any medicine, vaccine or deworming product.",
                f"This report leaves out calorie targets and weight-loss advice, and does not score activity or body condition while {c.he} is pregnant."]
    if "nursing" in c.repros:
        out += [f"Nursing takes a lot more energy, protein and water. This report leaves out calorie targets and does not score activity or body condition while {c.he} is nursing."]
    if "heat" in c.repros:
        out += [f"{c.name} is in heat. Most dogs come into heat twice a year, for 2-4 weeks each time. Some show little or no bleeding but can still become pregnant."]
    return out + ["The care steps, and the signs that need a vet, are in the section below."] if out else None


@rule("M16", "medical", "Yearly heartworm and tick-borne disease screening",
      "Dog 7 months or older (always); worded as a priority when heartworm doses were missed, prevention is not given, or tick exposure (trails, hunting, fleas or ticks seen)", ["R24", "R03"])
def m16(c):
    months = c.p.get("age_months", 0)
    if months < 7:
        return [f"From 7 months of age, ask your vet about yearly heartworm and tick-borne disease screening for {c.name}, such as the **IDEXX SNAP 4Dx Plus** or an equivalent test. {{{{red}}}} {{{{blue}}}}"]
    why = []
    if c.r.get("heartworm_months_missed"):
        why.append("heartworm prevention was missed or not given, so a test should come before restarting")
    ticks = _any(c.a.get("lifestyle"), "Hiking/trails", "Hunting/working") or _any(c.a.get("coat_skin"), "Fleas / Parasites") or c.a.get("flea_tick") == "No"
    if ticks:
        why.append(f"{c.he} may be exposed to ticks")
    out = [f"Ask your vet for **yearly heartworm and tick-borne disease screening**, such as the **IDEXX SNAP 4Dx Plus** or an equivalent test. One small blood sample checks for heartworm and for exposure to Lyme disease, anaplasmosis and ehrlichiosis, with results in minutes at many clinics. {{{{red}}}} {{{{blue}}}}"]
    if why:
        out.append(f"This is a priority for {c.name} because {' and '.join(why)}.")
    out.append("A positive result needs your vet's follow-up; it does not by itself mean your dog is sick.")
    return out


# ------------------------------ NUTRITIONAL ------------------------------
@rule("M17", "medical", "Active cancer or treatment", "Conditions includes Active cancer or on treatment (Dr. Anil, 28 Dec 2026)", ["R27"])
def m17(c):
    if not mapping.active_cancer(c.a):
        return None
    return [f"**Follow the plan from your vet or oncologist first.** It comes before anything in this report.",
            f"Dogs with cancer need their own feeding plan, so this report shows no calorie number and no weight-loss target for {c.name}.",
            f"Don't cut {c.his} food, change {c.his} diet or add supplements without asking them. Tell them if {c.he} loses weight or muscle, or eats less."]


@rule("N01", "nutritional", "Daily calories", "BCS known and not pregnant or possibly pregnant", ["R01", "R02"])
def n01(c):
    n = c.s.get("nutrition")
    if not n or c.preg:
        return None
    ideal = (f"{c.his.capitalize()} estimated ideal weight is about **{n['ideal_weight_lb']}** lb, and the target is set on that." if n["ideal_weight_estimated"]
             else "The target is set on that weight.")
    out = [f"{c.name} weighs **{c.weight}** lb. {ideal}",
           f"Total: **{n['total_kcal']:,}** kcal/day (range {n['range_low']:,}-{n['range_high']:,}; {n['kcal_factor']} x resting energy of {n['rer_kcal']:,} kcal, {n['kcal_basis']}). "
           f"Meals: **{n['meal_kcal']:,}** kcal. Treats: up to **{n['treat_kcal']:,}** kcal.",
           f"Water: about **{n['water_floz']}** fl oz/day. Keep a full, clean bowl out at all times."]
    if c.stage == "Puppy":
        out.append("Puppies grow fast: recheck weight every 2 weeks and adjust with your vet. {{red}}")
    if n.get("kcal_fed"):
        d = n["kcal_fed_diff_pct"]
        food = " ".join(x for x in (c.a.get("food_brand"), c.a.get("food_product")) if x) or "the food"
        line = f"You feed {c.a.get('food_quantity')} {c.a.get('food_units')} of {food}: about **{n['kcal_fed']:,}** kcal a day, {abs(d)}% {'above' if d > 0 else 'below'} the meal target."
        if abs(d) > 15:
            line += f" {'Cut back' if d > 0 else 'Increase'} gradually toward about {n['meal_kcal']:,} kcal and recheck weight in 2-4 weeks. {{{{red}}}}"
        else:
            line += " That is close to target."
        out.append(line)
    elif c.a.get("food_units") != "kcal/day":
        f = c.a.get("_food") or {}
        why = {"ambiguous": "the product name matches several recipes (" + "; ".join(f.get("alternatives", [])) + ")",
               "no_key": "it is not in our food catalog and the web lookup is off",
               "not_found": "we could not find calorie data for it"}.get(f.get("status"), "no brand and product were given")
        out.append(f"You feed {c.a.get('food_quantity', '?')} {c.a.get('food_units', '')}, but {why}, so the amount fed is not scored.")
    f = c.a.get("_food") or {}
    if f.get("row"):
        r = f["row"]
        out.append(f"Calories used: {r.get('kcal_per_cup') or '-'} kcal/cup, {r.get('kcal_per_kg') or '-'} kcal/kg ([{r['verified']}]({r['source']}), {r['looked_up']}). Check them against your bag. {{{{red}}}}")
    return out


@rule("N02", "nutritional", "Daily nutrient minimums", "BCS known, adult, not pregnant or possibly pregnant", ["R19"])
def n02(c):
    return None  # rendered as a table by report.py (kept here so the rule appears in the logic document)


@rule("N08", "nutritional", "Food life stage", "Label life stage does not match the dog (adult food for a puppy, growth food for an adult, all-life-stages food without large-breed growth for a large or giant puppy)", ["R19"])
def n08(c):
    if not c.r.get("food_stage_mismatch"):
        return None
    return [f"The food is made for **{c.a.get('food_life_stage')}**, which does not match {c.name}'s life stage ({c.stage.lower()}). Ask your vet before switching, and change over gradually across 7-14 days. {{{{red}}}}"]


@rule("N03", "nutritional", "Food", "Always", ["R19", "R06"])
def n03(c):
    ds = mapping.diets(c.a) or ["Not Sure"]
    cb = c.a.get("complete_balanced")
    out = [f"Diet: **{', '.join(x if x != 'Other' else (c.a.get('diet_other') or 'Other') for x in ds)}**."]
    if "Prescription" in ds:
        rx = c.a.get("rx_diet_type")
        kind = f" ({rx.lower()})" if rx and rx not in ("Other", "Not sure") else ""
        out.append(f"On a prescription diet{kind}, follow your vet's feeding plan; this report does not set calories or supplements. Don't add other foods or treats without asking your vet.")
    if "Home Cooked" in ds:
        out.append("Home-cooked diets are often missing calcium or vitamins. Use a recipe from a board-certified veterinary nutritionist. {{red}}")
    if cb == "No":
        out.append("The food is not labeled complete and balanced. For a main diet, choose one that says it meets AAFCO profiles for your dog's life stage. {{red}}")
    elif cb in (None, "Not sure"):
        out.append("Check the bag or can for the words **complete and balanced** and the life stage it is made for.")
    return out


@rule("N04", "nutritional", "Treats", "Treats = More than five a day or Table food often", ["R02"])
def n04(c):
    if c.a.get("treats") not in mapping.TREATS_HIGH:
        return None
    return ["Treats and table food should be **under 10%** of daily calories. Swap some for green beans, carrot pieces or kibble from the daily portion."]


@rule("N05", "nutritional", "Weight", "Body condition score (BCS) 6 or more, or 3 or less; or unexplained weight loss at any score", ["R31", "R32", "R02"])
def n05(c):
    b, src = mapping.bcs(c.a)
    if c.preg:
        return None
    if mapping.losing_weight(c.a):
        return [f"You said {c.name} is losing weight. If you aren't trying to slim {c.him} down, have your vet check {c.him} before changing the food. This report sets no weight-loss target until then."]
    if not b or 4 <= b <= 5:
        return None
    score = f"Body condition: **{b} of 9, {mapping.BCS_LABELS[b]}** ({'scored by your vet' if src == 'vet' else 'owner-estimated until a vet confirms it'})."
    if b >= 6 and mapping.active_cancer(c.a):
        return [score, f"No weight-loss target is shown during cancer or its treatment. Ask your vet or oncologist what weight is right for {c.name}."]
    if b >= 6 and c.stage == "Puppy":
        return [score, f"{c.name} is still growing, so no overweight formula is used. Never put a growing puppy on a diet: ask your vet to check growth and adjust the feeding."]
    if b >= 6:
        w = mapping.weight_estimate(c.a, c.p)
        more = " or more" if b == 9 else ""
        out = [score, f"That is about **{w['percent']}%{more}** over ideal. {c.his.capitalize()} ideal weight is about **{round(w['ideal_lb'])} lb{' or less' if b == 9 else ''}**, so {c.he} carries about **{round(w['excess_lb'])} lb{more}** extra. These are estimates."]
        if b >= 8:
            out.append("Have your vet set the target weight and guide the weight loss.")
        if c.s.get("nutrition"):
            out.append("The calorie target is already a weight-loss target. Weigh every 2 weeks and aim to lose 1-2% of body weight a week; agree the plan with your vet.")
        return out + ["An overweight dog can still be losing muscle, so ask your vet to check muscle too."]
    return [score, f"Book a vet visit soon for a nutrition check, and to rule out illness before you raise the food."]


@rule("N06", "nutritional", "Appetite", "Appetite = Decreased or Increased", ["R01"])
def n06(c):
    ap = c.a.get("appetite")
    if ap not in ("Decreased", "Increased"):
        return None
    return [f"You marked appetite as **{ap.lower()}**. If this is new, call your vet within a few days, sooner if {c.he} also drinks more, vomits or loses weight. {{{{red}}}}"]


@rule("N07", "nutritional", "Body condition", "Body condition unknown, or the rib, waist and belly answers conflict", ["R32"])
def n07(c):
    b, src = mapping.bcs(c.a)
    if b or c.preg or (src == "unknown" and not c.a.get("body_condition") and not any(c.a.get(k) for k, _ in mapping.BCS_QUESTIONS)):
        return None
    why = "Your rib, waist and belly answers point to different scores. " if src == "conflict" else ""
    return [f"{why}Do the rib, waist and belly checks again, or ask your vet to give {c.name} a body condition score (1-9). Calorie targets need it, so they are not shown yet."]


@rule("N10", "nutritional", "Tiny puppies: meals and low blood sugar", "Puppy of a toy or very small breed", ["R27"])
def n10(c):
    if not (c.p.get("tiny") and c.stage == "Puppy"):
        return None
    return [f"Give {c.name} **3-4 small meals a day**, most of all under 4 months, of a complete and balanced puppy growth food. Avoid long gaps without food.",
            f"See a vet promptly if {c.he} refuses food. **Weakness, trembling or collapse is an emergency:** go to a vet now."]


@rule("N09", "nutritional", "Feeding while pregnant or nursing", "Female pregnant (or might be) or nursing", ["R01", "R28"])
def n09(c):
    out = []
    if "pregnant" in c.repros:
        out += ["Feed a complete and balanced diet suitable for pregnancy and nursing. Raise the amount gradually in late pregnancy.",
                "Offer smaller meals more often, and unlimited fresh water.", "Avoid calcium supplements unless your vet prescribes them."]
    if "nursing" in c.repros:
        out += [f"Feed a complete and balanced diet suitable for nursing. {c.name} needs much more energy, protein and water now, most of all at peak milk production.",
                f"Raise the amount to match the litter size and {c.his} body condition. Keep fresh water out at all times."]
    return out or None


# ------------------------------ ACTIVITY ------------------------------
@rule("A01", "activity", "Daily exercise", "Activity minutes known (given, or estimated from activity level)", ["R16"])
def a01(c):
    if "activity_min_per_day" not in c.r:
        return None
    t = c.s.get("activity_target_min")
    m = int(c.r["activity_min_per_day"])
    est = " (estimated from the activity level you chose)" if c.r.get("activity_minutes_estimated") else ""
    out = [f"{c.name} gets about **{m}** minutes a day{est}. Our draft target for {c.group_label} dogs is **{t}** minutes. {{{{red}}}}"]
    if m < t:
        out.append(f"Add about **{t - m}** minutes, split into two sessions. Build up over 2-3 weeks.")
    else:
        out.append("That meets the target. Keep it steady and mix walks with play.")
    return out


@rule("A02", "activity", "Ideas that suit the breed group", "Always", ["R16"])
def a02(c):
    ideas = {"Sporting": "fetch, swimming and scent games", "Herding": "training games, agility and long walks",
             "Working": "steady walks, pulling games and puzzle feeders", "Hound": "sniff walks and tracking games",
             "Terrier": "tug, digging boxes and short bursts of chase", "Toy": "short walks and indoor play",
             "Non-Sporting": "walks and short training sessions", "Designer": "fetch, walks and training games",
             "Mixed": "walks, fetch and sniff games"}
    return [f"Good options: {ideas.get(c.p['group'], ideas['Mixed'])}. Mental work (training, puzzle toys) counts too."]


@rule("A03", "activity", "Heat and breathing", "Breed brachycephalic = yes or mild", ["R01"])
def a03(c):
    if c.p["brachycephalic"] not in ("yes", "mild"):
        return None
    return ["Keep sessions short and avoid warm or humid weather; stop at heavy panting. {{red}}"]


@rule("A04", "activity", "Growing joints", "Puppy of large or giant size", ["R02"])
def a04(c):
    if c.stage != "Puppy" or c.p["size_class"] not in ("large", "giant"):
        return None
    return ["Large-breed puppies: avoid long forced runs and repeated jumping while growth plates are open; free play is fine. Ask your vet when to build up. {{red}}"]


@rule("A05", "activity", "Senior pace", "Life stage = Senior or Geriatric", ["R02"])
def a05(c):
    if c.stage not in ("Senior", "Geriatric"):
        return None
    return ["Older dogs do better with shorter, more frequent walks. Tell your vet about stiffness, slowing down or reluctance to climb stairs. {{red}}"]


@rule("A06", "activity", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["R01", "R28"])
def a06(c):
    out = []
    if "pregnant" in c.repros:
        out.append(f"Gentle exercise is good for {c.name}, as long as {c.he} is comfortable with it. Let {c.him} set the pace.")
    if "nursing" in c.repros:
        out.append(f"While {c.name} is nursing, keep outings short and close to the puppies.")
    if out:
        out.append(f"Activity is not scored now, because it is expected to drop. It is scored again after the puppies are weaned.")
    if "heat" in c.repros:
        out.append(f"{c.name} is in heat. Keep {c.his} normal exercise, but walk {c.him} on a leash, avoid dog parks and daycare, and keep {c.him} away from intact males for the whole heat, even after bleeding stops.")
    return out or None


# ------------------------------ BEHAVIORAL ------------------------------
@rule("B01", "behavioral", "Time alone", "Hours alone more than 8", ["R04"])
def b01(c):
    if c.r.get("hours_alone", 0) <= 8:
        return None
    return [f"{c.name} is alone about {int(c.r['hours_alone'])} hours a day. A midday walk, dog walker or daycare a few days a week helps. {{{{red}}}}"]


@rule("B02", "behavioral", "Stress when alone", "Alone behaviors include Chews/destroys things, Howls/drools/scratches doors or Barks a lot", ["R08"])
def b02(c):
    beh = c.a.get("alone_behaviors") or []
    if not _any(beh, "Chews/destroys things", "Howls/drools/scratches doors", "Barks a lot"):
        return None
    out = ["Give a walk and a food puzzle before you leave, and keep departures calm and short."]
    if "Howls/drools/scratches doors" in beh:
        out.append("Howling, drooling or scratching at doors can be **separation anxiety**. Talk to your vet; some dogs need a behavior plan or medicine from the vet. {{red}}")
    return out


@rule("B03", "behavioral", "Fear or aggression", "Alone behaviors include Fear or aggression", ["R08"])
def b03(c):
    if not _any(c.a.get("alone_behaviors"), "Fear or aggression"):
        return None
    return ["Fear or aggression needs professional help: start with your vet to rule out pain, then a veterinary behaviorist or certified trainer. **Never use punishment**, which makes fear worse. {{red}}"]


@rule("B04", "behavioral", "Training", "Training = None or Some", ["R08"])
def b04(c):
    if c.a.get("training_level") not in ("None", "Some"):
        return None
    return ["Use **reward-based training** in 5-minute sessions: sit, come, stay and loose-leash walking. A group class helps with focus around other dogs."]


@rule("B05", "behavioral", "Crate training", "Crate trained = No", ["R08"])
def b05(c):
    if c.a.get("crate_trained") != "No":
        return None
    return ["A crate can be a safe den for travel, vet stays and recovery. Introduce it slowly with treats and never use it as punishment."]


@rule("B06", "behavioral", "New home", "Lifestyle includes Shelter/rescue origin", ["R05"])
def b06(c):
    if not _any(c.a.get("lifestyle"), "Shelter/rescue origin"):
        return None
    return [f"Rescue dogs often need weeks to settle. Keep a steady routine, and share {c.his} shelter medical records with your vet. {{{{red}}}}"]


@rule("B07", "behavioral", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["R01", "R28"])
def b07(c):
    out = []
    if "pregnant" in c.repros:
        out.append(f"Prepare a quiet, clean and comfortable whelping area, so {c.name} can get used to it before the birth.")
    if "nursing" in c.repros:
        out.append(f"Give {c.name} and the puppies a clean, warm and dry place to rest. If {c.he} rejects or ignores the puppies, see your vet today (in-person or tele-advisory).")
    if "heat" in c.repros:
        out.append(f"In heat, restlessness, clinginess, irritability or mounting are normal. After heat, some dogs nest, mother their toys or make a little milk (false pregnancy). Don't express the milk.")
    return out or None


# ------------------------------ HYGIENE ------------------------------
@rule("H01", "hygiene", "Teeth", "Always", ["R09", "R02"])
def h01(c):
    dr = [x for x in (c.a.get("dental_routine") or []) if x != "None"]
    out = ["**Daily tooth brushing** is the most effective home dental care. Chews and water additives help; look for the VOHC seal."]
    out.append(f"Current routine: {', '.join(dr) if dr else 'none'}.")
    return out


@rule("H02", "hygiene", "Dental check", "Dental Health = Significant Buildup, Damaged, Bleeding Gums or Inflamed Gums", ["R02"])
def h02(c):
    d = c.a.get("dental_health")
    if d not in ("Significant Buildup", "Damaged", "Bleeding Gums", "Inflamed Gums"):
        return None
    when = "within a week" if d in ("Bleeding Gums", "Damaged") else "at the next visit"
    return [f"You noted **{d.lower()}**. Book a dental check {when}; a cleaning under anesthesia may be needed. {{{{red}}}}"]


@rule("H03", "hygiene", "Coat", "Coat brushing below the coat-type target", ["R16"])
def h03(c):
    if "brushes_per_week" not in c.r:
        return None
    tgt, n = c.r["brushing_target_per_week"], int(c.r["brushes_per_week"])
    if n >= tgt:
        return [f"Coat brushing {n}x a week meets the target for a {(c.a.get('coat_type') or 'this').lower()} coat."]
    return [f"Brush {c.name}'s coat **{tgt}x a week** (now {n}x) to prevent mats and spread skin oils. {{{{red}}}}"]


@rule("H04", "hygiene", "Skin", "Coat & Skin includes Dry Skin, Excessive Shedding, Itching / Scratching or Redness or Irritation", ["R01"])
def h04(c):
    cs = [x for x in (c.a.get("coat_skin") or []) if x in ("Dry Skin", "Excessive Shedding", "Itching / Scratching", "Redness or Irritation")]
    if not cs:
        return None
    out = [f"You noted: {', '.join(cs).lower()}."]
    if _any(cs, "Itching / Scratching", "Redness or Irritation"):
        out.append("Itching and red skin are often allergies or parasites. See your vet if it lasts more than a week or breaks the skin. {{red}}")
    else:
        out.append("Regular brushing and a complete diet usually help; mention it at the next visit.")
    return out


@rule("H05", "hygiene", "Nails", "Nails = Overdue/unsure", ["R16"])
def h05(c):
    if c.a.get("nails") != "Overdue/unsure":
        return None
    return ["Trim nails every 3-4 weeks, or when you hear them click on the floor. A groomer or vet nurse can show you how."]


@rule("H06", "hygiene", "Ears", "Floppy ears, or Ears includes Bad Odor, Redness / Irritation, Ear Discharge, Head shaking or Head tilt", ["R01"])
def h06(c):
    issues = [x for x in (c.a.get("ears") or []) if x in ("Bad Odor", "Redness / Irritation", "Ear Discharge", "Head shaking")]
    out = []
    if "Head tilt or poor balance" in (c.a.get("ears") or []):
        out.append(f"A head tilt or poor balance needs a vet **today (in-person or tele-advisory)**. Until then, keep {c.name} somewhere low and safe. {{{{red}}}}")
    if issues:
        out.append(f"You noted {', '.join(issues).lower()}. That can be an ear infection: see your vet within a few days, and don't clean deep into the canal. {{{{red}}}}")
    if c.a.get("ear_shape") == "Floppy":
        out.append("Floppy ears trap moisture. Check and sniff them weekly and dry them after swimming.")
    return out or None


@rule("H07", "hygiene", "Eyes", "Eyes includes any sign other than Healthy", ["R01"])
def h07(c):
    e = [x for x in (c.a.get("eyes") or []) if x not in ("Healthy / Clean", "Not Applicable/Unknown")]
    if not e:
        return None
    if any(x in e for x in ("Redness", "Squinting", "Cloudy")):
        return [f"You noted {', '.join(e).lower()}. **See a vet today (in-person or tele-advisory)**; a sore eye can get worse fast. {{{{red}}}}"]
    if any(x in e for x in ("Discharge", "Swelling", "Vision Concerns")):
        return [f"You noted {', '.join(e).lower()}. **Book a vet visit soon.** Meanwhile, gently wipe the eye with a clean, damp cloth. {{{{red}}}}"]
    return [f"You noted {', '.join(e).lower()}. Wipe the area daily with a damp cloth and mention it at the next checkup."]


@rule("H08", "hygiene", "Hygiene during heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["R01", "R28"])
def h08(c):
    out = []
    if "pregnant" in c.repros:
        out.append("Keep the whelping area clean and comfortable, and ask your vet before using any flea, tick or deworming product.")
    if "nursing" in c.repros:
        out.append(f"Keep bedding clean, warm and dry. Check {c.his} teats every day for redness, swelling or pain.")
    if "heat" in c.repros:
        out.append("Use diapers for hygiene, not to prevent pregnancy. Change them often and keep the area clean and dry.")
    return out or None
