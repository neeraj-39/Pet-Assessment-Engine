"""Dog care plan, from the Spencera Pet Health Assessment Clinical Review v1.2 (sections 5 and 7.1).

Each panel is a card with a table of (item, recommendation, note). Rows appear only when their condition
holds for this dog. All rows are DRAFT, pending vet review (shown with a red dot).
Source ids refer to the Pet Parent App Reference Library (R27 = the Clinical Review document itself).
"""
from . import mapping, urgency

PANELS = ["Daily calorie target", "Recommended nutrition", "Meal plan", "Supplements", "Preventive care", "Foods to avoid"]
SOURCES = {"Daily calorie target": ["R27", "R02", "R01"], "Recommended nutrition": ["R27", "R02", "R19", "R06"],
           "Meal plan": ["R27", "R02"], "Supplements": ["R27", "R01", "R02"], "Preventive care": ["R27", "R03", "R07", "R18"],
           "Foods to avoid": ["R27", "R01", "R18"]}
HEARTGARD_BANDS = [(25, "The up to 25 lb chew"), (50, "The 26-50 lb chew"), (100, "The 51-100 lb chew")]


def omega3(c):
    """Why omega-3 may be worth asking about, or None. Owners never see an amount (Dr. Anil, 22 Dec 2026: "Ask your vet")."""
    if "Prescription" in mapping.diets(c.a):
        return None
    sel = urgency.concerns(c.a)
    coat = c.a.get("coat_skin") or []
    if "Limping" in sel or "Joint/arthritis" in (c.a.get("conditions") or []):
        return "It may help stiff joints"
    if "Itching or hair loss" in sel or any(x in coat for x in ("Itching / Scratching", "Dry Skin")):
        return "It may help skin and coat"
    if c.p.get("size_class") in ("large", "giant"):
        return "It may help the joints of a big dog"
    if c.stage == "Senior":
        return "It may help the joints of a senior dog"
    return None


def _rx(a):
    t = a.get("rx_diet_type")
    return "" if t in (None, "Other", "Not sure") else t.split(" (")[0].lower() + " "


def build(c):
    a, p, s = c.a, c.p, c.s
    young = c.stage == "Puppy"
    months = p.get("age_months", 36)
    big = p.get("size_class") in ("large", "giant")
    rep = mapping.repro(a)
    diets = mapping.diets(a)
    b, _ = mapping.bcs(a)
    losing = mapping.losing_weight(a)
    bc = None if rep in ("pregnant", "nursing") else mapping.bcs_group(b)
    if mapping.active_cancer(a) and bc in ("Overweight", "Obese"):
        bc = None   # no weight-loss advice during cancer or its treatment
    first_year = months < 12
    rx = "Prescription" in diets
    meds = mapping.meds_text(a)
    panels = {k: [] for k in PANELS}

    # ---- Daily calorie target (section 5.1) ----
    n = s.get("nutrition")
    if n:
        basis = f"{n['kcal_factor']} x resting energy ({n['kcal_basis']})"
        rows = [["Resting energy", f"~{n['rer_kcal']:,} kcal", f"On {'an estimated ideal weight of about ' if n['ideal_weight_estimated'] else ''}{n['ideal_weight_lb']} lb"],
                ["Daily goal", f"~{n['total_kcal']:,} kcal", f"Range {n['range_low']:,}-{n['range_high']:,} kcal; {basis}"]]
        if n["weight_loss"]:
            rows.append(["Safe pace", "1-2% of body weight a week", "Reweigh every 2 weeks. Tell your vet if loss tops 2% a week or stalls for 4 weeks."])
        if n["underweight"]:
            rows.append(["Underweight", "See your vet first", "Unexplained weight loss can be illness, so have it checked before feeding more."])
        rows.append(["Water", f"About {n['water_floz']} fl oz a day", "For information only. Keep fresh water out at all times."])
        panels["Daily calorie target"] = rows
        c.careplan_note = "This is a starting estimate. Dogs vary by up to 50% either way. Weigh every 2 weeks and adjust with your vet."
    elif s.get("nutrition_none"):
        why = {"pregnant": "Pregnant dogs need more food as pregnancy goes on: follow your vet's plan.",
               "nursing": "Nursing mothers: free-feed a growth or all-life-stages food and ask your vet.",
               "cancer": "With active cancer or during treatment, follow the feeding plan from your vet or oncologist. No calorie or weight-loss target is shown.",
               "prescription": f"On a {_rx(a)}prescription diet: follow your vet's feeding plan.",
               "losing_weight": "Unexplained weight loss needs a vet check first, so no weight-loss target is shown.",
               "no_bcs": "Do the rib, waist and belly checks, or enter your vet's score, so we can set a calorie target."}[s["nutrition_none"]]
        panels["Daily calorie target"] = [["Daily goal", "No number shown", why]]

    # ---- Recommended nutrition (7.1) ----
    nu = panels["Recommended nutrition"]
    if young and not big:
        nu.append(["Food label", "Complete & balanced, growth", 'Labelled "complete and balanced for growth".'])
    elif young:
        nu.append(["Food label", "Complete & balanced, large-breed growth", 'Labelled "for growth of large-size dogs". Too much calcium harms a big puppy\'s growing bones.'])
    elif rep in ("pregnant", "nursing"):
        nu.append(["Food label", "Growth or all life stages", 'Labelled "complete and balanced for growth" or "all life stages".'])
    elif c.stage == "Senior":
        nu.append(["Food label", "Complete & balanced, adult", "Adult maintenance or all life stages. No need to change food at a set age; some seniors need more protein."])
    else:
        nu.append(["Food label", "Complete & balanced, adult", 'Labelled "complete and balanced for adult maintenance" or "all life stages".'])
    if not rx:
        growth = young or rep in ("pregnant", "nursing")
        nu.append(["Protein", f"Min {'22.5' if growth else '18'}% dry matter", ""])
        nu.append(["Fat", f"Min {'8.5' if growth else '5.5'}% dry matter", ""])
    nu.append(["Grain-free", "Avoid", "A possible link to heart muscle disease: the cautious choice is to avoid grain-free or legume-rich foods."])
    if any(x in diets for x in ("Raw", "Freeze-dried raw")):
        nu.append(["Raw food", "Not endorsed: germ risks", "Veterinary guidelines do not endorse it. Skip it in homes with young, elderly or immune-weak people."])
    if "Home Cooked" in diets:
        nu.append(["Home-cooked", "Recipe from a vet nutritionist", "Most published recipes are incomplete; use one from a board-certified vet nutritionist."])
    if bc == "Overweight" and not young and not losing:
        nu.append(["Some extra weight", "Weigh food, use puzzle feeders", "Walk 30-60 minutes three times a week; diet matters more than exercise. Tell your vet if loss tops 2% a week or stalls for 4 weeks."])
    if bc == "Obese" and not young and not losing:
        nu.append(["A lot of extra weight", "Your vet sets the target weight and plan", "It strains joints. Weigh food and use puzzle feeders; diet matters more than exercise."])
    if bc in ("Overweight", "Obese") and young:
        nu.append(["Extra weight", "Never diet a growing puppy", "Ask your vet."])
    if bc == "Underweight":
        nu.append(["May be underweight", "Have your vet check it", "Unexplained weight loss should be checked by a vet."])

    # ---- Meal plan (7.1) ----
    mp = panels["Meal plan"]
    if young:
        tiny = p.get("tiny")
        mp.append(["Puppy meals", "3-4 small meals a day" if tiny and months <= 5 else "3 a day" if months <= 5 else "2 a day",
                   f"Never free-feed a puppy; weigh weekly and aim for slow growth. Growth ends at about {p['puppy_until']} months for {'this breed' if p['stage_basis'] == 'breed' else 'a dog this size'}, so ask your vet about moving to adult food then."])
        if tiny:
            mp.append(["Tiny puppies and low blood sugar", "Don't let meals slip", "Avoid long gaps without food, most of all under 4 months, and see a vet promptly if the puppy refuses food."])
    elif rep == "nursing":
        mp.append(["Meals", "A complete food suitable for nursing", "Raise the amount with the litter size and her body condition. Keep fresh water out at all times."])
    elif rep == "pregnant":
        mp.append(["Meals", "Smaller meals, more often", "Raise the amount gradually in late pregnancy."])
    else:
        mp.append(["Meals", "2 a day", "Free feeding only at an ideal weight; never when overweight."])
    if n:
        each = n["per_meal_kcal"]
        mp.append(["Each meal", f"~{each:,} kcal", f"{n['meals_per_day']} meals a day"])
        mp.append(["Treats", f"Up to {n['treat_kcal']:,} kcal (10%)" if n["treat_kcal"] else "None", "Treats stay under 10% of the day's calories."])
    if a.get("activity_level") == "Very High" and not young:
        mp.append(["Working dogs", "A third before work, the rest after", ""])
    if a.get("living") in ("Mostly outdoors", "Barn or pasture"):
        mp.append(["Cold weather", "More food in winter", "Outdoor dogs need more food in winter; ask your vet how much."])

    # ---- Supplements (7.1 and 5.3) ----
    sp = panels["Supplements"]
    o = omega3(c)
    if o:
        sp.append(["Omega-3 (EPA+DHA)", "Ask your vet", f"{o}. Your vet can say whether it suits {c.name} and how much to give."])
    if any(x in meds for x in mapping.BLOOD_THINNERS):
        sp.append(["Caution: omega-3 and blood thinner", "Ask your vet first", f"It can add to the bleeding effect of {c.name}'s blood thinner."])
    if "Home Cooked" in diets:
        sp.append(["Vitamin and mineral mix", "Set by a vet nutritionist's recipe", ""])
    if young:
        sp.append(["Caution: calcium for puppies", "Don't add extra", "Extra calcium, phosphorus or vitamin D harms growing bones, most of all in big breeds."])
    if rep == "pregnant":
        sp.append(["Caution: calcium in pregnancy", "Don't add extra", "Avoid calcium supplements unless your vet prescribes them."])
    sp.append(["Caution: vitamin A or D", "Don't add extra", "A complete food already has enough; cod liver oil adds both. Too much vitamin D can cause kidney failure and death."])
    sp.append(["Caution: natural and human products", "No garlic, onion or xylitol", '"Natural" flea or health products with garlic or onion damage red blood cells. Human chews and gummies can contain xylitol. Essential oils only with your vet.'])

    # ---- Preventive care (7.1 and 5.4) ----
    pc = panels["Preventive care"]
    if rep in ("pregnant", "nursing"):
        pc.append(["Pregnant or nursing", "Ask your vet before any product", "Check with your vet before giving medicines, vaccines or deworming products."])
    pc.append(["Heartworm", "Monthly, all year round", "An FDA-approved preventive from your vet. Puppies start by 8 weeks; dogs over 7 months are tested first, then every year."])
    if "heartgard" in meds and "weight_lb" in p:
        w = p["weight_lb"]
        band = next((b for lim, b in HEARTGARD_BANDS if w <= lim), "Over 100 lb: ask your vet")
        pc.append(["Heartgard Plus size", band, f"The label's weight band for {round(w)} lb. If {c.name}'s weight nears a band edge, ask your vet whether a different size is needed."])
    pc.append(["Fleas, ticks and worms", "Control all year round", "Broad-spectrum prevention, as your vet advises."])
    if first_year:
        pc.append(["Puppy deworming", "From 2 weeks old, every 2 weeks", "And stool tests at least 4 times in the first year."])
    else:
        pc.append(["Stool tests", "At least twice a year", "Plus a heartworm test every year."])
    pc.append(["Caution: flea and tick tablets", "Tell your vet about seizures", "Bravecto, Credelio, NexGard and Simparica have been linked to tremors and seizures in some dogs (FDA)."])
    pc.append(["Caution: horse or farm wormers", "Never for dogs", f"Livestock ivermectin can poison dogs, most of all collies and other herding breeds. Tell your vet {c.name}'s breed."])

    # ---- Foods to avoid (7.1) ----
    panels["Foods to avoid"] = [
        ["Toxic foods", "Chocolate, grapes, onions and more", "Chocolate, macadamia nuts, onions, garlic, leeks, chives, grapes, raisins, alcohol, raw dough and caffeine."],
        ["Xylitol", "Never: in sugar-free gum and more", "Also in some peanut butters and chewable vitamins."],
        ["Hard chews", "No antlers, bones or hooves", "They can break teeth or get stuck in the gut."],
    ]
    cards = []
    for k in PANELS:
        if panels[k]:
            cards.append({"title": k, "table": {"columns": ["Item", "Recommendation", "Note"], "rows": [[r[0], r[1], (r[2] + " {{red}}").strip()] for r in panels[k]]},
                          "sources": SOURCES[k]})
    return cards
