"""Section layout of the horse Health Scorecard. Same order and structure as the cat scorecard (there is no horse sample scorecard yet).

  intro -> What you told us -> Why -> fixed cards and tables -> extra rule cards -> Something specific going on?
  -> Make it easier on you -> Spencera training videos / Our Trusted & Recommended Brands.
Every card, table and feature carries a "sources" list (horse Reference Library ids). report.py collects them, and a test fails if one is missing.
Sections in REQUIRED must be on every horse report.
"""
from ..dog import scorecard as dog
from . import mapping, rules, urgency

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your horse?"],
    "medical": ["Core vaccines", "Risk-based vaccines", "Coggins test (EIA)", "Laminitis watch", "Colic: lower the risk", "Breed watch list and gene tests", "First aid at the barn",
                "Normal vital signs", "What to do before the vet arrives", "Horse first-aid kit", "Key vaccines and timing", "Care calendar"],
    "nutritional": ["Daily feeding targets", "Forage first", "Water and salt", "Changing feeds", "Feed safety", "Hay, grass and grain: pros and cons", "Treats", "Feeds and plants to avoid", "Supplements",
                    "Trusted websites for feed and nutrition"],
    "activity": ["Turnout", "Practical ways to do it", "Sample day", "When not to exercise", "Heat", "Adjust activity for condition and age"],
    "behavioral": ["Company", "Rule out pain first", "Training and handling", "Keep a stalled horse busy", "Safe vs. unsafe stall and paddock"],
    "hygiene": ["Care routine", "Farrier", "Daily hoof care", "Dental care", "Healthy skin & coat", "Eyes", "Flies and insects", "Shelter and blankets", "When skin needs a vet"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"],
}
DISCLAIMER = [dog.DISCLAIMER[0].replace("pet parents and adopters", "horse owners and adopters").replace("as the pet parent", "as the owner").replace("your pet's health", "your horse's health"),
              "**This report is not for emergencies.** If your horse shows life-threatening signs, such as colic, trouble breathing, collapse, a deep wound, heavy bleeding or a leg that can't bear weight, "
              "call an emergency equine vet right away."]
_cap, _join, _list, _age_text = dog._cap, dog._join, dog._list, dog._age_text
told, pairs = dog.told, dog.pairs
R = rules.R
OWN = ["E37"]


def card(title, paras=None, bullets=None, table=None, note=None, src=None):
    return dict(dog.card(title, paras, bullets, table, note), sources=list(src or []))


def table(title, columns, rows, src, intro=None, note=None, after=None):
    b = {"type": "table", "title": title, "columns": columns, "rows": rows, "sources": list(src)}
    b.update({k: v for k, v in (("intro", intro), ("note", note), ("after", after)) if v})
    return b


def links(videos, brands):
    return dog.links(videos, brands)


class S:
    """Everything the section builders need, on top of report.Ctx."""
    def __init__(self, c, fired, plan):
        self.c, self.a, self.p, self.r, self.s = c, c.a, c.p, c.r, c.s
        self.fired, self.plan, self.used = fired, {x["title"]: x for x in plan}, set()

    def rule(self, id, title=None, **extra):
        """The card for a fired rule, or None. Marks the rule as used."""
        if id not in self.fired:
            return None
        self.used.add(id)
        ru = next(r for r in rules.RULES if r["id"] == id)
        return card(title or ru["title"], self.fired[id], src=ru["sources"], **extra)

    def extras(self, prefix):
        return [self.rule(ru["id"]) for ru in rules.RULES if ru["id"].startswith(prefix) and ru["id"] in self.fired and ru["id"] not in self.used]

    def plan_table(self, title, **kw):
        cd = self.plan[title]
        return table(title, cd["table"]["columns"], cd["table"]["rows"], cd["sources"], **kw)


# =============================== MEDICAL ===============================
def medical(x):
    c, a = x.c, x.a
    blocks = [told([
        ("Core vaccines", _join([f"{n[:1].upper() + n[1:]} {a[k].lower()}" for k, n in mapping.CORE if a.get(k)])),
        ("Other vaccines, last year", _list(a.get("vac_other"))), ("Vaccine records", a.get("vaccine_records")), ("Coggins test", a.get("coggins")),
        ("Fecal egg count", (a.get("fec") or "") + (f" ({a['fec_result'].lower()})" if a.get("fec_result") else "")), ("Deworming", a.get("deworming")),
        ("PPID (ACTH) test", a.get("acth_test")), ("Insulin test", a.get("insulin_test")), ("Last wellness exam", a.get("last_vet_visit")),
        ("Conditions", _list(a.get("conditions"))), ("Past injuries or surgeries", _list(a.get("surgeries"))), ("Allergies", (_list(a.get("allergies")) or "") + ({"Yes": " (vet confirmed)", "Some of them": " (some confirmed)", "No, only suspected": " (suspected)"}.get(a.get("allergy_confirmed"), ""))),
        ("Other animals at home", _list(a.get("other_pets"))), ("Wildlife contact", a.get("wildlife")), ("People who need extra care", _list(mapping.listed(a, "household")) or ("No one" if a.get("household") else None)), ("Laminitis plan", a.get("laminitis_plan")), ("Medicines", _list(a.get("medications"))), ("Supplements", _list(a.get("supplements"))),
        ("Lifestyle", _list(a.get("lifestyle"))), ("Mare status", None if a.get("mare_status") == "No" else a.get("mare_status"))])]
    blocks += pairs([x.rule("HM01"), x.rule("HM02"), x.rule("HM03") or x.rule("HM04"), x.rule("HM05"), x.rule("HM06"), x.rule("HM09"), x.rule("HM17"), x.rule("HM16")] + x_medical_risk(x)
                    + [x.rule("HM13"), x.rule("HM18")])
    blocks.append(vitals(x))
    blocks.append(first_aid(x))
    blocks.append({"type": "cards", "cards": [kit(x)]})
    blocks.append(vaccine_table(x))
    blocks.append(x.plan_table("Care calendar", note="A starting point. Your vet and farrier set the dates for your horse and region."))
    ex = x.extras("HM")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "a cough that won't clear, a swollen leg, a coat that isn't shedding, a mild belly ache that passed, or a new lump"})
    rem = ["Core vaccines: every year", "Fecal egg count: " + ("once or twice a year" if c.months >= 12 else "as your vet advises"), "Coggins test: every 12 months", "Wellness exam: every " + ("6" if c.senior else "12") + " months",
           "First-aid kit check: every 6 months, for expired items"]
    if c.infoal:
        rem.insert(1, "EHV vaccine: 5, 7 and 9 months in foal; core boosters 4-6 weeks before the due date")
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Taking a horse's temperature, pulse and breathing rate", "Spotting colic early", "Checking for heat and a strong pulse in the feet"] + (["Getting ready for foaling"] if c.infoal else []),
                        ["Horse first-aid kit", "Digital thermometer and stethoscope", "Weight tape"]))
    intro = (f"This section covers what keeps {c.name} protected and helps you catch problems early: vaccines, worm control, the Coggins test, laminitis and colic, "
             "plus normal vital signs and what to do while you wait for a vet." + (f" It also covers {c.name}'s care while {c.he} is {c.preg_words}." if c.preg else ""))
    return intro, blocks


def x_medical_risk(x):
    return [x.rule(i) for i in ("HM07", "HM08", "HM10", "HM11", "HM12")]


def vitals(x):
    c = x.c
    if c.months < 6:
        pulse = ["**Pulse**", "60-120 beats a minute in the first week, then 40-60", "Well outside this range at rest"]
    else:
        pulse = ["**Pulse**", "30-44 beats a minute", "Over 50 at rest"]
    rows = [["**Temperature**", "99-100.5°F" + (" (young foals can run a little warmer)" + R if c.months < 6 else ""), f"Over {urgency.FEVER_F}°F"], pulse]
    if c.months >= 6:
        rows.append(["**Breathing**", "8-12 breaths a minute", "Over 30 at rest, or any effort to breathe"])
    rows += [["**Gums**", "Pink and moist; color returns in 1-2 seconds after a press", "Pale, red, blue or dry, or over 3 seconds"]]
    if c.months >= 6:
        rows.append(["**Manure**", "About 8-12 piles a day", "None, very few, or small and dry"])
    return table("Normal vital signs", ["Check", "Normal at rest", "Call your vet"], rows, ["E09", "E04", "E40"],
                 intro="Take them when your horse is calm, and write down what is normal for " + c.him + ".", note="Some guides use 101 or 101.5°F as the point to call. If you're unsure, call.")


def first_aid(x):
    c = x.c
    rows = [["**Colic**", "Take feed away, leave water. Let your horse lie quietly, or walk for short spells. Note manure and vital signs.", "Force feed or fluids, walk to exhaustion, get in the way of rolling, or give medicine without the vet"],
            ["**Bleeding wound**", "Press hard with a thick, clean bandage and add layers on top.", "Lift the bandage to look, pull out anything stuck in the wound, or push tissue back. Use a tourniquet only as a last resort."],
            ["**Smaller wound**", "Rinse with saline or clean tap water, cover, and check the tetanus date.", "Use soap, alcohol, sprays, creams or powders before the vet has seen it"],
            ["**Nail in the foot**", "Leave it in place, stop it going deeper, and call.", "Pull it out before the vet advises, or treat a small puncture as minor"],
            ["**Choke** (feed at the nostrils)", "Take feed and water away. Keep your horse calm in an empty stall.", "Put a hose or syringe in the mouth, or give oil"],
            ["**Sore eye**", "Dark stall or fly mask. Rinse gently with saline if there is dirt.", "Force the lids open, or use old eye ointment, most of all one with a steroid"],
            ["**Can't bear weight**", "Keep still and quiet. Ask the vet about a splint.", "Load on a trailer without a splint if a fracture is possible"],
            ["**Overheated**", "Shade, a fan and cool water over the body without stopping. Offer drinks.", "Lay wet towels on, scrape the water off, or hold back drinking water"],
            ["**Snake bite**", "Keep still and call. Take the halter off if the face is swelling, and watch the nostrils.", "Cut, suck, ice or tie off the bite"]]
    return table("What to do before the vet arrives", ["Problem", "Do", "Don't"], rows, ["E04", "E09", "E40"], intro="Call the vet first, then do these while you wait. Stay out of kicking range.",
                 note="Adapted from *First Aid for Horse Owners*, University of Florida IFAS (VM275), and University of Minnesota Extension. {{red}}")


def kit(x):
    return card("Horse first-aid kit", ["Keep one kit in the barn and one in the trailer. Check it twice a year."],
                bullets=["**Tools:** thermometer, stethoscope, flashlight, hoof pick, bandage scissors, gloves, clean towels, syringes for rinsing",
                         "**Cleaning:** sterile saline, eye wash, chlorhexidine or diluted betadine (keep chlorhexidine away from eyes)",
                         "**Bandages:** non-stick pads, gauze, roll cotton, stretch wrap, sticky tape, quilted leg wraps, duct tape and a poultice pad for feet",
                         "**Medicines:** only what your vet has supplied for this horse, with written directions",
                         "**Paper:** vet and hospital numbers, normal vital signs, vaccine dates, and insurance details if you have them"],
                note="Based on the kit list in *First Aid for Horse Owners*, University of Florida IFAS (VM275). {{red}}", src=["E04"])


def vaccine_table(x):
    c = x.c
    cols = ["Vaccine", "Protects against", "Adult schedule" if c.months >= 12 else "Schedule"]
    adult = c.months >= 12
    yr = "Every year" if adult else "First series, then every year"
    soc = "Ask your vet: often yearly or more for horses that travel, show or board"
    rows = [["**Tetanus** (core)", "A deadly nerve toxin from wounds", yr + ("; check the date after any wound" if adult else "")], ["**EEE/WEE** (core)", "Brain infection spread by mosquitoes", yr + (", before mosquito season" if adult else "")],
            ["**West Nile** (core)", "Brain infection spread by mosquitoes", yr + (", before mosquito season" if adult else "")], ["**Rabies** (core)", "Rabies, which is fatal and spreads to people", yr],
            ["**EHV** (rhino; risk-based)", "Fever, cough and, in some cases, nerve disease", soc], ["**Influenza** (risk-based)", "Fever and cough that spread fast in groups", soc],
            ["**Strangles** (risk-based)", "A bacterial throat infection with swollen glands", "Ask your vet, based on local cases"]]
    src = ["E01"]
    if not adult:
        cols = ["Vaccine", "If the dam was vaccinated before the birth", "If the dam wasn't, or you don't know"]
        three = "3 doses: at 4-6 months, 4-6 weeks later, and at 10-12 months"
        rows = [["**Tetanus** (core)", three, "3 doses: at 3-4 months, 4-6 weeks later, and at 10-12 months"], ["**EEE/WEE** (core)", three, three], ["**West Nile** (core)", three, three],
                ["**Rabies** (core)", "2 doses: at 4-6 months, and 4-6 weeks later", "1 dose at 4-6 months"], ["**EHV** (rhino; risk-based)", three + ", then every 6 months", three + ", then every 6 months"],
                ["**Influenza** (risk-based)", "2 or 3 doses, 3-4 weeks apart, from 4-6 months", "2 or 3 doses, 3-4 weeks apart, from 4-6 months"],
                ["**Strangles** (risk-based)", "Shot: 3 doses, 3 weeks apart, from 4-6 months. Nose spray: 2 doses, 2-3 weeks apart, from 9 months", "The same"]]
        src = ["E38"]
    if c.infoal:
        cols.append("In foal")
        for r, v in zip(rows, ["4-6 weeks before the due date"] * 4 + ["5, 7 and 9 months in foal", "Ask your vet; often before the due date", "Ask your vet"]):
            r.append(v)
        src.append("E13")
    late = rules._late(c)
    after = [f"**For {c.name} ({c.age_text}):** " + (f"{_cap(_join(late))} {'needs' if len(late) == 1 else 'need'} checking or a booster now." if late else "keep the yearly date in your reminders." if adult else "ask your vet for the dates of the first series, and put them in your reminders.")]
    if not adult:
        after.append("**Yearly boosters** follow the first series. In the Southeast, EEE/WEE and West Nile may start with an extra dose at 2-3 months. Botulism, Potomac horse fever and leptospirosis depend on your area.")
    after.append("**After a shot:** a sore neck or a quiet day is common. **Call a vet at once** for hives, swelling of the face or trouble breathing." + R)
    return table("Key vaccines and timing", cols, rows, src + OWN, intro="Based on AAEP guidelines. **Core** means every horse needs it. Your vet sets the products and dates." + R, after=after)


# =============================== NUTRITIONAL ===============================
def nutritional(x):
    c, a = x.c, x.a
    q = lambda k, u: f"{a[k]:g} {a[u]}" if a.get(k) not in (None, "") else None
    blocks = [told([
        ("Forage", _list(a.get("forage_types"))), ("Hay", q("hay_quantity", "hay_units") or a.get("hay_units")), ("One flake", f"{a['flake_weight_lb']:g} lb" if a.get("flake_weight_lb") else None),
        ("Grass", _join([f"{a['pasture_hours']:g} hours a day" if a.get("pasture_hours") not in (None, "") else "", (a.get("pasture_type") or "").lower(), {"Yes": "with a muzzle", "No": "no muzzle"}.get(a.get("muzzle"), "")])),
        ("Grain or concentrate", (q("grain_quantity", "grain_units") + (f" in {a['grain_meals']:g} meals" if a.get("grain_meals") else "")) if q("grain_quantity", "grain_units") else a.get("grain_units")),
        ("Feed", " ".join(v for v in (a.get("feed_brand"), a.get("feed_product")) if v)), ("Salt", a.get("salt")), ("Ration balancer", a.get("balancer")), ("Water", a.get("water")),
        ("Weight", f"{c.weight:,} lb" + (" (estimate)" if c.p.get("weight_estimated") else "") if c.weight else None),
        ("Body condition", a.get("body_condition")), ("Neck crest", None if a.get("neck_crest") == "None" else a.get("neck_crest")), ("Appetite", a.get("appetite"))])]
    if x.plan.get("Daily feeding targets"):
        blocks.append(x.plan_table("Daily feeding targets", intro=f"Worked out for {c.weight:,} lb." + (" Weight tapes usually read a little light, so use a scale when you can." if c.p.get("weight_estimated") else "")))
    first = [x.rule(i) for i in ("HN13", "HN04", "HN03", "HN12", "HN11")]
    blocks += pairs(first + [x.rule("HN01"), x.rule("HN05"), x.rule("HN02"), x.rule("HN06"), x.rule("HN09"), x.rule("HN08")])
    blocks.append(table("Hay, grass and grain: pros and cons", ["Type", "Pros", "Cons"], [
        ["**Grass hay**", "The everyday base for most horses; keeps the gut busy", "Quality and sugar vary from field to field; can be dusty"],
        ["**Alfalfa hay**", "Rich in protein and calcium; helps buffer stomach acid", "More calories; too rich for many easy keepers"],
        ["**Haylage**", "Low dust, which suits horses that cough", "Spoils quickly once opened; not advised for horses with insulin problems"],
        ["**Pasture**", "Movement, company and food together", "Can't be measured; sugar can trigger laminitis in horses at risk"],
        ["**Grain and sweet feed**", "Extra energy for hard work or a hard keeper", "Raises the risk of colic, ulcers and laminitis when meals are big"],
        ["**Cubes and pellets**", "Easy to weigh, and easy to soak for older horses", "Eaten faster than hay, so less chewing time; soak them if your horse bolts feed"]],
        ["E17", "E19", "E20", "E28", "E37"], note="A hay test is the only way to know what is in your hay. {{red}}"))
    risk = c.sugar_risk
    treats = ([f"{c.name} should skip carrots, apples, sugar cubes and commercial sweet treats. A handful of {c.his} own weighed hay, or a scratch on the withers, works just as well."] if risk
              else ["Small pieces of carrot or apple are fine as an extra: a few pieces a day, not a bucket.", "Cut them into long sticks, not round chunks, to lower the risk of choke."]) + [
        f"Treats are for training, given on the ground or from a flat hand. Stop if {c.he} starts to nip." + R]
    if c.months < 6:
        treats = ["Young foals don't need treats. Reward with a scratch instead." + R]
    blocks += pairs([card("Treats", treats, src=["E17"] + OWN)] + [x.rule("HN07"), x.rule("HN10"), x.rule("HN14")])
    blocks.append(x.plan_table("Feeds and plants to avoid", note="If your horse eats something on this list, call a vet right away. Don't wait for signs."))
    blocks.append(x.plan_table("Supplements"))
    blocks.append(table("Trusted websites for feed and nutrition", ["Website", "Use it for"], [
        ["[University of Minnesota Extension: Horse](https://extension.umn.edu/horse-nutrition/providing-carbohydrates-and-fats-your-horses-diet)", "Plain guides to hay, grain and pasture"],
        ["[MSD Veterinary Manual: horse nutrition](https://www.msdvetmanual.com/management-and-nutrition/nutrition-horses/nutritional-requirements-of-horses)", "Reference figures for energy, protein, water and salt"],
        ["[Oklahoma State Extension: body condition](https://extension.okstate.edu/fact-sheets/body-condition-of-horses)", "How to score body condition and the neck crest"],
        ["[UConn Extension: toxic plants](https://extension.uconn.edu/publication/toxic-plants-horses)", "Plants that are dangerous to horses"]], ["E07", "E03", "E06", "E33"]))
    ex = x.extras("HN")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "dropping feed, sudden weight loss, a thicker neck crest, a feed change, or how fast your horse should lose weight"})
    rem = ["Weight tape and body condition: every " + ("2 weeks" if risk and not c.preg else "month"), "Water check: twice a day, more in frost", "Salt check: weekly", "Hay reorder: when a month's supply is left"]
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Weighing hay with a luggage scale", "Scoring body condition with your hands", "Using a weight tape the right way"] + (["Fitting a grazing muzzle"] if "Pasture" in (a.get("forage_types") or []) else []),
                        ["Luggage scale for hay", "Slow-feed hay net", "Salt block and holder", "Heated water bucket"]))
    intro = (f"This section starts with how much forage, water and salt {c.name} needs a day, then covers grain, grass, safe feed changes and what to avoid. "
             "Body condition, not the feed bag, is the best guide.")
    return intro, blocks


# =============================== ACTIVITY ===============================
def activity(x):
    c, a = x.c, x.a
    blocks = [told([("Turnout", f"{a['turnout_hours']:g} hours a day" if a.get("turnout_hours") not in (None, "") else None), ("Where", a.get("turnout_space")), ("Work level", a.get("work_level")),
                    ("Exercise days a week", str(a["work_days"]) if a.get("work_days") not in (None, "") else None), ("Vet-ordered rest", "Yes" if a.get("vet_rest") == "Yes" else None),
                    ("Body condition", a.get("body_condition")), ("Conditions", _list(a.get("conditions")))])]
    turn = x.rule("HA01") or card("Turnout", [f"{c.name} is on vet-ordered rest, so your vet sets when and how much {c.he} goes out."], src=OWN)
    ideas = ["Spread hay in several piles, so your horse walks between them.", "Put water, hay and shelter apart from each other.", "Try overnight turnout in summer, when it's cooler and flies are fewer.", "No field? Hand-walk for 15-20 minutes, twice a day."]
    if mapping.insulin_risk(a):
        ideas[2] = "Use a dry lot or a grass-free track, so more time outside doesn't mean more sugar."
    if c.rest:
        ideas = ["Ask your vet for a written rest plan with dates.", "Hay in a slow-feed net fills the day.", "Groom daily. It is company and a health check in one.", "Give a view of other horses."]
    elif c.preg:
        ideas = ["Level, dry ground with no holes or wire.", "A small, steady group, or one calm friend.", "Several hay piles, so nobody gets chased."] + (["Room for the foal to run without squeezing through fences."] if c.nursing else [])
    elif c.months < 24:
        ideas = ["Turn out with horses of the same age, or a kind older one.", "Safe fencing with no wire a young horse can run into.", "Let play come in bursts; young horses need lots of sleep too."]
    if c.hold:          # no general exercise advice: the vet sets the plan
        ideas = [i for i in ideas if "Hand-walk" not in i]
    blocks += pairs([x.rule("HA09"), turn, card("Practical ways to do it", bullets=ideas, note="Ideas, not rules. {{red}}", src=OWN), x.rule("HA07"), x.rule("HA03"), sample_day(x), x.rule("HA04"), x.rule("HA02"), x.rule("HA05"), x.rule("HA06"), x.rule("HA08")])
    ex = x.extras("HA")
    if ex:
        blocks += pairs(ex)
    rows = [["**Overweight**", "More turnout on a dry lot, brisk walks, slow build-up", "Standing in a stall; sudden hard work"],
            ["**Past laminitis**", "Soft ground, short easy sessions, only once your vet and farrier agree", "Hard or stony ground, tight circles, any work when footsore"],
            ["**Arthritis or a senior**", "Daily turnout, long warm-ups, light regular work", "Long stall rest without a reason; one hard ride a week"],
            ["**Asthma**", "Work outside or on damped footing", "Dusty arenas; work during a flare-up"],
            ["**Under 4 years**", "Free movement and short, varied handling", "Tight circles, long rides, heavy riders"]]
    if c.hold:
        rows = [["**" + _cap(", ".join(h.lower() for h in c.hold)) + "**", "Follow the exercise plan your vet sets", "Starting or increasing work before your vet has reviewed it"]]
    if c.preg:
        rows.insert(0, [f"**{_cap(c.preg_words)}**", "Daily turnout on level ground with calm company", "Hard work, long trips, new horses"])
    blocks.append(table("Adjust activity for condition and age", ["Condition or stage", "Do", "Avoid"], rows, (["E42"] if c.hold else ["E17", "E20"]) + OWN,
                        note="Stop and call your vet if your horse is lame, breathes hard after 10-15 minutes of rest, or isn't himself. {{red}}".replace("himself", c.him + "self")))
    blocks.append({"type": "cta", "examples": "stiffness after rest, stumbling, getting tired early, a cough at the start of work, or swelling after a ride"})
    blocks.append({"type": "reminders", "items": ["Turnout: every day", "Fence and gate check: weekly"] + ([] if c.rest or c.preg or c.hold or c.months < 24 else ["Exercise: on set days each week"]) + ["Paddock check for holes and wire: weekly"]})
    blocks.append(links(["Building a simple track around a paddock"] + ([] if c.hold else ["Warm-up and cool-down in 10 minutes"]) + ["Cooling a hot horse safely"], ["Slow-feed hay nets", "Grazing muzzle", "Sweat scraper and sponge"]))
    intro = f"This section is about movement. It scores hours loose outside, not riding, so a retired horse isn't marked down. It gives {c.name} a daily turnout goal, simple ways to reach it, and when to hold back."
    if c.preg:
        intro += f" Activity isn't scored while {c.he} is {c.preg_words}."
    elif c.rest:
        intro += f" Activity isn't scored while {c.he} is on vet-ordered rest."
    return intro, blocks


def sample_day(x):
    c = x.c
    if c.rest:
        t, p = f"Sample day for {c.name} (on rest)", ["**Morning:** hay, fresh water, pick out feet", "**Midday:** hand-walk only if your vet allows it; grooming", "**Evening:** hay in a slow-feed net, water check, a last look at the legs"]
    elif c.preg:
        t, p = f"Sample day for {c.name} ({c.preg_words})", ["**Morning:** a health check over the udder, legs and appetite, then turnout with calm company", "**Midday:** hay and water in the shade",
                                                         "**Evening:** feed, feet, and a clean, deep bed" + (" big enough for two" if c.nursing else "")]
    elif c.months < 24:
        t, p = f"Sample day for {c.name}", ["**Morning:** turnout with friends", "**Midday:** 5 minutes of leading and lifting feet", "**Evening:** hay, water and a quick look all over"]
    elif c.hold:
        t, p = f"Sample day for {c.name}", ["**Morning:** hay, feet picked out, turnout with company", "**Afternoon:** a groom, and only the exercise your vet has agreed", "**Evening:** hay, water check, a look over the legs"]
    elif x.r.get("bcs", 5) >= 7:
        t, p = f"Sample day for {c.name}", ["**Morning:** weighed hay in a slow-feed net, turnout on a dry lot", "**Midday:** " + ("a gentle walk, only if your vet agrees" if "Laminitis (ever)" in c.conds else "20-30 minutes of brisk walking, lunging or riding"),
                                          "**Evening:** weighed hay, balancer, water check"]
    else:
        work = x.a.get("work_level") in mapping.RIDDEN
        t, p = f"Sample day for {c.name}", ["**Morning:** hay, feet picked out, turnout with company", "**Afternoon:** " + ("ride or groundwork with a 10-minute warm-up and cool-down" if work else "a groom and a short walk in hand, or just more turnout"),
                                          "**Evening:** hay, water check, a look over the legs"]
    return card(t, p + ["*Keep feeding times steady from day to day.*"], src=OWN)


# =============================== BEHAVIORAL ===============================
def behavioral(x):
    c, a = x.c, x.a
    blocks = [told([("Contact with other horses", a.get("company")), ("Behaviors", _list(a.get("behaviors"))), ("Changed lately", a.get("behavior_change")), ("Lifestyle", _list(a.get("lifestyle"))), ("Turnout space", a.get("turnout_space"))])]
    train = ["Horses learn best from calm, clear, short sessions. Release the pressure or give a reward the moment your horse tries.", "**Never punish fear.** It makes the next time worse.",
             "New things frighten horses by nature. Let your horse look, step back and try again.", "Practice standing tied, lifting feet, loading and being touched all over on quiet days."]
    if c.months < 12:
        train.append(f"With a youngster like {c.name}, a few minutes a day is enough. Teach respect for space early: a playful nip is less funny at 1,000 lb.")
    busy = ["Hay in a slow-feed net makes a meal last longer.", "A window or half door with a view of other horses.", "Two or three kinds of forage in different spots.", "A treat ball or a hanging lick, if weight allows." if (x.r.get("bcs") or 5) < 7 else "A treat ball filled with hay pellets from the weighed ration."]
    blocks += pairs([x.rule("HB01"), x.rule("HB03"), x.rule("HB06"), x.rule("HB07"), x.rule("HB04"), x.rule("HB02"), x.rule("HB05"),
                     card("Training and handling", [t + (R if i == 0 else "") for i, t in enumerate(train)], src=["E23"] + OWN), card("Keep a stalled horse busy", bullets=busy, src=["E23", "E24"] + OWN)])
    if "Upset when alone" in c.beh:
        blocks += pairs([card(f"When {c.name} is left alone", ["Build up in seconds, not hours: take the other horse just out of sight, come back before your horse worries, then repeat.",
                                                                "Hay in front of your horse and a second companion help. Don't tie a panicking horse." + R], src=["E23"] + OWN)])
    ex = x.extras("HB")
    if ex:
        blocks += pairs(ex)
    blocks.append(table("Safe vs. unsafe stall and paddock", ["Safer choices", "Avoid"], [
        ["Smooth rails, electric tape or no-climb mesh with small gaps", "Barbed wire, loose wire and gaps a foot can go through"], ["Gates and latches a horse can't open", "Grain bins within reach"],
        ["Low-dust pine shavings or paper bedding", "Shavings with black walnut, and dusty straw for a horse that coughs"], ["Hay nets with small holes, hung high enough that a foot can't catch", "Loose string, baling twine and nets on the ground for shod horses"],
        ["A breakaway halter if one must stay on", "Nylon halters left on in the field"], ["Fire extinguisher, clear aisle and a lead rope on every door", "Hay stored above stalls, and trailing cords"]], ["E33", "E20"] + OWN, note="Walk the field and stall once a week with fresh eyes. {{red}}"))
    blocks.append({"type": "cta", "examples": "sudden spooking, girthiness, refusing the bit, a new habit in the stall, or not wanting to leave other horses"})
    blocks.append({"type": "reminders", "items": ["Short handling session: a few minutes, most days", "Hay net refill: so the longest gap is overnight at most", "Fence check: weekly", "Behavior notes: write down anything new and the date"]})
    blocks.append(links(["Reading your horse's body language", "Trailer loading in small steps", "Introducing two horses safely"], ["Slow-feed hay net", "Breakaway halter", "Stall mirror", "Riding helmet"]))
    intro = f"This section looks at how settled {c.name} is: company, habits, handling and a safe space. Most problem behavior has a reason, so it starts with company and pain before training."
    return intro, blocks


# =============================== HYGIENE ===============================
def hygiene(x):
    c, a = x.c, x.a
    n = lambda k, w: f"{a[k]:g} {w}" if a.get(k) not in (None, "") else None
    blocks = [told([("Last farrier visit", n("farrier_weeks", "weeks ago")), ("Shoes", a.get("shoes")), ("Feet picked out", n("hoof_picking", "days a week")), ("Last dental exam", a.get("dental_exam")), ("Grooming", n("grooming", "times a week")),
                    ("Coat & skin", _list(a.get("coat_skin"))), ("Slow to shed", a.get("slow_shedding")), ("Eyes", _list(a.get("eyes"))), ("Saddle fit check", a.get("tack_fit")), ("Fly control", a.get("fly_control")), ("Shelter", a.get("shelter"))])]
    rows = [["**Feet**", "Every day", "Pick out from heel to toe. Look for stones, heat, cracks and a bad smell."], ["**All-over check**", "Every day", "Run your hands down the legs and along the back. Look at the eyes and nose."],
            ["**Brushing**", "A few times a week", "Curry comb, stiff brush, soft brush. Soft brush only on the face and legs."], ["**Mane and tail**", "Weekly", "Fingers or a wide comb, from the ends up."],
            ["**Bath**", "Only when needed", "Warm day, horse shampoo, rinse well and dry off. Too many baths dry the skin."], ["**Stall**", "Every day", "Take out wet bedding and manure. Damp beds harm feet and lungs."],
            ["**Water buckets**", "Scrub weekly", "Rinse daily."]]
    if a.get("work_level") in mapping.RIDDEN:
        rows.append(["**Tack**", "Wipe after each ride", "Check stitching, girth and pad. Wash pads often, and don't share them."])
    blocks.append(table("Care routine", ["Task", "How often", "How"], rows, OWN + ["E08", "E34"], note="Routine frequencies are Spencera's suggestions. {{red}}"))
    healthy = ["**Dry and clean beats fancy.** Most skin trouble starts with wet, mud and shared gear.", "Give each horse its own brushes and pads.", f"A dull coat can mean worms, poor diet or illness. Tell your vet if {c.name}'s coat stays dull.",
               "A coat that sheds late or patchily in an older horse can point to PPID." if c.months >= 120 else "Rinse sweat off after work and let the coat dry before a blanket goes on."]
    vet = ["**Rubbing the mane or tail raw,** or itching that keeps your horse from eating or resting.", "**Round, scaly bald patches:** ringworm spreads to people, so wear gloves.", "**Hot, swollen lower legs with scabs** at the heels.",
           "**Red, crusty skin on white or pink areas.**", "**Any lump that is new, growing or bleeding.**", "**A wound that smells, drains or isn't closing.**"]
    blocks += pairs([x.rule("HH01"), x.rule("HH02"), x.rule("HH03"), x.rule("HH04"), x.rule("HH05"), x.rule("HH06"), x.rule("HH10"), x.rule("HH07"), x.rule("HH08"), x.rule("HH09"), x.rule("HH11"),
                     card("Healthy skin & coat", healthy, src=["E34", "E10"] + OWN if c.months >= 120 else ["E34"] + OWN), card("When skin needs a vet", vet, src=["E34", "E04"])] + x.extras("HH"))
    blocks.append({"type": "cta", "examples": "a bad smell from the foot, scabs on the heels, a rubbed tail, bad breath, or sweat marks that look uneven"})
    blocks.append({"type": "reminders", "items": ["Farrier: every 6-8 weeks", "Feet: every day", "Dental exam: every " + ("6 months" if c.months < 60 else "12 months"), "Fly gear: from the first warm days", "Water buckets: scrub weekly"]
                   + (["Saddle fit: several times a year"] if a.get("work_level") in mapping.RIDDEN else [])})
    blocks.append(links(["Picking out feet and spotting thrush", "A 10-minute grooming check", "Fitting a fly mask", "Checking saddle fit"], ["Hoof pick with brush", "Grooming kit", "Fly mask and sheet", "Waterproof turnout blanket"]))
    intro = f"This section covers {c.name}'s feet, teeth, skin, eyes, gear and shelter. It gives you a simple routine and the signs that need a farrier or a vet."
    return intro, blocks


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}


def build(c, fired, plan, areas):
    x = S(c, fired, plan)
    out = {}
    for k in areas:
        intro, blocks = BUILDERS[k](x)
        out[k] = {"intro": intro, "blocks": blocks}
    missed = [i for i in fired if i not in x.used]
    assert not missed, f"rules fired but not shown: {missed}"
    return out


def cited(secs):
    """[(area, title, sources)] for every card, table and feature shown."""
    out = []
    for k, s in secs.items():
        for b in s["blocks"]:
            if b["type"] == "cards":
                out += [(k, cd["title"], cd.get("sources") or []) for cd in b["cards"]]
            elif b["type"] in ("table", "feature"):
                out.append((k, b["title"], b.get("sources") or []))
    return out
