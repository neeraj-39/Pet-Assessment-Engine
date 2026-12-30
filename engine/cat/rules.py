"""Cat recommendation rules. Same structure as engine/dog/rules.py (dog), with its own list, ids and sources.

Each rule: id, area, title, when (plain-English condition, shown in the logic document), fn(c) -> list of paragraphs or None,
sources (cat Reference Library ids, C01 onwards). Cat rule ids start with C (CM = medical, CN = nutritional, CA = activity,
CB = behavioral, CH = hygiene) so they can never be confused with the dog rule ids.
Every rule is DRAFT until the clinical team validates its condition, wording and source.
{{red}} in text = pending vet-panel review (shown as a red dot in the report); {{blue}} = pending legal review.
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


def _cap(s):
    return s[:1].upper() + s[1:] if s else s


def _indoor(a):
    return a.get("living") == "Indoors only" or "Indoor only" in (a.get("lifestyle") or []) or (not a.get("living") and "Goes outside" not in (a.get("lifestyle") or []))


# ------------------------------ MEDICAL ------------------------------
@rule("CM01", "medical", "Core vaccines", "Always", ["C01"])
def cm01(c):
    out = [f"Keep {c.name}'s **core vaccines** current: **FVRCP** (feline herpesvirus, calicivirus and panleukopenia) and **rabies** (required by law in many states). "
           "FeLV (feline leukemia) is also core for every kitten and every cat under 1 year."]
    if c.stage == "Kitten":
        out.append("Kittens need a series: FVRCP every 3-4 weeks from 6-8 weeks until at least 16 weeks old, rabies from 12 weeks (timing set by your state), and 2 FeLV doses 3-4 weeks apart. Your vet sets the dates. {{red}}")
    late = [n for k, n in (("vac_fvrcp", "FVRCP"), ("vac_rabies", "rabies")) if c.a.get(k) in ("Overdue", "Not sure")]
    if c.stage == "Kitten" and c.a.get("vac_felv") in ("Overdue", "Not sure", "Not given"):
        late.append("FeLV")
    if late:
        out.append(f"**{_cap(', '.join(late))}** {'is' if len(late) == 1 else 'are'} overdue or not confirmed. Check {c.his} records and book a visit to catch up. {{{{red}}}}")
    elif c.a.get("vac_fvrcp"):
        out.append(f"{c.name}'s core vaccines are up to date. Adult cats usually need FVRCP every 3 years; rabies every 1 or 3 years, depending on the vaccine and your local law. {{{{red}}}}")
    if _indoor(c.a):
        out.append("Indoor-only cats still need rabies protection: bats get into homes, and cats slip out of doors.")
    return out


@rule("CM02", "medical", "Lifestyle vaccines", "Always (wording depends on indoor or outdoor life, other cats and boarding)", ["C01"])
def cm02(c):
    lf = c.a.get("lifestyle") or []
    outdoors = _any(lf, "Goes outside", "Lives with other cats", "Harness or catio time") or not _indoor(c.a)
    out = []
    if outdoors:
        out.append(f"{c.name} goes outdoors or lives with other cats: ask your vet about the **FeLV vaccine**, after a negative FeLV test.")
    else:
        out.append(f"Indoor-only cats like {c.name} usually need only the core vaccines.")
        out.append("Going outdoors, living with a cat that goes out, or a new cat joining the home: ask your vet about the **FeLV vaccine**, after a negative FeLV test.")
    out.append("Boarding, shows or a crowded multi-cat home: **Bordetella** and **Chlamydia felis** vaccines exist, but they're used only for cats at real risk.")
    out.append(f"There's no FIV vaccine sold in the US. Keeping cats indoors and {c.fixed} (less fighting) is the best protection. {{{{red}}}}")
    return out


@rule("CM03", "medical", "Heartworm", "Heartworm prevention = Yes and 0 months missed", ["C04"])
def cm03(c):
    if c.a.get("heartworm") != "Yes" or c.r.get("heartworm_months_missed", 0):
        return None
    return [f"{c.name} has not missed a dose. Set a monthly reminder so it stays that way. Cats need prevention **12 months a year**."]


@rule("CM04", "medical", "Heartworm", "Heartworm prevention = Yes and 1 or more months missed", ["C04"])
def cm04(c):
    n = c.r.get("heartworm_months_missed", 0)
    if c.a.get("heartworm") != "Yes" or not n:
        return None
    return [f"{c.name} missed **{n}** of the last 12 months. **Ask your vet before restarting**: cats are tested with both an antigen and an antibody test, and your vet may want a test first. {{{{red}}}}"]


@rule("CM05", "medical", "Heartworm", "Heartworm prevention = No", ["C04"])
def cm05(c):
    if c.a.get("heartworm") != "No":
        return None
    return [f"{c.name} isn't on prevention. Ask your vet to start a monthly product made for cats; many also cover fleas, ear mites and intestinal worms. Cats need both an antigen and an antibody test, so ask whether to test first. {{{{red}}}}"]


@rule("CM06", "medical", "Flea protection", "Flea prevention = Yes and no fleas seen", ["C05"])
def cm06(c):
    if c.a.get("flea_tick") != "Yes" or _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        return None
    return [f"Keep {c.name} protected **all year**. Fleas cause itching, tapeworms and, in kittens, anemia."]


@rule("CM07", "medical", "Flea protection", "Flea prevention = No, or Coat & Skin includes Fleas / Parasites", ["C05"])
def cm07(c):
    if c.a.get("flea_tick") != "No" and not _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        return None
    out = []
    if _any(c.a.get("coat_skin"), "Fleas / Parasites"):
        out.append(f"You noticed fleas or parasites on {c.name}. Treat every pet in the home and wash bedding; ask your vet which cat product fits. **Never use a dog product.**")
    if c.a.get("flea_tick") == "No":
        out.append(f"{c.name} is not on flea prevention. Most vets recommend it **all year**, even for indoor cats. Ask your vet which product made for cats suits {c.him}. {{{{red}}}}")
    return out


@rule("CM08", "medical", "Joints", "Always (arthritis is common in cats); extra lines for breeds with a joint risk", ["C18", "C02"])
def cm08(c):
    out = ["Arthritis is common in cats and easy to miss, because cats hide pain. In one study, 61% of cats aged 6 or older had arthritis in at least one joint; about 90% of cats over 12 show joint changes on x-rays. {{red}}"]
    if c.p["joint_risk"]:
        jc = mapping.joint_conditions(c.p["key_predispositions"])
        out.append(f"{c.breed_plural} are prone to {mapping.join_words(jc)}, so joint care starts now.")
    out.append(f"**Keeping {c.name} lean protects {c.his} joints more than any supplement does.** Omega-3 fish oil (EPA + DHA) has the best evidence for joint comfort. Ask your vet whether it suits {c.him} and how much to give, and use a product made for cats. {{{{red}}}}")
    out.append("If you use any supplement, choose products with an NASC quality seal, and ask your vet for the dose; Spencera won't set it.")
    if c.p["joint_risk"] and c.a.get("joint_plan") != "Yes":
        out.append(f"Ask your vet for a joint plan at the next visit: target weight, play type and when to check {c.his} {mapping.joints_to_check(c.p['key_predispositions'])}.")
    out.append(f"**Watch for:** hesitating before jumping, jumping up in stages, a scruffy or matted lower back ({c.he} can't reach to groom), or peeing just outside the box.")
    out.append("**Never give human pain medicine.** A single regular-strength acetaminophen (Tylenol) tablet can kill a cat, and ibuprofen and naproxen cause kidney failure.")
    return out


@rule("CM09", "medical", "Breed watch list", "Always (from the breed table)", ["C12", "C06"])
def cm09(c):
    preds = c.p["key_predispositions"]
    if c.p["group"] == "Domestic":
        lead = (f"{c.breed_plural} are mixed-breed cats, so there's no single breed risk list. " if not c.mixed else "Mixed-breed cats have no single breed risk list. ")
        low = preds[:1].lower() + preds[1:]
        first = f"{lead}Problems seen most often in adult indoor cats: {low}."
    else:
        first = f"Conditions seen more often in {c.breed_plural}: {preds}."
    return [first, f"Screening to discuss with your vet: {c.p['recommended_screening']}. {{{{red}}}}"]


@rule("CM10", "medical", "Flat face (brachycephalic)", "Breed brachycephalic = yes", ["C06"])
def cm10(c):
    if c.p["brachycephalic"] != "yes":
        return None
    return [f"Flat-faced cats can struggle to breathe in heat, and their tear ducts and teeth are crowded. Keep {c.name} cool, wipe the face folds daily, and tell your vet about snoring, noisy or open-mouth breathing, or watery eyes. {{{{red}}}}"]


@rule("CM11", "medical", "Wellness exams", "Last wellness exam over 12 months ago (over 6 months for senior cats)", ["C02"])
def cm11(c):
    m = c.r.get("months_since_wellness_exam")
    limit = 6 if c.stage == "Senior" else 12
    if m is None or m <= limit:
        return None
    every = "every 6 months" if limit == 6 else "once a year"
    return [f"{c.name}'s last exam was {m} months ago, so book one now. AAHA/AAFP advise a check-up {every} at {c.his} life stage ({c.stage.lower()}). {{{{red}}}}"]


@rule("CM12", "medical", "Conditions and medicines on file", "Any condition, allergy, medication or supplement entered", [])
def cm12(c):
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


@rule("CM13", "medical", "Spay or neuter", "Spay / Neuter = Not Spayed / Neutered and not pregnant", ["C09"])
def cm13(c):
    if c.a.get("spay_neuter") != "Not Spayed / Neutered" or c.preg:
        return None
    return [f"{c.name} is not {c.fixed}. Veterinary groups advise {c.fixing} pet cats by 5 months of age, so book it with your vet now. {{{{red}}}}"]


@rule("CM14", "medical", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing, or in heat in the last two months (asked on the first screen)", ["C26", "C28"])
def cm14(c):
    out = []
    if not c.repros and c.a.get("recent_heat") == "Yes" and c.a.get("sex") == "Female" and c.a.get("spay_neuter") != "Spayed / Neutered":
        return [f"{c.name} was in heat in the last two months. This is when a serious womb infection (**pyometra**) can develop, sometimes with no discharge you can see.",
                "**See a vet today (in-person or tele-advisory)** for vomiting, a lot of thirst, a reduced appetite or discharge. **Go to a vet now** for discharge with illness, a swollen belly, severe weakness or collapse."]
    if "pregnant" in c.repros:
        out += [f"Confirm the pregnancy with your vet, and ask before giving {c.name} any medicine, vaccine, flea product or dewormer. Pregnancy lasts about 9 weeks. Keep {c.him} indoors. {{{{red}}}}",
                f"This report leaves out calorie targets and weight-loss advice, and does not score activity or body condition while {c.he} is pregnant."]
    if "nursing" in c.repros:
        out += [f"Nursing takes a lot more energy, protein and water. This report leaves out calorie targets and does not score activity or body condition while {c.he} is nursing."]
    if "heat" in c.repros:
        out += [f"{c.name} is in heat (calling). In the breeding season heat can come back every 2-3 weeks until {c.he} is spayed or mated. A cat in heat can become pregnant within days, so keep {c.him} indoors. {{{{red}}}}"]
    return out + ["The care steps, and the signs that need a vet, are in the section below."] if out else None


@rule("CM15", "medical", "Retrovirus and heartworm screen: FeLV, FIV and heartworm",
      "Always; worded as a priority when FeLV/FIV status is unknown, heartworm prevention was missed or not given, the cat goes outside or lives with other cats, or the cat is a kitten", ["C11", "C03", "C04"])
def cm15(c):
    why = []
    if c.a.get("retrovirus_status") == "Never tested or not sure":
        why.append(f"{c.his} FeLV/FIV status isn't known")
    if c.a.get("heartworm") == "No":
        why.append(f"{c.he} isn't on heartworm prevention yet, so ask whether to test before starting")
    elif c.r.get("heartworm_months_missed"):
        why.append("heartworm prevention was missed, so ask whether to test before restarting")
    if _any(c.a.get("lifestyle"), "Goes outside", "Lives with other cats") or c.a.get("living") in ("Indoors and outdoors", "Mostly outdoors"):
        why.append(f"{c.he} goes outside or lives with other cats")
    if c.stage == "Kitten":
        why.append("every kitten should be tested at the first vet visit")
    out = ["Ask your vet about the **IDEXX SNAP Feline Triple Test** or an equivalent. One small blood sample checks for feline leukemia virus (FeLV), feline immunodeficiency virus (FIV) and heartworm. {{red}} {{blue}}",
           "The AAFP advises testing every cat for FeLV and FIV when they join a home, when their status is unknown, after a possible exposure (a fight, a new cat), when they're sick, and before a first FeLV vaccine."]
    if why:
        out.append(f"This is a priority for {c.name}: {'; '.join(why)}.")
    out.append("A positive result needs your vet's follow-up and often a confirming test; it does not by itself mean your cat is sick. Many FIV-positive cats live long, normal lives.")
    return out


@rule("CM16", "medical", "Deworming", "Dewormed = No or Not sure", ["C05"])
def cm16(c):
    if c.a.get("dewormed") not in ("No", "Not sure"):
        return None
    said = "has not been dewormed in the last 12 months" if c.a["dewormed"] == "No" else "may not have been dewormed in the last 12 months"
    return [f"You said {c.name} {said}. Ask your vet about a stool test and deworming at the next visit. Even indoor cats can get worms, from fleas or from catching mice and insects. Don't use a dog dewormer. {{{{red}}}}"]


# ------------------------------ NUTRITIONAL ------------------------------
def _food_name(c, brand, product):
    return " ".join(x for x in (c.a.get(brand), c.a.get(product)) if x)


def _qty(q, u):
    if q in (None, ""):
        return "?"
    q = float(q)
    q = int(q) if q == int(q) else q
    return {"cups/day": f"{_frac(q)} cup{'s' if q > 1 else ''}", "cans/day": f"{q} can{'s' if q > 1 else ''}", "grams/day": f"{q} g", "ounces/day": f"{q} oz", "kcal/day": f"{q} kcal"}.get(u, f"{q} {u}")


def _frac(q):
    whole = int(q)
    f = {0.25: "¼", 0.5: "½", 0.75: "¾"}.get(round(q - whole, 2))
    if f:
        return f"{whole}{f}" if whole else f
    return f"{q:g}"


@rule("CN01", "nutritional", "Daily calories", "BCS known and not pregnant or possibly pregnant", ["C06", "C02"])
def cn01(c):
    n = c.s.get("nutrition")
    if not n or c.preg:
        return None
    ideal = (f"{_cap(c.his)} estimated ideal weight is about **{n['ideal_weight_lb']}** lb. We feed for the ideal weight." if n["ideal_weight_estimated"] else "The target is set on that weight.")
    out = [f"{c.name} weighs **{c.weight}** lb. {ideal}" if n["ideal_weight_estimated"] else f"{c.name} weighs **{c.weight}** lb. {ideal}",
           f"Total: **{n['total_kcal']:,}** kcal/day ({n['kcal_factor']} x resting energy of {n['rer_kcal']:,} kcal, {n['kcal_basis']}). Meals: **{n['meal_kcal']:,}** kcal. Treats: up to **{n['treat_kcal']:,}** kcal (10%).",
           f"Water: about **{n['water_floz']:g}** fl oz/day from all sources, including the water in wet food. Keep fresh water out at all times."]
    if c.stage == "Kitten":
        out.append("Kittens grow fast: weigh weekly and adjust with your vet. {{red}}")
    if n.get("kcal_fed"):
        d = n["kcal_fed_diff_pct"]
        foods = []
        method = c.a.get("feeding_method") or ""
        for b, p_, q, u, k in (("food_brand", "food_product", "food_quantity", "food_units", 1), ("food2_brand", "food2_product", "food2_quantity", "food2_units", 2)):
            if k == 2 and c.a.get("second_food") != "Yes":
                continue
            nm = _food_name(c, b, p_) or "the food"
            tail = " (dry, left out all day)" if k == 1 and method.startswith("Dry food left out") else ""
            foods.append(f"{_qty(c.a.get(q), c.a.get(u))} of {nm}{tail}")
        line = f"You feed about {' plus '.join(foods)}: about **{n['kcal_fed']:,}** kcal a day, {abs(d)}% {'above' if d > 0 else 'below'} the meal target."
        if abs(d) > 15 and d > 0 and (c.r.get("bcs") or 5) >= 6:
            line += f" That's the most likely reason for {c.his} extra weight."
        if abs(d) > 15 and d > 0:
            line += f" Cut back gradually toward about {n['meal_kcal']:,} kcal and recheck weight in 2-4 weeks. {{{{red}}}}"
        elif abs(d) > 15:
            line += f" Increase gradually toward about {n['meal_kcal']:,} kcal and recheck weight in 2-4 weeks. {{{{red}}}}"
        else:
            line += " That is close to target."
        out.append(line)
    elif c.a.get("food_units") != "kcal/day":
        f = c.a.get("_food") or {}
        why = {"ambiguous": "the product name matches several recipes (" + "; ".join(f.get("alternatives", [])) + ")",
               "no_key": "it is not in our food catalog and the web lookup is off",
               "not_found": "we could not find calorie data for it"}.get(f.get("status"), "no brand and product were given")
        out.append(f"You feed {_qty(c.a.get('food_quantity'), c.a.get('food_units'))}, but {why}, so the amount fed is not scored.")
    used = []
    for key in ("_food", "_food2"):
        f = c.a.get(key) or {}
        if f.get("row"):
            r = f["row"]
            bits = []
            if r.get("kcal_per_cup"): bits.append(f"{float(r['kcal_per_cup']):g} kcal/cup")
            if r.get("kcal_per_kg"): bits.append(f"{float(r['kcal_per_kg']):,.0f} kcal/kg")
            if r.get("kcal_per_can"): bits.append(f"{float(r['kcal_per_can']):g} kcal per can")
            used.append(f"{r['brand']} {', '.join(bits)} ([{r['verified']}]({r['source']}), {r['looked_up']})")
    if used:
        out.append("Calories used: " + "; ".join(used) + ". Check them against your bag or can. {{red}}")
    return out


@rule("CN02", "nutritional", "Daily nutrient minimums", "BCS known, adult or kitten on a complete food, not pregnant or possibly pregnant", ["C07"])
def cn02(c):
    return None  # rendered as a table by scorecard.py (kept here so the rule appears in the logic document)


@rule("CN03", "nutritional", "Food life stage", "Label life stage does not match the cat (adult food for a kitten, growth food for an adult)", ["C07"])
def cn03(c):
    if not c.r.get("food_stage_mismatch"):
        return None
    return [f"The food is made for **{c.a.get('food_life_stage')}**, which does not match {c.name}'s life stage ({c.stage.lower()}). Ask your vet before switching, and change over gradually across 7-10 days. {{{{red}}}}"]


@rule("CN04", "nutritional", "Food", "Always", ["C07", "C13"])
def cn04(c):
    ds = mapping.diets(c.a) or ["Not Sure"]
    cb = c.a.get("complete_balanced")
    out = [f"Diet: **{', '.join(x if x != 'Other' else (c.a.get('diet_other') or 'Other') for x in ds)}**.",
           "Cats are obligate carnivores. They must get taurine, arachidonic acid and ready-made vitamin A from animal-based food, so **never feed dog food or a vegan diet**."]
    if "Prescription" in ds:
        rx = c.a.get("rx_diet_type")
        kind = f" ({rx.lower()})" if rx and rx not in ("Other", "Not sure") else ""
        out.append(f"On a prescription diet{kind}, follow your vet's feeding plan; this report does not set calories or supplements. Don't add other foods or treats without asking your vet.")
    if "Home Cooked" in ds:
        out.append("Home-cooked diets are often missing taurine, calcium or vitamins, and cats are less forgiving than dogs. Use a recipe from a board-certified veterinary nutritionist. {{red}}")
    if any(x in ds for x in ("Raw", "Freeze-dried raw")):
        out.append("Raw food can carry Salmonella, Listeria and E. coli, and raw pet foods have been linked to H5N1 bird flu deaths in cats since 2024. The AVMA discourages it. {{red}}")
    if cb == "No":
        out.append("The food is not labeled complete and balanced. For a main diet, choose one that says it meets AAFCO profiles for your cat's life stage. {{red}}")
    elif cb in (None, "Not sure"):
        out.append("Check the bag or can for the words **complete and balanced** and the life stage it is made for.")
    return out


@rule("CN05", "nutritional", "Treats", "Treats = More than five a day or Table food often", ["C02"])
def cn05(c):
    if c.a.get("treats") not in mapping.TREATS_HIGH:
        return None
    return ["Treats and table food should be **under 10%** of daily calories. Swap some for tiny pieces of plain cooked meat or part of the daily meal in a puzzle feeder."]


@rule("CN06", "nutritional", "Weight", "Body condition score (BCS) 6 or more, or 3 or less; or unexplained weight loss at any score", ["C24", "C25", "C40", "C41", "C43"])
def cn06(c):
    b, src = mapping.bcs(c.a)
    if c.preg or mapping.not_eating_today(c.a):
        return None
    if mapping.losing_weight(c.a):
        return [f"You said {c.name} is losing weight. If you aren't trying to slim {c.him} down, have your vet check {c.him} before changing the food. In cats it can be an early sign of thyroid, kidney or dental disease or diabetes. This report sets no weight-loss target until then. {{{{red}}}}"]
    if not b or 4 <= b <= 5:
        return None
    score = f"Body condition: **{b} of 9, {mapping.BCS_LABELS[b]}** ({'scored by your vet' if src == 'vet' else 'owner-estimated until a vet confirms it'})."
    if b >= 6 and c.stage == "Kitten":
        return [score, f"{c.name} is still growing, so no overweight formula is used. Never put a growing kitten on a diet: ask your vet to check growth and adjust the feeding."]
    if b >= 6:
        w = mapping.weight_estimate(c.a, c.p)
        more = " or more" if b == 9 else ""
        oz = round((c.p.get("weight_lb", 10) * 16))
        lo, hi = max(1, round(oz * 0.005)), max(1, round(oz * 0.02))
        out = [score, f"That is about **{w['percent']}%{more}** over ideal. {_cap(c.his)} ideal weight is about **{w['ideal_lb']:g} lb{' or less' if b == 9 else ''}**, so {c.he} carries about **{w['excess_lb']:g} lb{more}** extra. These are estimates."]
        if b == 6 and c.stage == "Senior":
            out.append("In some older cats a 6 can be fine. That is your vet's decision.")
        if b >= 8:
            out.append("Have your vet set the target weight and guide the weight loss.")
        if c.s.get("nutrition"):
            out.append(f"The calorie target is already a weight-loss target. Aim for slow loss: about 0.5-2% of body weight a week (roughly {lo}-{hi} oz a week for {c.name}), and agree the plan with your vet first. {{{{red}}}}")
        return out + [f"**Never put a cat on a crash diet or let {c.him} go without food.** A cat that eats little or nothing for 2-3 days, especially an overweight cat, can develop fatty liver disease (hepatic lipidosis), which is life-threatening. Call your vet if {c.name} stops eating for more than a day.",
               f"Switch from an always-full bowl to measured meals: 2-4 small meals a day, a timed feeder, or part of {c.his} food in a puzzle feeder.",
               f"Weigh every 2-4 weeks: weigh yourself holding {c.him}, then subtract your own weight, or use a baby or pet scale.",
               "An overweight cat can still be losing muscle, so ask your vet to check muscle too."]
    return [score, "Book a vet visit soon for a nutrition check, and to rule out illness (such as an overactive thyroid, dental or kidney disease) before you raise the food. {{red}}"]


@rule("CN07", "nutritional", "Appetite", "Appetite = Decreased or Increased", ["C06"])
def cn07(c):
    ap = c.a.get("appetite")
    if ap not in ("Decreased", "Increased") or mapping.not_eating_today(c.a):
        return None
    if ap == "Decreased":
        return [f"You marked appetite as **decreased**. A cat that eats little can get ill quickly: call your vet within a day or two, sooner if {c.he} also hides, vomits or loses weight. {{{{red}}}}"]
    return [f"You marked appetite as **increased**. If this is new, call your vet within a few days, sooner if {c.he} also drinks more, vomits or loses weight: an overactive thyroid and diabetes can both do this. {{{{red}}}}"]


@rule("CN08", "nutritional", "Body condition", "Body condition unknown, or the rib, waist and belly answers conflict", ["C25"])
def cn08(c):
    b, src = mapping.bcs(c.a)
    if b or c.preg or mapping.not_eating_today(c.a) or (src == "unknown" and not c.a.get("body_condition") and not any(c.a.get(k) for k, _ in mapping.BCS_QUESTIONS)):
        return None
    why = "Your rib, waist and belly answers point to different scores. " if src == "conflict" else ""
    return [f"{why}Do the rib, waist and belly checks again, or ask your vet to give {c.name} a body condition score (1-9). Calorie targets need it, so they are not shown yet."]


@rule("CN09", "nutritional", "Feeding while pregnant or nursing", "Female pregnant (or might be) or nursing", ["C26", "C28"])
def cn09(c):
    out = []
    if "pregnant" in c.repros:
        out += [f"Feed a complete and balanced diet suitable for pregnancy and nursing; vets usually suggest a kitten food. Raise the amount gradually in late pregnancy, by about a quarter in the last 3 weeks. {{{{red}}}}",
                "Offer smaller meals more often, and unlimited fresh water.", "Avoid calcium supplements unless your vet prescribes them."]
    if "nursing" in c.repros:
        out += [f"Feed a complete kitten or all-life-stages food. {c.name} may need 2 to 3 times {c.his} usual amount, most of all at peak milk production. {{{{red}}}}",
                f"Raise the amount to match the litter size and {c.his} body condition. Keep fresh water out at all times."]
    return out or None


# ------------------------------ ACTIVITY ------------------------------
@rule("CA01", "activity", "Daily play", "Play minutes known (given, or estimated from activity level)", ["C20", "C02"])
def ca01(c):
    if "activity_min_per_day" not in c.r:
        return None
    t = c.s.get("activity_target_min")
    m = int(c.r["activity_min_per_day"])
    est = " (estimated from the activity level you chose)" if c.r.get("activity_minutes_estimated") else ""
    out = ["Adult cats do best with 2-3 play sessions of 10-15 minutes a day (about 30 minutes in total), plus things to climb and watch in between. {{red}}"]
    if m < t:
        out.append(f"{c.name} gets about **{m}** minutes a day{est}. Add about **{t - m}** minutes, building up over 2-3 weeks.")
    else:
        out.append(f"{c.name} gets about **{m}** minutes a day{est}. That meets the target. Keep it steady and mix wand play with puzzle feeders.")
    return out


@rule("CA02", "activity", "Ways to play", "Always", ["C20"])
def ca02(c):
    return None  # built in scorecard.py from the cat play ideas


@rule("CA03", "activity", "Heat and breathing", "Breed brachycephalic = yes", ["C06"])
def ca03(c):
    if c.p["brachycephalic"] != "yes":
        return None
    return ["Keep sessions short and gentle; stop at open-mouth breathing or heavy panting, which is never normal in a cat. {{red}}"]


@rule("CA04", "activity", "Growing kitten", "Life stage = Kitten", ["C02"])
def ca04(c):
    if c.stage != "Kitten":
        return None
    return ["Kittens need lots of short play and climbing. Use wand toys rather than hands and feet, so they learn gentle play. {{red}}"]


@rule("CA05", "activity", "Senior pace", "Life stage = Senior", ["C02"])
def ca05(c):
    if c.stage != "Senior":
        return None
    return ["Older cats do better with gentle floor-level play and easy access to favorite spots. Tell your vet about stiffness, slowing down or reluctance to jump. {{red}}"]


@rule("CA06", "activity", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["C26", "C28"])
def ca06(c):
    out = []
    if "pregnant" in c.repros:
        out.append(f"Gentle play is good for {c.name}, as long as {c.he} is comfortable with it. Let {c.him} set the pace, and keep {c.him} indoors.")
    if "nursing" in c.repros:
        out.append(f"While {c.name} is nursing, {c.he} will want to stay close to the kittens. Short, gentle play only if {c.he} wants it.")
    if out:
        out.append("Activity is not scored now, because it is expected to drop. It is scored again after the kittens are weaned.")
    if "heat" in c.repros:
        out.append(f"{c.name} is in heat. Keep {c.his} normal play, but indoors only: secure doors and windows, and keep {c.him} away from intact males for the whole heat.")
    return out or None


# ------------------------------ BEHAVIORAL ------------------------------
@rule("CB01", "behavioral", "Litter boxes", "Litter boxes fewer than cats plus one", ["C21"])
def cb01(c):
    n = c.r.get("litter_boxes")
    cats = c.r.get("cats_in_home", 1)
    if n is None or n >= cats + 1:
        return None
    return [f"Number of boxes: one per cat, plus one. {c.name} has {n}; add {'a second box in another room' if cats == 1 else str(cats + 1 - n) + ' more, in different rooms'}. {{{{red}}}}"]


@rule("CB02", "behavioral", "Time alone", "Hours alone more than 12", ["C20"])
def cb02(c):
    if c.r.get("hours_alone", 0) <= 12:
        return None
    return [f"{c.name} is alone about {int(c.r['hours_alone'])} hours a day. Cats do fine alone for a workday, but not more than 24 hours without a check: add a visit or a friend who can drop in. {{{{red}}}}"]


@rule("CB03", "behavioral", "Stress signs", "Behaviors include overgrooming, hiding a lot or yowling", ["C21"])
def cb03(c):
    beh = c.a.get("cat_behaviors") or []
    if not _any(beh, "Overgroom or pull out fur", "Hide a lot", "Yowl or cry a lot"):
        return None
    return [f"Overgrooming, hiding and yowling can be signs of stress, but also of pain, bladder inflammation or an overactive thyroid. Tell your vet before assuming it's behavior. At home: keep a steady routine, a quiet hiding place and a perch near a window. {{{{red}}}}"]


@rule("CB04", "behavioral", "Fear or aggression", "Behaviors include fear or aggression", ["C21"])
def cb04(c):
    if "Show fear or aggression" not in (c.a.get("cat_behaviors") or []):
        return None
    return ["Fear or aggression needs professional help: start with your vet to rule out pain, then a veterinary behaviorist or certified cat behavior consultant. **Never punish**, which makes fear worse. {{red}}"]


@rule("CB05", "behavioral", "Peeing or pooping outside the litter box", "Behaviors include peeing or pooping outside the litter box", ["C21", "C03"])
def cb05(c):
    if "Pee or poop outside the litter box" not in (c.a.get("cat_behaviors") or []):
        return None
    return ["Peeing or pooping outside the box is often medical (bladder inflammation, crystals, arthritis), so see your vet before treating it as behavior. A cat straining to pee, even if some comes out, needs an emergency vet right away. {{red}}"]


@rule("CB06", "behavioral", "Scratching", "Behaviors include scratching the furniture", ["C03", "C21"])
def cb06(c):
    if "Scratch the furniture" not in (c.a.get("cat_behaviors") or []):
        return None
    return [f"Scratching is normal and healthy. It keeps claws in shape, stretches muscles and leaves {c.his} scent. The goal is to redirect it, not stop it."]


@rule("CB07", "behavioral", "Night-time zoomies and early wake-ups", "Behaviors include night-time zoomies or early wake-ups", ["C20"])
def cb07(c):
    if "Have night-time zoomies or wake you early" not in (c.a.get("cat_behaviors") or []):
        return None
    return [f"Cats are naturally most active at dawn and dusk, and a bored indoor cat often saves {c.his} energy for the night."]


@rule("CB08", "behavioral", "Carrier training", "Carrier trained = No", ["C03"])
def cb08(c):
    if c.a.get("carrier_trained") != "No":
        return None
    return ["Leave the carrier out at home with a soft blanket and treats inside so it becomes a hangout, not a warning. Close the door for a few seconds at a time, and build up. Vet visits get much easier."]


@rule("CB09", "behavioral", "New home", "Lifestyle includes Shelter/rescue origin", ["C21"])
def cb09(c):
    if not _any(c.a.get("lifestyle"), "Shelter/rescue origin"):
        return None
    return [f"Rescue cats often need weeks to settle. Give {c.him} a quiet room with a hiding place, litter box, food and water at first, and share {c.his} shelter medical records with your vet. {{{{red}}}}"]


@rule("CB10", "behavioral", "Training", "Training = None or Some", ["C03"])
def cb10(c):
    if c.a.get("training_level") not in ("None", "Some"):
        return None
    return ["Use **reward-based training** in 2-5 minute sessions with tiny treats or a clicker: come when called, sit, high-five and \"go to your mat\"."]


@rule("CB11", "behavioral", "Heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["C26", "C28"])
def cb11(c):
    out = []
    if "pregnant" in c.repros:
        out.append(f"Prepare a quiet, clean, warm nesting box with low sides in a calm room, so {c.name} can get used to it before the birth.")
    if "nursing" in c.repros:
        out.append(f"Give {c.name} and the kittens a clean, warm and dry place to rest, away from visitors and other pets. If {c.he} rejects or ignores the kittens, see your vet today (in-person or tele-advisory).")
    if "heat" in c.repros:
        out.append(f"In heat, loud yowling, rolling, rubbing on everything, treading with the back feet and trying to escape are normal. {{{{red}}}}")
    return out or None


# ------------------------------ HYGIENE ------------------------------
@rule("CH01", "hygiene", "Teeth", "Always", ["C14", "C02"])
def ch01(c):
    dr = [x for x in (c.a.get("dental_routine") or []) if x != "None"]
    return ["**Daily tooth brushing** with cat toothpaste is the most effective home dental care. Dental treats, dental food and water additives help; look for the VOHC seal.",
            f"Current routine: {', '.join(dr) if dr else 'none'}."]


@rule("CH02", "hygiene", "Dental check", "Dental Health = Significant Buildup, Damaged, Bleeding Gums or Inflamed Gums", ["C02"])
def ch02(c):
    d = c.a.get("dental_health")
    if d not in ("Significant Buildup", "Damaged", "Bleeding Gums", "Inflamed Gums"):
        return None
    when = "within a week" if d in ("Bleeding Gums", "Damaged") else "at the next visit"
    return [f"You noted **{d.lower()}**. Book a dental check {when}; dental x-rays under anesthesia may be needed to find tooth resorption, which hurts and is hidden under the gum. {{{{red}}}}"]


@rule("CH03", "hygiene", "Coat", "Coat brushing below the coat-type target", ["C12"])
def ch03(c):
    if "brushes_per_week" not in c.r:
        return None
    tgt, n = c.r["brushing_target_per_week"], int(c.r["brushes_per_week"])
    if n >= tgt:
        return [f"Coat brushing {n}x a week meets the target for a {(c.a.get('coat_type') or 'this').lower()} coat."]
    return [f"Brush {c.name}'s coat **{tgt}x a week** (now {n}x) to cut hairballs and mats, and to help with the places {c.he} can't reach. {{{{red}}}}"]


@rule("CH04", "hygiene", "Skin", "Coat & Skin includes Dry Skin, Excessive Shedding, Itching / Scratching or Redness or Irritation", ["C12"])
def ch04(c):
    cs = [x for x in (c.a.get("coat_skin") or []) if x in ("Dry Skin", "Excessive Shedding", "Itching / Scratching", "Redness or Irritation")]
    if not cs:
        return None
    out = [f"You noted: {', '.join(cs).lower()}."]
    if _any(cs, "Itching / Scratching", "Redness or Irritation"):
        out.append("Itching and red skin in cats are often fleas or allergies. See your vet if it lasts more than a week or breaks the skin. {{red}}")
    else:
        out.append("Regular brushing and a complete diet usually help; mention it at the next visit.")
    return out


@rule("CH05", "hygiene", "Nails", "Nails = Overdue/unsure", ["C03"])
def ch05(c):
    if c.a.get("nails") != "Overdue/unsure":
        return None
    return ["Trim nails every 2-3 weeks: clip just the sharp tip and avoid the pink quick. A vet or groomer can show you how."]


@rule("CH06", "hygiene", "Ears", "Ears includes Bad Odor, Redness / Irritation, Ear Discharge, Dark crumbly debris, Head shaking or Head tilt", ["C12"])
def ch06(c):
    issues = [x for x in (c.a.get("ears") or []) if x in ("Bad Odor", "Redness / Irritation", "Ear Discharge", "Head shaking", "Dark crumbly debris")]
    out = []
    if "Head tilt or poor balance" in (c.a.get("ears") or []):
        out.append(f"A head tilt or poor balance needs a vet **today (in-person or tele-advisory)**. Until then, keep {c.name} somewhere low and safe. {{{{red}}}}")
    if issues:
        out.append(f"You noted {', '.join(issues).lower()}. Dark crumbly debris is often ear mites. See your vet within a few days, and don't clean deep into the canal. {{{{red}}}}")
    return out or None


@rule("CH07", "hygiene", "Eyes", "Eyes includes any sign other than Healthy", ["C12"])
def ch07(c):
    e = [x for x in (c.a.get("eyes") or []) if x not in ("Healthy / Clean", "Not Applicable/Unknown")]
    if not e:
        return None
    if any(x in e for x in ("Redness", "Squinting", "Cloudy", "Third eyelid showing")):
        return [f"You noted {', '.join(e).lower()}. **See a vet today (in-person or tele-advisory)**; a sore eye can get worse fast. {{{{red}}}}"]
    if any(x in e for x in ("Discharge", "Swelling", "Vision Concerns")):
        return [f"You noted {', '.join(e).lower()}. **Book a vet visit soon.** Meanwhile, gently wipe the eye with a clean, damp cotton pad. {{{{red}}}}"]
    return [f"You noted {', '.join(e).lower()}. Wipe the area daily with a damp cloth and mention it at the next checkup."]


@rule("CH08", "hygiene", "Hairballs", "Coat & Skin includes hairballs more than once or twice a month", ["C12"])
def ch08(c):
    if "Hairballs more than once or twice a month" not in (c.a.get("coat_skin") or []):
        return None
    return ["More than 1-2 hairballs a month, or retching or coughing with no hairball, needs a vet visit; coughing can be asthma. Brushing more often means less swallowed hair. {{{{red}}}}"]


@rule("CH09", "hygiene", "Hygiene during heat, pregnancy or nursing", "Female in heat, pregnant (or might be) or nursing", ["C26", "C28"])
def ch09(c):
    out = []
    if "pregnant" in c.repros:
        out.append("Keep the nesting area and the litter box clean, with low sides so it is easy to step into. Ask your vet before using any flea product or dewormer.")
    if "nursing" in c.repros:
        out.append(f"Keep bedding clean, warm and dry. Check {c.his} teats every day for redness, swelling or pain.")
    if "heat" in c.repros:
        out.append(f"More licking under the tail is normal in heat. Bleeding is not normal in a cat: if you see blood or discharge, see your vet today (in-person or tele-advisory). {{{{red}}}}")
    return out or None


