"""Cat care plan. Same cards as the dog care plan (engine/dog/careplan.py), with cat content.

Each panel is a card with a table of (item, recommendation, note). Rows appear only when their condition holds for this cat.
All rows are DRAFT, pending vet review (shown with a red dot). Source ids refer to the cat Reference Library (C01 onwards).
"""
from . import mapping, urgency

PANELS = ["Daily calorie target", "Recommended nutrition", "Meal plan", "Supplements", "Preventive care", "Foods to avoid"]
SOURCES = {"Daily calorie target": ["C23", "C06", "C02"], "Recommended nutrition": ["C23", "C07", "C13", "C12"],
           "Meal plan": ["C23", "C02", "C20"], "Supplements": ["C23", "C06", "C02"], "Preventive care": ["C23", "C04", "C05", "C01"],
           "Foods to avoid": ["C23", "C15", "C06"]}


def _rx(a):
    t = a.get("rx_diet_type")
    return "" if t in (None, "Other", "Not sure") else t.split(" (")[0].lower() + " "


def build(c):
    a, p, s = c.a, c.p, c.s
    young = c.stage == "Kitten"
    rep = mapping.repro(a)
    diets = mapping.diets(a)
    b, _ = mapping.bcs(a)
    losing = mapping.losing_weight(a)
    bc = None if rep in ("pregnant", "nursing") else mapping.bcs_group(b)
    rx = "Prescription" in diets
    sel = urgency.concerns(a)
    coat = a.get("coat_skin") or []
    panels = {k: [] for k in PANELS}

    # ---- Daily calorie target ----
    n = s.get("nutrition")
    if n:
        basis = f"{n['kcal_factor']} x resting energy ({n['kcal_basis']})"
        rows = [["Resting energy", f"~{n['rer_kcal']:,} kcal", f"On {'an estimated ideal weight of about ' if n['ideal_weight_estimated'] else ''}{n['ideal_weight_lb']} lb"],
                ["Daily goal", f"~{n['total_kcal']:,} kcal", f"Range {n['range_low']:,}-{n['range_high']:,} kcal; {basis}"]]
        if n["weight_loss"]:
            rows.append(["Safe pace", "0.5-2% of body weight a week", "Reweigh every 2-4 weeks. Never crash-diet a cat: ask your vet for a plan, which may use fewer calories than shown."])
        if n["underweight"]:
            rows.append(["Underweight", "See your vet first", "Unexplained weight loss can be illness, so have it checked before feeding more."])
        rows.append(["Water", f"About {n['water_floz']:g} fl oz a day from all sources", "Includes the water in wet food (about 2 fl oz per 3 oz can). Keep fresh water out at all times."])
        panels["Daily calorie target"] = rows
        c.careplan_note = "This is a starting estimate. Cats vary a lot. Weigh every 2-4 weeks and adjust with your vet."
    elif s.get("nutrition_none"):
        why = {"pregnant": "Pregnant cats need more food as pregnancy goes on: follow your vet's plan.",
               "nursing": "Nursing mothers need much more food than usual: feed a kitten or all-life-stages food and ask your vet.",
               "prescription": f"On a {_rx(a)}prescription diet: follow your vet's feeding plan.",
               "not_eating": "Your cat isn't eating: see a vet today (in-person or tele-advisory). No calorie target is shown until then. Never force-feed unless your vet shows you how.",
               "losing_weight": "Unexplained weight loss needs a vet check first, so no weight-loss target is shown.",
               "no_bcs": "Do the rib, waist and belly checks, or enter your vet's score, so we can set a calorie target."}[s["nutrition_none"]]
        panels["Daily calorie target"] = [["Daily goal", "No number shown", why]]

    # ---- Recommended nutrition ----
    nu = panels["Recommended nutrition"]
    if young:
        nu.append(["Food label", "Complete & balanced, growth", 'Labelled "complete and balanced for growth" or "all life stages".'])
    elif rep in ("pregnant", "nursing"):
        nu.append(["Food label", "Growth or all life stages", 'Labelled "complete and balanced for growth" or "all life stages".'])
    else:
        nu.append(["Food label", "Complete & balanced, adult", 'Labelled "complete and balanced for adult maintenance" or "all life stages".'])
    nu.append(["Animal protein", "A must for cats", "Cats are obligate carnivores: taurine, arachidonic acid and ready-made vitamin A come from animal foods. Never dog food or a vegan diet."])
    if not rx:
        growth = young or rep in ("pregnant", "nursing")
        nu.append(["Protein", f"Min {'30' if growth else '26'}% dry matter", ""])
        nu.append(["Fat", "Min 9% dry matter", ""])
    nu.append(["Moisture", "Wet food for at least part of the day", "About 75-80% water: supports hydration and bladder health, and fewer calories per bite helps weight loss."])
    if any(x in diets for x in ("Raw", "Freeze-dried raw")):
        nu.append(["Raw food", "Not endorsed: germ and bird-flu risks", "The AVMA discourages it, and raw pet foods have been linked to H5N1 deaths in cats since 2024. Skip it in homes with young, elderly or immune-weak people."])
    if "Home Cooked" in diets:
        nu.append(["Home-cooked", "Recipe from a vet nutritionist", "Not one of 94 analyzed home-made cat recipes in a UC Davis study met every nutrient need; low taurine can cause heart failure and blindness."])
    if bc == "Overweight" and not young and not losing:
        nu.append(["Some extra weight", "Measured meals, puzzle feeders", "Short play bursts several times a day. Tell your vet if loss tops 2% a week or if your cat eats little for a day."])
    if bc == "Obese" and not young and not losing:
        nu.append(["A lot of extra weight", "Your vet sets the target weight and plan", "It strains joints and raises diabetes risk. Never fast a cat: fatty liver disease can follow within days."])
    if bc in ("Overweight", "Obese") and young:
        nu.append(["Extra weight", "Never diet a growing kitten", "Ask your vet."])
    if bc == "Underweight":
        nu.append(["May be underweight", "Have your vet check it", "Unexplained weight loss should be checked by a vet."])

    # ---- Meal plan ----
    mp = panels["Meal plan"]
    if young:
        mp.append(["Kitten meals", "3-4 a day" if p.get("age_months", 6) < 6 else "3 a day", "Never free-feed a kitten; weigh weekly. Adult food around 1 year, as your vet advises."])
    elif rep == "nursing":
        mp.append(["Meals", "A complete kitten or all-life-stages food", "She may need 2-3 times her usual amount. Raise it with the litter size and her body condition, and keep fresh water out at all times."])
    elif rep == "pregnant":
        mp.append(["Meals", "Smaller meals, more often", "Raise the amount gradually in late pregnancy (about a quarter more in the last 3 weeks), and ask your vet about moving to kitten food. Don't diet."])
    else:
        mp.append(["Meals", "2-4 small meals a day", "A timed feeder or a puzzle feeder works too. Free feeding only at an ideal weight; never when overweight."])
    if n:
        mp.append(["Each meal", f"~{n['per_meal_kcal']:,} kcal", f"{n['meals_per_day']} meals a day"])
        mp.append(["Treats", f"Up to {n['treat_kcal']:,} kcal (10%)" if n["treat_kcal"] else "None", "Treats stay under 10% of the day's calories."])
    if a.get("living") in ("Mostly outdoors",):
        mp.append(["Cold weather", "More food in winter", "Outdoor cats need more food in winter; ask your vet how much."])

    # ---- Supplements ----
    sp = panels["Supplements"]
    joints = "Limping or not jumping like before" in sel or "Arthritis/joint" in (a.get("conditions") or []) or p.get("joint_risk") or c.stage == "Senior"
    skin = "Itching, overgrooming or hair loss" in sel or any(x in coat for x in ("Itching / Scratching", "Dry Skin"))
    if (joints or skin) and not rx:
        sp.append(["Omega-3 (EPA+DHA)", "Ask your vet", f"It may help {'stiff joints' if joints else 'skin and coat'}. Your vet can say whether it suits {c.name} and how much to give. Use a product made for cats."])
    if any(x in mapping.meds_text(a) for x in mapping.BLOOD_THINNERS):
        sp.append(["Caution: omega-3 and blood thinner", "Ask your vet first", f"It can add to the bleeding effect of {c.name}'s blood thinner."])
    if rep in ("pregnant", "nursing"):
        sp.append(["Caution: calcium and vitamins", "Don't add extra", "Avoid calcium supplements unless your vet prescribes them."])
    if "Home Cooked" in diets:
        sp.append(["Vitamin and mineral mix with taurine", "Set by a vet nutritionist's recipe", "Without it the recipe is not complete."])
    if young:
        sp.append(["Caution: calcium for kittens", "Don't add extra", "Extra calcium, phosphorus or vitamin D harms growing bones."])
    sp.append(["Caution: vitamin A or D", "Don't add extra", "A complete food already has enough; cod liver oil adds both."])
    sp.append(["Caution: natural and human products", "No garlic, onion, tea tree or essential oils", 'Cats lick everything off their coat. "Natural" flea or skin products with essential oils or tea tree oil can poison cats.'])

    # ---- Preventive care ----
    pc = panels["Preventive care"]
    if rep in ("pregnant", "nursing"):
        pc.append(["Pregnant or nursing", "Ask your vet before any product", "Check with your vet before giving medicines, vaccines, flea products or dewormers."])
    pc.append(["Heartworm", "Monthly, all year round, a product made for cats", "Even indoor cats. There is no approved treatment for heartworm in cats. Ask your vet about an antigen and antibody test first."])
    pc.append(["Fleas and worms", "Control all year round", "Use products made for cats. Many monthly cat products cover fleas, heartworm and some intestinal worms in one dose."])
    if young:
        pc.append(["Kitten deworming", "From about 2 weeks old, on your vet's schedule", "And stool tests in the first year."])
    else:
        pc.append(["Stool tests", "At least once a year", "As your vet advises."])
    pc.append(["Caution: dog flea and tick products", "Never on a cat", "Many contain permethrin, which causes tremors, seizures and death in cats, even from cuddling a newly treated dog."])
    pc.append(["Caution: human pain medicine", "Never", "One regular-strength acetaminophen (Tylenol) tablet can kill a cat; ibuprofen and naproxen cause kidney failure."])

    # ---- Foods to avoid ----
    panels["Foods to avoid"] = [
        ["Lilies", "Any part: even pollen or vase water", "Easter, tiger, Asiatic and day lilies cause kidney failure. Not a food, but the top cat poison to know."],
        ["Toxic foods", "Onions, garlic, chives, leeks, grapes and raisins, chocolate", "Also coffee and caffeine, alcohol and raw yeast bread dough."],
        ["Xylitol", "Never: in sugar-free gum and more", "Also human medicines and essential oils."],
        ["Milk and cheese", "Avoid", "Many adult cats are lactose intolerant."],
        ["Strings and bones", "Never", "String, thread and cooked bones can cut or block the gut."],
    ]
    cards = []
    for k in PANELS:
        if panels[k]:
            cards.append({"title": k, "table": {"columns": ["Item", "Recommendation", "Note"], "rows": [[r[0], r[1], (r[2] + " {{red}}").strip()] for r in panels[k]]},
                          "sources": SOURCES[k]})
    return cards
