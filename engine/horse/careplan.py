"""Horse care plan: rows that the scorecard folds into its sections (daily feeding targets, supplements, feeds to avoid, preventive calendar).

Rows appear only when their condition holds for this horse. All rows are DRAFT, pending review by an equine veterinarian.
"""
from . import mapping

R = " {{red}}"
SOURCES = {"Daily feeding targets": ["E03", "E17", "E07"], "Supplements": ["E17", "E03", "E37"], "Feeds and plants to avoid": ["E15", "E33", "E17"],
           "Care calendar": ["E01", "E02", "E08", "E16", "E18", "E25", "E38", "E40", "E37"]}
WHY_NONE = {"growing": "No calorie number at this age. Ask your vet or an equine nutritionist for a growth plan.",
            "very_thin": "No target shown: a very thin horse needs a vet's refeeding plan first.",
            "pregnant": "No calorie number in foal: follow your vet's plan, and don't diet her.",
            "nursing": "No calorie number while nursing: follow your vet's plan, and don't diet her.",
            "both": "No calorie number in foal and nursing: follow your vet's plan, and don't diet her."}


def build(c):
    a, f = c.a, c.s.get("feeding")
    out = {k: [] for k in SOURCES}
    # ---- daily feeding targets ----
    t = out["Daily feeding targets"]
    if f:
        if f.get("hay_low_lb"):
            t.append(["Hay, or the same worth of grass", f"{f['hay_low_lb']}-{f['hay_high_lb']} lb", ("1.4-1.7% of body weight, weighed, for safe weight loss." if f.get("loss") else "About 1.7-2.3% of body weight as fed, which is 1.5-2% as dry matter.") + R])
        if f.get("energy_mcal"):
            t.append(["Energy", f"about {f['energy_mcal']:g} Mcal", f"For {a['work_level'].lower()}. Useful for your vet or nutritionist; feed by body condition, not by this number alone." + R])
        if f.get("loss_low_lb"):
            t.append(["Safe weight loss", f"{f['loss_low_lb']}-{f['loss_high_lb']} lb a week", "Weigh or tape every two weeks, the same way each time." + R])
        if f.get("none"):
            t.append(["Energy", "No number shown", WHY_NONE[f["none"]]])
        t.append(["Water", f"about {f['water_gal_min']:.0f}-{f['water_gal_max']:.0f} gallons" if f.get("water_gal_max") else f"at least {f['water_gal_min']:g} gallons", "More in heat" + (". Nursing mares need far more than usual." if c.nursing else " and in work." if c.months >= 24 else ".")])
        if f.get("salt_oz"):
            t.append(["Salt", f"about {f['salt_oz']:g} oz", "From feed, a block and loose salt together." + R])
        if f.get("none") != "very_thin" and c.months >= 24 and not f.get("loss") and not mapping.insulin_risk(a):
            t.append(["Grain, if any", f"under {f['grain_meal_max_lb']:g} lb a meal", "0.5% of body weight at most in one meal."])
    # ---- supplements ----
    s = out["Supplements"]
    s.append(["Ration balancer", "You feed one" if a.get("balancer") == "Yes" else "Ask your vet", "Fills vitamin and mineral gaps in a hay or grass diet." + R])
    s.append(["Joint, hoof and calming products", "Ask your vet first", "Quality and proof vary. Some are banned in competition." + R])
    s.append(["Several products at once", "Avoid doubling up", "Two products can overlap and give too much of one mineral. Show your vet all the labels." + R])
    # ---- avoid ----
    v = out["Feeds and plants to avoid"]
    v += [["Cattle, sheep or poultry feed", "Never", "Some hold additives (ionophores) that kill horses in tiny amounts."],
          ["Yew, oleander, rhododendron", "Never, not even clippings", "Small amounts can kill. Ask neighbors not to throw garden waste over the fence."],
          ["Wilted red maple leaves", "Keep out of reach", "Fallen or wilted leaves are the danger, such as after a storm."],
          ["Black walnut shavings", "Never as bedding", "Can cause laminitis."],
          ["Moldy or dusty hay", "Throw away", "Raises the risk of colic and breathing trouble." + R]]
    if c.sugar_risk:
        v.insert(0, ["Grain, fruit and sugary treats", f"Skip them for {c.name}", "Sugar and starch raise insulin, which raises laminitis risk."])
        if "Haylage" in (a.get("forage_types") or []):
            v.insert(1, ["Haylage", "Ask your vet", "Not advised for horses with insulin problems."])
    # ---- calendar ----
    k = out["Care calendar"]
    k.append(["Core vaccines", "Every year" if c.months >= 12 else "First series, usually from 4-6 months, then yearly", "Tetanus, EEE/WEE, West Nile, rabies" + (", with a booster 4-6 weeks before the due date" if c.infoal else "")])
    k.append(["Deworming", "Once or twice a year" if c.months >= 12 else "At least four times in the first year", "Plus extra doses if the egg count is high" if c.months >= 12 else "Every 60 days from 2 months: at about 2, 4 and 6 months"])
    if c.months >= 12:
        k.append(["Fecal egg count", "Once or twice a year", "Before a dewormer dose"])
    k.append(["Coggins test", "Once a year", "Sooner if a show, barn or state asks for it"])
    k.append(["Dental exam", "Every 6 months" if c.months < 60 else "Once a year", ""])
    k.append(["Farrier", "Every 6-8 weeks", "Up to 12 weeks in winter"])
    k.append(["Wellness exam", "Every 6 months" if c.senior else "Once a year", "From age 15" if c.senior else "Can be the same day as vaccines" + R])
    return [{"title": n, "table": {"columns": ["Item", "Recommendation", "Note"], "rows": rows}, "sources": SOURCES[n] + (["E42"] if n == "Care calendar" and c.months < 12 else [])} for n, rows in out.items() if rows]
