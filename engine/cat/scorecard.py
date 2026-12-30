"""Section layout of the cat Health Scorecard, matched to the Kitty sample scorecard ("Kitty_cat_sample_health_scorecard.docx").

Same order and structure as the dog scorecard (engine/dog/scorecard.py):
  intro -> What you told us -> Why -> fixed cards and tables -> extra rule cards -> Something specific going on?
  -> Make it easier on you -> Spencera training videos / Our Trusted & Recommended Brands.
Wording is reused from cat/rules.py where a card has a matching rule, so the personal advice stays in one place.
Fixed sections that must never disappear are listed in REQUIRED (tests check them against every cat sample report).
"""
import csv, os
from ..dog import scorecard as dog
from . import careplan, mapping

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your cat?"],
    "medical": ["Core vaccines", "Lifestyle vaccines", "Heartworm", "Joints", "Flea & tick protection", "Routine care",
                "Retrovirus and heartworm screen: FeLV, FIV and heartworm", "Breed watch list", "Key vaccines and timing", "Spay / neuter: when, and why timing matters"],
    "nutritional": ["Daily calories", "Fresh, wet or dry: pros and cons", "How much to feed: pick one", "Water", "Treats",
                    "Good treat foods vs. foods to never give", "Homemade meals", "Easy homemade toppers (count as treats)",
                    "Trusted websites for food, treats and recipes"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "Adjust activity for joint conditions and age"],
    "behavioral": ["Training", "Potty & litter box", "Toys to keep busy", "Safe vs. unsafe toys", "When home alone", "Safe collars, harnesses & leashes",
                   "Scratching", "Night-time zoomies & early wake-ups"],
    "hygiene": ["Grooming routine", "Dental care, step by step", "Healthy skin & coat", "When skin needs a vet"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"],
}

DISCLAIMER = dog.DISCLAIMER
_cap, _any, _join, _list, _age_text = dog._cap, dog._any, dog._join, dog._list, dog._age_text
pairs, card, told, links = dog.pairs, dog.card, dog.told, dog.links


def brand_picks():
    with open(os.path.join(mapping.DATA, "cat-brand-picks.csv"), newline="", encoding="utf-8") as f:
        return [r for r in csv.DictReader(f) if r.get("include", "yes") == "yes"]


class S(dog.S):
    """Everything the section builders need, on top of cat report.Ctx."""
    def __init__(self, c, fired, plan):
        super().__init__(c, fired, plan)
        self.months = c.p.get("age_months", 48)
        self.kitten = self.months < 12
        self.puppy = self.kitten
        self.senior = c.stage == "Senior"
        self.indoor = c.a.get("living") == "Indoors only" or "Indoor only" in (c.a.get("lifestyle") or [])
        self.rx = "Prescription" in mapping.diets(c.a)
        self.cats = c.r.get("cats_in_home", 1)

    def extras(self, area_prefix):
        from . import rules
        out = []
        for ru in rules.RULES:
            if ru["id"].startswith(area_prefix) and ru["id"] in self.fired and ru["id"] not in self.used:
                self.used.add(ru["id"])
                out.append(card(ru["title"], self.fired[ru["id"]]))
        return out


def _red(s):
    return s.replace(" {{red}}", "").replace("{{red}}", "")


# =============================== MEDICAL ===============================
def medical(x):
    c, a = x.c, x.a
    blocks = [told([
        ("Core vaccines", _join([f"{k} {a[f]}".lower().replace(k.lower(), k) for k, f in (("FVRCP", "vac_fvrcp"), ("Rabies", "vac_rabies"), ("FeLV", "vac_felv")) if a.get(f)])),
        ("Other vaccines given", _list(a.get("vac_lifestyle"))),
        ("Vaccine records", a.get("vaccine_records")),
        ("FeLV / FIV test", a.get("retrovirus_status")),
        ("Heartworm prevention", (a.get("heartworm") or "") + (f", {a.get('hw_months_missed')} of the last 12 months missed" if a.get("heartworm") == "Yes" and a.get("hw_months_missed") else "")),
        ("Flea prevention", a.get("flea_tick")),
        ("Last wellness exam", a.get("last_vet_visit")),
        (f"{c.fix.capitalize()} status", dog.fix_status(c, a.get("spay_neuter"))),
        ("Where your cat lives", a.get("living")),
        ("Lifestyle", _list(a.get("lifestyle"))),
        ("Conditions", _list(a.get("conditions"))),
        ("Medicines", _list(a.get("medications"))),
        ("Supplements", _list(a.get("supplements"))),
        ("Joint plan with your vet", a.get("joint_plan")),
    ])]
    core = x.rule("CM01")
    life = x.rule("CM02")
    hw = ["The American Heartworm Society recommends heartworm prevention **12 months a year for all cats, including indoor-only cats.** Mosquitoes get indoors.",
          "Heartworm works differently in cats: even 1-2 worms can damage the lungs (heartworm-associated respiratory disease, often mistaken for asthma) or cause sudden death. There is no approved treatment for cats, so prevention is the only protection. {{red}}"]
    hw += x.rule("CM04", "CM05", "CM03") or [f"Tell us whether {c.name} is on heartworm prevention to get advice for {c.him}."]
    fl = ["Indoor cats still get fleas, carried in on people, dogs or through screens. Fleas cause itching, tapeworms and, in kittens, anemia."]
    fl += x.rule("CM07", "CM06") or []
    fl += ["Use a product made for cats, prescribed or recommended by your vet. Many monthly cat products cover fleas, heartworm and some intestinal worms in one dose. {{red}}",
           "**Never use dog flea and tick products on a cat.** Many contain permethrin, which causes tremors, seizures and death in cats, even from cuddling a newly treated dog. Avoid essential-oil \"natural\" flea remedies too."]
    if _any(a.get("lifestyle"), "Harness or catio time", "Goes outside") or a.get("living") in ("Indoors and outdoors", "Mostly outdoors"):
        fl.append(f"If {c.name} walks outside on a harness or goes out in tick areas, ask your vet about tick coverage as well.")
    rc = [f"{'Wellness exam every 6 months' if x.senior else 'Annual wellness exam (every 6 months once ' + c.he + ' is a senior, around 10 years)'}, including weight, body condition, teeth, heart, and a talk about appetite, thirst, litter-box habits and behavior."]
    rc += x.rule("CM11") or []
    if x.kitten:
        rc.append("Kittens: deworming from about 2 weeks old on your vet's schedule, and stool tests in the first year.")
    else:
        rc.append("Stool tests at least once a year for intestinal worms, as your vet advises.")
    rc += [f"**Make vet visits easier:** leave the carrier out at home with a soft blanket and treats inside so it becomes a hangout, not a warning. A Cat Friendly Practice (AAFP) is set up to reduce stress.",
           "**Cats hide illness.** Changes in appetite, thirst, the size or number of litter clumps, grooming or hiding are worth a call."]
    cards = [card("Core vaccines", core), card("Lifestyle vaccines", life), card("Heartworm", hw), card("Joints", x.rule("CM08")),
             card("Flea & tick protection", fl), card("Routine care", rc),
             card("Retrovirus and heartworm screen: FeLV, FIV and heartworm", x.rule("CM15")), card("Breed watch list", x.rule("CM09"))]
    x.used.add("CM13")
    cards += x.extras("CM")
    blocks += pairs(cards)
    blocks += repro_care(x)
    blocks.append(vaccine_table(x))
    blocks.append(spay_neuter(x))
    blocks.append({"type": "cta", "examples": f"my pet has diarrhea, my pet is limping, my pet is itching a lot, my pet has behavioral issues, or whether to {c.fix} now or later"})
    rem = []
    if a.get("heartworm") == "Yes":
        rem.append("Heartworm preventive (cat product): monthly, all 12 months")
    else:
        rem.append("Heartworm preventive (cat product): monthly, all 12 months, once your vet starts it")
    rem.append("Flea preventive: monthly (often the same product)" if a.get("flea_tick") == "Yes" else "Flea preventive: monthly, once your vet picks a product")
    rem.append(f"FeLV/FIV and heartworm test (e.g. SNAP Feline Triple): {'at ' + c.his + ' next visit, then as your vet advises' if a.get('retrovirus_status') != 'Tested negative' else 'as your vet advises'}")
    rem.append("Kitten vaccine visits: every 3-4 weeks until 16 weeks old, as your vet sets" if x.kitten else "Vaccines: each due date (FVRCP, rabies" + (", FeLV" if not x.indoor else "") + ")")
    rem.append("Wellness exam: " + ("every 6 months" if x.senior else "every 12 months"))
    rem.append("Lump and body check: monthly, including vaccine sites")
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["How to apply a monthly spot-on to your cat", "Carrier training for calmer vet visits", "Monthly at-home lump and body check"],
                        ["Pet first-aid kit", "Monthly preventive reminder tags", "Trusted flea & tick and heartworm prevention products for cats"] + (["Shop fish oil and joint supplements for cats at the best price"] if not x.kitten else []) + ["Top-opening cat carrier"]))
    kind = "adult indoor cats" if x.indoor and not x.kitten else "kittens" if x.kitten else "adult cats"
    intro = (f"This section covers the care that keeps {c.name} protected and helps catch problems early. It brings together {c.his} vaccines, heartworm and flea prevention, joint care and routine check-ups, "
             f"then highlights the conditions {kind if c.p['group'] == 'Domestic' else c.his + ' breed'} {'are' if c.p['group'] == 'Domestic' else 'is'} prone to, the screening tests worth discussing with your vet, and when to {c.fix}.")
    return intro, blocks


# Heat, pregnancy and nursing care. The structure, signs and urgency are Dr. Anil's guide (23 Dec 2026), written for dogs and worded here for cats; what is
# normal in heat, and the food amounts, come from the Merck cat-owner pages (C26). Only the states the owner ticked are shown.
# The urgency bands here must match urgency.REPRO_SIGNS (tests check this).
GO, TODAY, BOOK = dog.GO, dog.TODAY, dog.BOOK
REPRO_CARE = {
    "heat": {
        "title": "Caring for {name} during heat (calling)",
        "care": ["Keep her strictly indoors and away from intact males for the whole heat. Secure doors, windows and screens.", "Don't punish the yowling: it stops when the heat ends.",
                 "Keep her normal feeding and play, with fresh water always out.", "Write down the start and end dates. Contact your vet after an accidental mating.",
                 "Ask your vet about spaying: it ends heat, unplanned litters and the risk of pyometra.", "Don't express milk during a false pregnancy."],
        "normal": [["Voice", "Loud, repeated yowling"], ["Body", "Rolling, rubbing on things, treading with the back feet, tail held to one side"],
                   ["Discharge", "None, or a trace of clear fluid. Bleeding is not normal in a cat"], ["Grooming", "More licking under the tail"], ["Behavior", "Restless, very affectionate, trying to get out"],
                   ["Appetite", "A mild, short drop"], ["Timing", "Comes back every 2-3 weeks in the breeding season"], ["False pregnancy", "Uncommon in cats: bigger teats, a little milk or nesting. It usually ends by itself in 1-3 weeks"]],
        "vet": [["Heat signs that don't stop for more than 3 weeks", BOOK], ["Any bleeding, or pus-like or foul-smelling discharge", TODAY], ["Painful, hot or swollen teats", TODAY],
                ["Fever, vomiting, a lot of thirst or a reduced appetite", TODAY], ["Heavy bleeding, severe weakness, collapse or suspected pyometra", GO]],
        "after": "**Pyometra** is a serious womb infection in unspayed cats. It can happen with no discharge you can see: watch for low energy, a poor appetite, drinking and peeing more, vomiting or a swollen belly. Get emergency care if you suspect it."},
    "pregnant": {
        "title": "Caring for {name} while she is pregnant",
        "care": ["Confirm the pregnancy with your vet.", "Feed a complete and balanced diet suitable for pregnancy and nursing (vets usually suggest a kitten food), and raise the amount gradually in late pregnancy.",
                 "Offer smaller meals more often, and unlimited fresh water.", "Encourage gentle play, as long as she is comfortable.", "Avoid calcium supplements unless your vet prescribes them.",
                 "Ask your vet before giving medicines, vaccines, flea products or dewormers.", "Keep her indoors, and away from cats outside the home in the second half of the pregnancy.",
                 "Prepare a quiet, clean and warm nesting box with low sides."],
        "vet": [["Vomiting that keeps going, or loss of appetite", TODAY], ["Abnormal or foul-smelling discharge from the vulva", TODAY], ["Past the due date your vet gave", TODAY],
                ["Strong contractions for 20-30 minutes without a kitten", GO], ["More than 2 hours between kittens when more are expected", GO],
                ["Green or black-green discharge before the first kitten", GO], ["A kitten stuck in the birth canal (don't pull it)", GO], ["Heavy bleeding, severe weakness or collapse", GO]]},
    "nursing": {
        "title": "Caring for {name} while she is nursing",
        "care": ["Feed a complete kitten or all-life-stages food, and raise the amount with the litter size and her body condition.", "Keep fresh water out at all times.",
                 "Keep the bedding clean, warm and dry.", "Check her teats every day for redness, swelling or pain.",
                 "Watch the discharge from the vulva: it should slowly decrease and never smell foul.", "Weigh the kittens every day and check that they nurse regularly. Any weight loss after the first day needs your vet."],
        "vet": [["Hot, hard, red or painful teats (possible mastitis)", TODAY], ["Fever or foul-smelling discharge (possible womb infection)", TODAY],
                ["Keeps refusing to eat or drink", TODAY], ["Little or no milk", TODAY], ["Rejecting or neglecting the kittens", TODAY],
                ["Kittens crying all the time or not gaining weight", TODAY],
                ["Heavy panting with restlessness, trembling, stiffness or seizures (possible low blood calcium)", GO], ["Heavy bleeding from the vulva, severe weakness or collapse", GO],
                ["Kittens very weak, cold, unresponsive or unable to nurse", GO]]},
}


def repro_care(x):
    out = []
    for st in x.c.repros:
        d = REPRO_CARE[st]
        cards = [card(d["title"].format(name=x.c.name), bullets=d["care"])]
        if d.get("normal"):
            cards.append(card("What is normal during heat", table={"columns": ["Sign", "What is normal"], "rows": d["normal"]}))
        out.append({"type": "cards", "cards": cards})
        out.append({"type": "table", "title": {"heat": "When to see the vet during or after heat", "pregnant": "When to see the vet during pregnancy and birth", "nursing": "When to see the vet while nursing"}[st],
                    "columns": ["Sign", "What to do"], "rows": d["vet"], "after": [d["after"]] if d.get("after") else []})
    return out


def vaccine_table(x):
    c, a = x.c, x.a
    cols = ["Vaccine", "Protects against"] + (["Kitten series"] if x.kitten else []) + ["Adult boosters"]
    rows = [
        ["**FVRCP** (core)", "Feline herpesvirus-1 and calicivirus (\"cat flu\", eye and mouth disease) and panleukopenia (feline distemper; often fatal)", "Start at 6-8 weeks; repeat every 3-4 weeks; last dose at 16 weeks or older", "A booster 6-12 months after the kitten series, then every 3 years"],
        ["**Rabies** (core; required by law in many states)", "Rabies, which is fatal and spreads to people", "One dose at 12 weeks or older (timing set by state law)", "Every 1 or 3 years, depending on the vaccine and your state or county law"],
        ["**FeLV** (core under 1 year; lifestyle for adults)", "Feline leukemia virus, spread by close contact, mutual grooming, shared bowls and bites", "2 doses, 3-4 weeks apart, from 8 weeks; test negative first", "Booster 1 year after the kitten doses; after that, every 1-2 years only for adults at risk (outdoor access, an FeLV-positive housemate). Test negative first."],
        ["**Bordetella** (lifestyle; rarely needed)", "A bacterial respiratory infection", "Only for kittens at high risk", "Only for cats at high risk, such as some boarding or shelter settings with outbreaks"],
        ["**Chlamydia felis** (lifestyle; rarely needed)", "A bacterial eye infection (conjunctivitis)", "Only in multi-cat homes with confirmed infection", "Only in multi-cat homes with confirmed infection"],
        ["**FIV** (no US vaccine)", "Feline immunodeficiency virus, spread mainly by deep bite wounds", "Not available in the US", f"Not available in the US. Prevent it by keeping cats indoors and {c.fixed} to reduce fighting."],
    ]
    if not x.kitten:
        rows = [[r[0], r[1], r[3]] for r in rows]
    paras = ["**Where shots go:** vets usually give cat vaccines low on a leg or the tail, because rarely a cancer (injection-site sarcoma) can form where a shot was given. Follow the **3-2-1 rule:** have any lump at a vaccine site checked if it's still there 3 months later, is bigger than 2 cm (about ¾ inch), or is still growing 1 month after the shot. {{red}}",
             "**Unknown history or overdue (adopted cats):** most vets give 2 doses of FVRCP 3-4 weeks apart plus rabies, and test for FeLV and FIV first.",
             "**After a shot:** mild sleepiness, a smaller appetite or a small tender lump for 1-2 days is common. **Go to an emergency vet right away** for face swelling, hives, vomiting, trouble breathing or collapse.",
             "**Keep the records** (dates and products) in the Spencera app for boarding, travel and new vets."]
    late = [n for k, n in (("vac_fvrcp", "FVRCP"), ("vac_rabies", "rabies")) if a.get(k) in ("Overdue", "Not sure")]
    if x.kitten:
        mine = "finish the kitten series (FVRCP every 3-4 weeks until at least 16 weeks, rabies at 12 weeks or older, and FeLV), then boosters about a year later"
    else:
        mine = "FVRCP every 3 years and rabies as your state and vaccine require"
        if x.indoor:
            mine += f". {_cap(c.he)} doesn't need FeLV vaccine unless {c.he} starts going outside or a new cat joins the home; test first, and test any new cat before they meet"
        else:
            mine += f". Since {c.he} goes outside or lives with other cats, ask your vet about FeLV vaccine after a negative test"
    if late:
        mine += f". {_cap(_join(late))} {'is' if len(late) == 1 else 'are'} overdue or not confirmed: book a catch-up visit"
    if a.get("vaccine_records") in ("Unknown", "Never vaccinated"):
        mine += ". With no records, your vet will likely restart the core series"
    paras.append(f"**For {c.name} ({_age_text(x.months)}{', indoor only' if x.indoor else ''}):** {mine}.")
    return {"type": "table", "title": "Key vaccines and timing",
            "intro": "Based on the 2020 AAHA/AAFP Feline Vaccination Guidelines. **Core** vaccines are recommended for every cat; **lifestyle** vaccines depend on where your cat goes and who " + c.he + " lives with. Your vet sets the exact schedule and products. {{red}}",
            "columns": cols, "rows": rows, "after": paras}


def spay_neuter(x):
    c, a = x.c, x.a
    female = a.get("sex") == "Female"
    st = a.get("spay_neuter")
    if female:
        why = "Cats can be sexually mature by about 5 months, so a kitten can come into heat, or get pregnant, sooner than most owners expect. And unlike some large dog breeds, there's no evidence that spaying a cat before maturity causes behavioral, orthopedic, cancer or other medical problems."
        own = ("**For females:** no heat cycles (in breeding season they can repeat every 2-3 weeks, with loud yowling and escape attempts), no pregnancies, and no pyometra (a life-threatening womb infection). "
               "Spaying before 6 months cuts the risk of breast cancer by about 91%, and before 1 year by about 86%; most breast tumors in cats are malignant. {{red}}")
        rows = [["Pet kitten", "By 5 months, before the first heat"], ["Shelter or rescue kitten", "Often from about 8 weeks and 2 lb, before adoption"],
                ["Adult cat not yet fixed", "Any time your vet advises; ideally not while in heat"]]
    else:
        why = "Cats can be sexually mature by about 5 months, so a kitten can start spraying, roaming and fathering litters sooner than most owners expect. And unlike some large dog breeds, there's no evidence that neutering a cat before maturity causes behavioral, orthopedic, cancer or other medical problems."
        own = "**For males:** neutering stops or greatly reduces urine spraying, roaming and fighting. Fewer fights also means fewer bite abscesses and less spread of FIV and FeLV."
        rows = [["Pet kitten", "By 5 months"], ["Shelter or rescue kitten", "Often from about 8 weeks and 2 lb, before adoption"], ["Adult cat not yet fixed", "Any time your vet advises"]]
    paras = ["**Most people don't know about this. We recommend reading this section.**",
             f"**{c.fix.capitalize()} by 5 months.** The Veterinary Task Force on Feline Sterilization recommends {c.fixing} pet cats by 5 months of age (\"Feline Fix by Five\"). The AVMA, AAHA, AAFP and the Association of Shelter Veterinarians all endorse it.",
             "**Why so early?** " + why, own]
    tbl = {"columns": ["Situation", "When to spay" if female else "When to neuter"], "rows": rows,
           "note": "Veterinary Task Force on Feline Sterilization (2016), endorsed by the AVMA, AAHA, AAFP and ASV. {{red}}"}
    after = [f"**After surgery: watch the calories.** A {c.fixed} cat needs fewer calories, but often wants to eat more, so weight creeps up. Feed for {c.his} ideal weight and weigh {c.him} monthly in the first year after surgery.",
             (f"**If you're waiting, or your cat isn't fixed:** keep {c.him} strictly indoors during heat ({c.he}'ll try hard to get out) and know the signs of pyometra (low energy, drinking more, a swollen belly, discharge). **Health risks of staying intact:** pyometra, breast tumors, unplanned pregnancy, difficult births and repeated heat cycles."
              if female else "**If you're waiting, or your cat isn't fixed:** expect an intact male to spray, roam and fight. **Health risks of staying intact:** bite wounds and abscesses, FIV and FeLV from fighting, injuries while roaming, and, rarely, testicular tumors.")]
    if c.preg:
        mine = f"{c.he} is {'pregnant or might be' if c.repro == 'pregnant' else 'nursing'}. Talk to your vet about spay timing once the kittens are weaned."
    elif st == "Spayed / Neutered":
        mine = f"{c.he} is {c.fixed}, so there's nothing to schedule. Because {c.fixed} cats burn fewer calories, keep an eye on {c.his} weight (see Nutritional)."
    elif st in ("Not Spayed / Neutered", "Scheduled"):
        mine = (f"{c.he} is not {c.fixed} yet{' (surgery scheduled)' if st == 'Scheduled' else ''}. The guideline age is **by 5 months**" + (", before the first heat" if female else "") + ". Agree the timing with your vet.")
        if x.months >= 6 and st != "Scheduled":
            mine += f" At {_age_text(x.months)} {c.he} is past that age, so book it now: {'a cat in heat can become pregnant every few weeks' if female else 'an intact male will spray, roam and fight'}."
    else:
        mine = f"Check {c.his} records, or ask your vet whether {c.he} is {c.fixed}."
    after.append(f"**For {c.name}:** {_cap(mine)}")
    after.append("*Findings come from veterinary task-force reviews and observational studies, not proof of cause. Decide the timing with your veterinarian.*")
    return {"type": "feature", "title": "Spay / neuter: when, and why timing matters", "paras": paras, "tables": [tbl], "after": after}


# =============================== NUTRITIONAL ===============================
def _fmt(v):
    return f"{v:,.0f}" if isinstance(v, (int, float)) and v >= 100 else f"{v:g}"


def nutrition(x):
    c, a, n = x.c, x.a, x.n
    rx = x.rx
    food = " ".join(v for v in (a.get("food_brand"), a.get("food_product")) if v)
    food2 = " ".join(v for v in (a.get("food2_brand"), a.get("food2_product")) if v) if a.get("second_food") == "Yes" else ""
    q = lambda k, u: f"{a.get(k)} {a.get(u)}" if a.get(k) else None
    blocks = [told([
        ("Diet", _list(mapping.diets(a))),
        ("Prescription diet", a.get("rx_diet_type")),
        ("Current food", food),
        ("Amount fed", q("food_quantity", "food_units")),
        ("Second food", food2),
        ("Second food amount", q("food2_quantity", "food2_units") if food2 else None),
        ("How food is given", a.get("feeding_method")),
        ("Weight", f"{c.weight} lb" if c.weight else None),
        ("Body condition", None if c.preg else mapping.bcs_text(a)),
        ("Ribs, waist, belly", _join([a[k] for k, _ in mapping.BCS_QUESTIONS if a.get(k)])),
        ("Appetite", a.get("appetite")),
        ("Treats a day", a.get("treats")),
        ("Label says complete and balanced", a.get("complete_balanced")),
    ])]
    cal = x.rule("CN01")
    if not cal:
        cal = [r[2].replace(" {{red}}", "") for r in x.plan_rows("Daily calorie target")] or ["Add body condition and weight to get a calorie target."]
        cal = ["**No calorie number for " + c.name + ".** " + " ".join(cal)]
    x.used.add("CN02")
    if n and not c.preg and not rx:
        nut = card("Daily nutrient minimums",
                   ["Grams (g), milligrams (mg) and IU are the units printed on every US pet food label, so they stay as-is.",
                    "Cats are obligate carnivores. They must get taurine, arachidonic acid and ready-made vitamin A from animal-based food, so **never feed dog food or a vegan diet**."],
                   table={"columns": ["Nutrient", "Per 1,000 kcal", f"{c.name} / day", "Unit"],
                          "rows": [[r["name"], " / ".join(_fmt(v) for v in r["per_1000"]) if isinstance(r["per_1000"], tuple) else _fmt(r["per_1000"]),
                                    " / ".join(_fmt(v) for v in r["daily"]) if isinstance(r["daily"], tuple) else _fmt(r["daily"]), r["unit"]] for r in n["nutrients"]]},
                   note=f"AAFCO adult-maintenance minimums for cats, scaled to {c.name}'s daily calories. Canned food needs more taurine because canning lowers how much the cat absorbs. "
                        "Any food labeled \"complete and balanced for adult maintenance\" (AAFCO) already meets these, so there's no need to add vitamins or minerals."
                        if not x.kitten else f"Growing kittens need more protein, fat, calcium and phosphorus per calorie than adults. Choose a food labeled **complete and balanced for growth**; it already meets these minimums, so don't add vitamins or calcium.")
    else:
        nut = None
    blocks += pairs([card("Daily calories", cal), nut])
    w = x.rule("CN06")
    if w:
        blocks.append({"type": "cards", "cards": [card("Weight", w)]})
    choose = [f"**{r[0]}:** {r[1]}. {_red(r[2])}".strip() for r in x.plan_rows("Recommended nutrition")]
    sup = [f"**{r[0]}:** {r[1]}. {_red(r[2])}".strip() for r in x.plan_rows("Supplements")]
    food_card = card("Choosing a food", (x.rule("CN04") or []) + (x.rule("CN03") or []), bullets=choose)
    blocks += pairs([food_card, card("Supplements", bullets=sup) if sup else None])
    blocks.append({"type": "table", "title": "Fresh, wet or dry: pros and cons", "columns": ["Type", "Pros", "Cons"], "rows": [
        ["**Fresh / gently cooked**", "Very tasty; high moisture; minimally processed; pre-portioned packs make calorie control easy", "Most expensive; needs fridge or freezer space; short shelf life; check that it's labeled complete and balanced for cats (AAFCO)"],
        ["**Wet (canned or pouch)**", "About 75-80% water, which supports hydration and bladder health; fewer calories per bite, which helps weight loss; tasty for picky eaters", "Costs more per calorie than dry; spoils once opened (cover and refrigerate, use within about 3 days); can be messy"],
        ["**Dry (kibble)**", "Lowest cost; easy to store and measure; works in puzzle feeders and timed feeders", "Calorie-dense and easy to overfeed, especially when left out all day; only about 10% water; most kibble doesn't clean teeth (only VOHC-accepted dental diets do)"],
        ["**Raw (frozen or freeze-dried)**", "Very tasty; some owners prefer short ingredient lists", "Can carry Salmonella, Listeria and E. coli that sicken cats and people; raw pet foods and raw milk have been linked to H5N1 bird flu deaths in cats since 2024; the AVMA discourages feeding raw {{red}}"]],
        "note": "Many vets suggest feeding cats at least some wet food for the extra water. A mix of wet and measured dry works well."})
    blocks.append(feeding_table(x, rx))
    blocks += pairs([card("Water", water(x)), card("Treats", treats(x))])
    blocks.append({"type": "table", "title": "Good treat foods vs. foods to never give", "columns": ["Good choices (plain, in tiny pieces)", "Approx. kcal", "Never give (toxic or dangerous)"], "rows": [
        ["Plain cooked chicken or turkey breast, no skin", "about 10 per Tbsp, shredded", "**Lilies** (Easter, tiger, Asiatic and day lilies): any part, even pollen or vase water, causes kidney failure. Not a food, but the top cat poison to know."],
        ["Plain cooked salmon or white fish, bones removed", "about 10 per tsp, flaked", "**Onions, garlic, chives, leeks** (raw, cooked or powdered, including broth and baby food made with them)"],
        ["Single-ingredient freeze-dried meat or fish treats", "about 1-3 each (check bag)", "**Grapes and raisins; chocolate, coffee, caffeine**"],
        ["Plain cooked egg, scrambled with no butter or salt", "about 7 per tsp", "**Alcohol** and raw yeast bread dough"],
        ["Plain canned pumpkin (not pie filling)", "about 2 per tsp", "**Milk, cream and most cheese:** many adult cats are lactose intolerant"],
        ["Lickable puree treat (tube)", "about 6-7 per tube (check pack)", "**Raw fish, raw meat and raw eggs:** bacteria; raw fish also destroys vitamin B1"],
        ["Crunchy cat treats", "about 1-2 each (check bag)", "**Tuna packed for people** as a regular meal (not balanced) and **dog food** (too little taurine)"],
        ["Cat grass (oat or wheat grass) to nibble", "almost none", "**Cooked bones, fat trimmings,** and string or twine from roasts"],
        ["Small pieces of plain cooked shrimp, shell removed", "about 5 each", "**Xylitol, human medicines** (especially acetaminophen/Tylenol and ibuprofen), essential oils and liquid potpourri"]],
        "note": f"Calories are approximate values for plain foods. If {c.name} eats, licks or chews something on the \"never\" list, call your vet or the ASPCA Animal Poison Control Center at (888) 426-4435 (a fee may apply) right away; don't wait for symptoms."})
    if rx:
        blocks += pairs([card("Homemade meals", [f"{c.name} is on a prescription diet, so skip homemade meals unless your vet or a board-certified veterinary nutritionist designs one for {c.his} condition. Extra foods can undo what the diet is doing."]),
                         card("Easy homemade toppers (count as treats)", ["Ask your vet before adding any topper. If they agree, a spoon of the wet version of the same prescription diet is the safest way to make meals more exciting."])])
    else:
        t = n["treat_kcal"] if n else 0
        budget = f"the {t}-kcal treat budget" if t else "the treat budget"
        blocks += pairs([card("Homemade meals", homemade(x)),
                         card("Easy homemade toppers (count as treats)", [f"These aren't full meals. A small topper can tempt a picky eater or add water, as long as it stays within {budget}."],
                              bullets=["**Chicken sprinkle:** 1 Tbsp shredded plain cooked chicken breast. About 10 kcal.",
                                       "**Salmon flakes:** 1 tsp plain cooked salmon, bones removed. About 10 kcal.",
                                       "**Egg crumble:** 1 tsp plain scrambled egg (no butter, milk or salt). About 7 kcal.",
                                       "**Water boost:** 1-2 Tbsp warm water, or homemade unsalted chicken broth with no onion or garlic, stirred into wet food. Under 5 kcal.",
                                       "**Broth ice cubes:** the same broth frozen in an ice-cube tray, to lick on warm days. Under 5 kcal per cube."],
                              note="When you add a topper, cut treats that day by the same calories. {{red}} Spencera's recipe content needs vet-panel and legal sign-off before launch.")])
    blocks.append({"type": "table", "title": "Trusted websites for food, treats and recipes", "columns": ["Website", "Use it for"], "rows": [
        ["[BalanceIT.com](https://balanceit.com)", "Free homemade recipe builder, run by a board-certified veterinary nutritionist, plus the supplement to balance recipes"],
        ["[ACVN directory (acvn.org)](https://acvn.org)", "Find a board-certified veterinary nutritionist; many offer remote consults"],
        ["[PetDiets.com](https://petdiets.com)", "Custom homemade-diet consults from veterinary nutritionists"],
        ["[Tufts Petfoodology](https://petfoodology.org)", "Plain-language, evidence-based articles on pet food, treats and home cooking"],
        ["[Cornell Feline Health Center](https://www.vet.cornell.edu/departments-centers-and-institutes/cornell-feline-health-center)", "Cat-specific articles on feeding, weight, water and common diseases"],
        ["[Indoor Pet Initiative (Ohio State)](https://indoorpet.osu.edu)", "Feeding, puzzle feeders and enrichment ideas for indoor cats"],
        ["[WSAVA Global Nutrition Toolkit](https://wsava.org/global-guidelines/global-nutrition-guidelines/)", "How to choose a pet food; body-condition and calorie tools"],
        ["[AAFCO: Talks Pet Food](https://talkspetfood.aafco.org)", "How to read a pet food label and what \"complete and balanced\" means"],
        ["[ASPCA Animal Poison Control](https://www.aspca.org/pet-care/animal-poison-control)", "Foods and plants that are toxic to cats (including lilies), and an emergency hotline"]]})
    x.used.update({"CN05", "CN07", "CN08"})
    extras = x.extras("CN")
    if extras:
        blocks += pairs(extras)
    blocks.append({"type": "cta", "examples": "a sudden change in appetite or thirst, not eating for more than a day, vomiting or hairballs after a food change, or how fast your cat should lose weight"})
    rem = []
    if x.overweight and not x.kitten and not c.preg:
        tgt = f" until {c.he} reaches about {n['ideal_weight_lb']} lb" if n else ""
        rem.append(f"Weigh-in: every 2-4 weeks{tgt}, then monthly")
    elif x.kitten:
        rem.append("Weigh-in: every week while growing")
    if not c.preg and not x.kitten and mapping.bcs(a)[0] in (4, 5):
        rem.append("Body check: ribs, waist and belly, once a month")
    rem += ["Measured meals: 2-4 times a day (or set the timed feeder)", "Fresh water and bowl or fountain wash: daily; fountain filter as the maker advises", "Food reorder: when about a week of food is left"]
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Measuring your cat's food with a kitchen scale", "Body condition check: is my cat at ideal weight?", "Switching from free-feeding to measured meals", "Making water more tempting for cats"],
                        ["Spencera measuring cup set", "Digital kitchen scale (grams)", "Cat water fountain", "Puzzle feeder for cats", "Timed automatic feeder"]))
    intro = (f"This section looks at what {c.name} needs to eat and drink, and keeps it simple. It begins with {c.his} total daily calories and the daily nutrient minimums behind them. "
             "It then compares fresh, wet and dry food, and turns the numbers into practical choices: how much of each food to feed, trusted brands to consider, "
             "and guidance on water, treats and safe homemade options.")
    return intro, blocks


def _pick_row(picks, brand, recipe):
    for p in picks:
        if p["brand"].lower() in (brand or "").lower() and (p["recipe"].lower() in (recipe or "").lower() or (recipe or "").lower() in p["recipe"].lower()):
            return p
    return None


def feeding_table(x, rx):
    c, a, n = x.c, x.a, x.n
    picks = brand_picks()
    meal = n["meal_kcal_exact"] if n else None
    foods = [(a.get("_food") or {}).get("row"), (a.get("_food2") or {}).get("row") if a.get("second_food") == "Yes" else None]
    dry = next((f for f in foods if f and f.get("kcal_per_cup")), None)
    wet = next((f for f in foods if f and f.get("kcal_per_can")), None)
    can_k = float(wet["kcal_per_can"]) if wet else 90.0

    def amounts(kcup, kkg):
        if not meal or x.kitten:
            return ("Use the bag's kitten chart" if x.kitten else "-"), "-"
        only = f"**{meal / kcup:.2f}** cup ({round(meal / kkg * 1000) if kkg else '-'} g)"
        rest = meal - can_k
        withcan = f"**{rest / kcup:.2f}** cup ({round(rest / kkg * 1000) if kkg else '-'} g) + 1 can" if rest > 0 else "-"
        return only, withcan

    def cans(k):
        return f"{meal / k:.1f} cans (wet only)" if meal and not x.kitten else ("Use the can's kitten chart" if x.kitten else "-")

    rows = []
    if dry:
        kcup = float(dry["kcal_per_cup"])
        kkg = float(dry["kcal_per_kg"]) if dry.get("kcal_per_kg") else None
        only, withcan = amounts(kcup, kkg)
        pr = _pick_row(picks, dry["brand"], dry["product"])
        rows.append([f"{dry['brand']} **(current dry food)**", f"{dry['product']}", "Dry", f"{int(kcup)} / cup", only, withcan, pr["budget"] if pr else "-"])
    for p in picks:
        if dry and p["brand"] == dry["brand"] and (p["recipe"] in dry["product"] or dry["product"] in p["recipe"]):
            continue
        if p["type"] == "Fresh":
            only = f"Order for **{n['total_kcal']:,} kcal/day**" if n else "Set by your vet's plan"
            rows.append([p["brand"], p["recipe"], p["type"], "Pre-portioned", only, "-", p["budget"]])
            continue
        if p["type"].startswith("Wet"):
            if not (wet and p["brand"] == wet["brand"]):
                k = float(p["kcal_per_can"])
                rows.append([p["brand"], p["recipe"], p["type"], f"{int(k)} / can", cans(k), "-", p["budget"]])
            continue
        if p["kcal_per_cup"] and p["kcal_per_kg"]:
            kcup, kkg = float(p["kcal_per_cup"]), float(p["kcal_per_kg"])
            only, withcan = amounts(kcup, kkg)
            rows.append([p["brand"], p["recipe"], p["type"], f"{int(kcup)} / cup", only, withcan, p["budget"]])
    if wet:
        k = float(wet["kcal_per_can"])
        only = cans(k)
        pr = _pick_row(picks, wet["brand"], wet["product"])
        rows.append([f"{wet['brand']} **(current wet food)**", wet["product"], "Wet, 3 oz can" if "3" in (wet.get("variant") or "") else (wet.get("variant") or "Wet"), f"{int(k)} / can", only, "-", pr["budget"] if pr else "-"])
    if rx:
        intro = f"{c.name} is on a prescription diet, so feed the amount your vet set. The brands below are for reference only; don't switch without your vet."
    elif x.kitten:
        intro = (f"Kittens' portions change every few weeks, so use the kitten feeding chart on the bag or can and weigh {c.name} every week. Feed 3-4 small meals a day until about 6 months, then 3. Pick a food made for kittens or for all life stages.")
    elif n:
        intro = (f"Amounts give {c.name} {c.his} meal calories ({n['meal_kcal']:,} kcal; treats are on top, up to {n['treat_kcal']:,} kcal). For cats, a kitchen scale in grams is more accurate than a cup. "
                 "Split into 2-4 small meals, or use a timed feeder or puzzle feeder.")
    else:
        intro = "We can't set amounts without a calorie target. Pick a food from the list and follow the label's chart with your vet's advice."
    note = ("Calories come from the brand or retailer label. Labels change, so always check the bag or can. Switch foods gradually over 7-10 days; cats can refuse a sudden change, and a cat that stops eating is at risk (see Weight). "
            + ("The \"1 can wet\" column uses your wet food's calories." if wet else "The \"1 can wet\" column assumes a 3 oz can of about 90 kcal; check your can.")
            + " Naming brands needs a \"no paid placement / partner\" disclosure before launch. {{red}}")
    return {"type": "table", "title": "How much to feed: pick one", "intro": intro,
            "columns": ["Brand", "Recipe", "Type", "kcal", "Dry only / day", "With 1 can wet / day", "Budget"], "rows": rows, "note": note}


def water(x):
    c, n = x.c, x.n
    base = n["water_floz"] if n else round((c.weight or 10) * 0.9)
    up = n["water_upper_floz"] if n else round(c.weight or 10)
    cups = "just over 1 cup" if 8 < base <= 12 else f"about {base / 8:.1f} cups"
    out = [f"**How much:** about **{base:g}** fl oz ({cups}) a day from all sources. Each 3 oz can of wet food supplies about 2 fl oz of it. The upper end is about {up} fl oz.",
           f"**Make it tempting:** cats have a low thirst drive. Try a cat water fountain (many cats prefer moving water), wide shallow bowls so {c.his} whiskers don't touch the sides, and 2-3 water stations away from {c.his} food and litter box.",
           "**Add water to food:** stir 1-2 tablespoons of warm water into wet food.",
           "**Keep it fresh:** refill and wash bowls daily. Stainless steel, glass or ceramic bowls are easiest to keep clean; clean fountain filters as the maker advises.",
           f"**Call your vet** if {c.he} suddenly drinks or pees more (bigger or more litter clumps). It can be an early sign of kidney disease, diabetes or an overactive thyroid. {{{{red}}}}",
           f"**Go to an emergency vet right away** if {c.name} strains to pee, even if some comes out{', because male cats are the most likely to block' if c.a.get('sex') == 'Male' else ''}. A urinary blockage can be fatal within a day or two."]
    return out


def treats(x):
    c, n = x.c, x.n
    if x.rx:
        return ["On a prescription diet, ask your vet which treats are allowed; many vets suggest pieces of the diet itself or the matching prescription treats."]
    out = []
    t = n["treat_kcal"] if n else 0
    if n:
        out.append(f"**Budget:** up to **{t:,}** kcal a day (10% of {c.his} calories). Treats, toppers and licks from your plate all count.")
    else:
        out.append("**Budget:** treats should stay under 10% of daily calories. Treats, toppers and licks from your plate all count.")
    out += x.rule("CN05") or []
    out += ["Cats don't need fruit or vegetables, and they can't taste sweet. Use tiny bits of plain cooked meat or fish, or single-ingredient freeze-dried meat treats.",
            "Break treats into very small pieces. Cats care more about how many treats they get than how big they are.",
            "Use treats for training, carrier practice, brushing and the end of play time."]
    if n:
        if t >= 14:
            bits = max(2, int((t - 10) / 2) - 1)
            out.append(f"**Sample day within budget (about {bits * 2 + 10} kcal):** {bits} small freeze-dried chicken bits for training (about 2 kcal each; check the bag) + 1 tablespoon of shredded plain cooked chicken on dinner (about 10 kcal).")
        else:
            out.append(f"**Sample day within budget (about {max(4, t - 2)}-{t} kcal):** 2-3 tiny freeze-dried bits (about 2 kcal each; check the bag).")
    return out


def homemade(x):
    c = x.c
    return ["**Most online and cookbook recipes are not balanced.** A UC Davis study of 114 homemade cat-food recipes (JAVMA, 2019) found that none of the 94 recipes that could be analyzed met all of a healthy adult cat's essential nutrient needs, and some called for ingredients toxic to cats, such as garlic and onion. {{red}}",
            "**Cats are less forgiving than dogs.** A diet short on taurine can cause heart failure and blindness, and calcium and vitamins have to be exactly right.",
            f"**Safest path:** get a recipe made for {c.name} by a **board-certified veterinary nutritionist**, or build one in **BalanceIT**, which veterinarians recommend.",
            "**A balanced cat recipe always includes:** a cooked animal protein as the main ingredient (chicken thigh, turkey, fish or eggs), some fat, a calcium source, **and a vitamin-mineral supplement with taurine made for cats.** Carbohydrates are optional and kept small.",
            "**Follow it exactly.** Weigh ingredients on a kitchen scale and don't swap ingredients or skip the supplement without asking the nutritionist.",
            "Cook meat, fish and eggs thoroughly, use no salt, onion, garlic or seasoning, refrigerate portions for up to 3 days and freeze the rest.",
            "Plan vet rechecks 2-3 times a year (weight, body condition, and blood work if your vet advises)."]


# =============================== ACTIVITY ===============================
def activity(x):
    c, a = x.c, x.a
    t = x.s.get("activity_target_min") or 30
    brachy = c.p.get("brachycephalic") == "yes"
    blocks = [told([("Activity level", a.get("activity_level")), ("Minutes of play a day", a.get("activity_minutes")), ("Where your cat lives", a.get("living")),
                    ("Body condition", None if c.preg else mapping.bcs_text(a)), ("Conditions", _list(a.get("conditions")))])]
    how = x.rule("CA01") or [f"Adult cats do best with 2-3 play sessions of 10-15 minutes a day (about {t} minutes in total), plus things to climb and watch in between. {{{{red}}}}"]
    how.append("Cats move in short bursts, so each of these counts as **one session**:")
    equiv = ["5-10 min of wand-toy chasing (the \"hunt\")", "10 min of food-puzzle foraging for part of a meal", "5-10 min of clicker or trick training",
             "10-15 min of supervised harness or catio time, only if " + c.he + " enjoys it"]
    if brachy:
        equiv = ["5 min of gentle wand-toy play", "10 min of food-puzzle foraging for part of a meal", "5 min of clicker or trick training"]
    preg = c.repro in ("pregnant", "nursing")
    if preg:   # activity drops in pregnancy and nursing: gentle-movement advice replaces the target and the sample day
        blocks += pairs([card("How much", x.rule("CA06") or [], bullets=PREG_EQUIV), card("Practical ways to do it", [], bullets=preg_ideas(x))])
        blocks.append({"type": "cards", "cards": [sample_day_preg(x)]})
    else:
        blocks += pairs([card("How much", how, bullets=equiv), card("Practical ways to do it", [], bullets=practical(x, brachy))])
        blocks.append({"type": "cards", "cards": [sample_day(x, t, brachy)]})
    ex = x.extras("CA")
    if ex:
        blocks += pairs(ex)
    blocks.append(joint_table(x))
    blocks.append({"type": "cta", "examples": "not jumping up anymore, stiffness after rest, sudden low energy, or open-mouth breathing after play"})
    blocks.append({"type": "reminders", "items": ["Morning and bedtime play sessions at set times", "Puzzle-feeder portion: daily", "Toy rotation: weekly", "Weekend: a new box or paper bag" + ("" if brachy else ", or harness time")]})
    blocks.append(links(["Wand-toy play that feels like a real hunt", "Puzzle feeders for cats: getting started", "Harness training your cat, step by step"],
                        ["Wand toy with feather and bird lures", "Puzzle feeder for cats", "Sturdy cat tree with a window perch", "Pet steps or ramp (for older cats)"]))
    intro = (f"This section aims to give {c.name} the right amount of activity, with insights tailored to {c.his} age{', weight' if x.overweight else ''}{' and joints' if c.p.get('joint_risk') else ''}{' and indoor life' if x.indoor else ''}, "
             f"and practical options that fit into a busy day. It starts with how much play {c.he} needs, offers easy ways to reach it and a sample day, then shows how to adjust activity safely as {c.his} needs change.").replace(", and indoor", " and indoor")
    if preg:
        intro += f" While {c.he} is {'pregnant' if c.repro == 'pregnant' else 'nursing'} it focuses on gentle, safe movement, and activity is not scored until the kittens are weaned."
    return intro, blocks


PREG_EQUIV = ["Short, gentle play with a wand toy, only if she wants it", "A food puzzle for part of a meal", "Low steps or a ramp to favorite spots", "Plenty of rest"]


def preg_ideas(x):
    c = x.c
    out = ["Let her choose: stop when she walks away.", "Warm, quiet resting spots at floor level, and a window perch she can reach with a low step.",
           "Keep her indoors, with doors and windows secured."]
    if c.repro == "nursing":
        out.insert(0, "Play near the nest, so she is never far from the kittens.")
    else:
        out.append("No high jumps or rough games.")
    return out


def sample_day_preg(x):
    c = x.c
    if c.repro == "nursing":
        paras = ["**Morning:** a few minutes of gentle wand play if she wants it, then breakfast near the kittens",
                 "**Daytime:** rest with the kittens; a quiet window perch within easy reach",
                 "**Evening:** 5-10 min of calm play or petting, then a small meal",
                 f"*Rest is part of the plan. Go to a vet now if {c.he} pants heavily and is restless, trembling or stiff.*"]
        return card(f"Sample day for {c.name} (while nursing)", paras)
    paras = ["**Morning:** 5 min of gentle wand-toy play before breakfast",
             "**Daytime:** rest, a window perch with a low step, and part of a meal in a food puzzle",
             "**Evening:** 5-10 min of gentle play or a cuddle, then a small meal",
             f"*Stop whenever {c.he} seems tired. See the vet table in the Medical section for signs that can't wait.*"]
    return card(f"Sample day for {c.name} (while pregnant)", paras)


def practical(x, brachy):
    c = x.c
    out = [f"Move a wand toy like prey: along the floor, under a blanket, around corners, then let {c.him} catch it.",
           f"End every session with a catch and a small treat or meal (hunt, catch, eat). It satisfies {c.him} and helps {c.him} settle.",
           f"Feed part of {c.his} dry food in a puzzle feeder, or hide small portions around the house.",
           "Add vertical space: a tall, sturdy cat tree or wall shelves near a window.",
           f"A window perch with a bird feeder outside gives {c.him} daytime entertainment.",
           f"Laser pointers: always finish on a real toy {c.he} can catch, or {c.he} can get frustrated."]
    if x.kitten:
        out.insert(0, "Use wand toys and kicker toys, never your hands or feet, so " + c.he + " learns gentle play.")
    if brachy:
        out = out[:3] + ["Keep it gentle and short in warm rooms: flat-faced cats overheat easily."]
    return out


def sample_day(x, t, brachy):
    c = x.c
    if x.kitten:
        paras = ["**Morning:** 5-10 min wand-toy play, then breakfast.", "**Daytime:** naps (kittens sleep a lot), a window perch and 1-2 rotated toys.",
                 "**Evening:** 10 min of play + 5 min of clicker training (come when called).", "**Bedtime:** 5-10 min of hunt-and-catch play, then the last small meal.",
                 "*Stop before " + c.he + " gets overtired, and keep windows secured and blind cords out of reach.*"]
        return card(f"Sample day for {c.name}", paras)
    morn, eve, bed = (10, 15, 10) if t >= 30 else (5, 10, 5)   # as in the Kitty sample: 10 + 15 + 10 = 35 min for a 30-minute target
    total = morn + eve + bed
    paras = [f"**Morning:** {morn} min wand-toy play before breakfast, then part of breakfast in a puzzle feeder",
             "**Daytime:** window perch, a few hidden kibble portions, and one rotated toy left out while you're away",
             f"**Evening:** {eve - 5} min play + 5 min clicker training (high-five, come when called)",
             f"**Bedtime:** {bed} min hunt-and-catch play, then {c.his} last small meal." + (" This helps stop 3 a.m. zoomies." if "Have night-time zoomies or wake you early" in (x.a.get("cat_behaviors") or []) else ""),
             f"*Short, frequent sessions beat one long one. Stop and call your vet if {c.he} pants or breathes with {c.his} mouth open after play; that's unusual in cats.*"]
    return card(f"Sample day for {c.name} ({total} min)", paras)


def joint_table(x):
    c = x.c
    rows = [["**Overweight cat**" + (f" (like {c.name})" if x.overweight else ""), "Short 2-5 min play bursts several times a day; ground-level chase games; add a minute or two a week. Weight loss alone often eases joint pain.", "Expecting long sessions right away; crash diets (see Nutritional)"],
            ["**Kitten** (under 1 year)", "Lots of short play, climbing toys and interactive play that teaches gentle play", "Using hands and feet as toys (teaches biting and scratching); open windows without secure screens; dangling blind cords"],
            ["**Arthritis diagnosed, or senior** (about 10+)", "Gentle floor-level wand play; steps or ramps to favorite spots; a low-sided litter box; food, water and litter box on the floor " + c.he + " lives on; a warm, padded bed; pain control from your vet", "Tall cat trees with no steps; high-sided or top-entry litter boxes; human pain medicines (deadly to cats)"],
            ["**After surgery or injury**", f"Follow your vet's rest plan; confine {c.him} to one room with no high perches", f"Jumping, stairs and rough play until your vet clears {c.him}"],
            ["**Signs of hidden joint pain** (any age)", f"Tell your vet if {c.he} hesitates before jumping, jumps up in stages, stops grooming {c.his} lower back, pees just outside the box, or is grumpy when touched", "Waiting for a limp; cats with arthritis rarely limp"],
            ["**Indoor-only cat in a small home**", "Vertical space, window perches, toy rotation, puzzle feeders, harness training or a catio", "Unsupervised outdoor roaming (traffic, fights, FeLV and FIV, wildlife)"]]
    if c.p.get("joint_risk"):
        rows.insert(2, [f"**{c.p['display_breed']}** (joint-risk breed)", "Keep lean, low-impact play, steps to furniture, and a joint check at each yearly exam", "High jumps and rough landings; letting weight creep up"])
    mine = []
    if x.overweight:
        mine.append("build up slowly while " + c.he + " loses weight")
    if x.senior:
        mine.append("keep play gentle and add steps to favorite spots")
    if x.kitten:
        mine.append("use wand toys, not hands, and keep windows secure")
    if c.p.get("joint_risk"):
        mine.append(f"as a {c.p['display_breed']}, ask your vet about a joint plan")
    if not mine:
        mine.append("keep play steady from day to day")
    note = (f"*Why lean matters: in a study of cats seen at US veterinary practices (Scarlett & Donoghue, JAVMA 1998), obese cats were about 4 times as likely to develop diabetes and about 5 times as likely to need vet care for lameness.* {{{{red}}}} "
            f"**For {c.name}:** {_join(mine)}. See your vet if {c.he} hesitates before jumping, is stiff after rest, or stops using the litter box. *Spencera doesn't diagnose joint disease.*")
    return {"type": "table", "title": "Adjust activity for joint conditions and age",
            "intro": "For cats with, or at risk of, joint problems, the goal shifts to **gentle, low-impact movement every day** and making it easy to reach the places " + c.he + " loves. Arthritis is common in cats of every age, and cats hide it well.",
            "columns": ["Condition or stage", "Do", "Avoid"], "rows": rows, "note": note}


# =============================== BEHAVIORAL ===============================
def behavioral(x):
    c, a = x.c, x.a
    beh = [b for b in (a.get("cat_behaviors") or []) if b != "None"]
    hrs = x.r.get("hours_alone", 0)
    blocks = [told([("Training", a.get("training_level")), ("Comfortable in a carrier", a.get("carrier_trained")), ("Cats in the home", a.get("cats_in_home")), ("Litter boxes", a.get("litter_boxes")),
                    ("Hours alone a day", a.get("hours_alone")), ("Behaviors", _list(beh)), ("Lifestyle", _list(a.get("lifestyle")))])]
    tr = ["Cats learn with rewards too. Teach come when called (shake the treat bag), sit, high-five and \"go to your mat\" in 2-5 min sessions with tiny treats or a clicker."]
    tr += x.rule("CB10") or []
    tr.append("**Carrier training:** leave the carrier out with a soft blanket, feed treats inside it, and close the door for a few seconds at a time. Vet visits get much easier.")
    tr += x.rule("CB08") or []
    tr.append(f"**Handling practice:** touch {c.his} paws, lift {c.his} lip and hold for a second, then treat. It sets up easy nail trims and tooth brushing.")
    tr.append("**Never hit, yell or use a water spray bottle.** Cats learn to fear you, not to stop the behavior.")
    tr += x.rule("CB04") or []
    n_boxes = x.r.get("litter_boxes")
    pot = (x.rule("CB01") or [f"**Number of boxes:** one per cat, plus one. For {x.cats} cat{'s' if x.cats != 1 else ''} that means {x.cats + 1}; put them in different rooms."])
    pot += [f"**Size:** at least 1½ times {c.his} length (nose to base of tail). Many cats prefer uncovered boxes.",
            "**Litter:** unscented, clumping, about 2 inches deep. Scoop at least daily; empty and wash the box with mild unscented soap every 1-2 weeks.",
            "**Location:** quiet and easy to reach, away from food, water and noisy machines; one on each floor."]
    if x.senior or "Arthritis/joint" in (a.get("conditions") or []):
        pot.append("**Older or stiff cats:** use a low-sided box so it's easy to step into.")
    pot += x.rule("CB05") or ["Peeing or pooping outside the box is often medical (bladder inflammation, crystals, arthritis), so see your vet before treating it as behavior. A cat straining to pee, even if some comes out, needs an emergency vet right away."]
    blocks += pairs([card("Training", tr), card("Potty & litter box", pot)])
    toys = ["Keep 3-4 toys out and **rotate them weekly** so they stay new.",
            "Mix \"hunt\" toys you play with together (wand toys, put away afterward) with solo toys: kicker toys, crinkle balls, ball-in-track toys and puzzle feeders.",
            "Catnip or silvervine can perk up play. Not every cat responds, and that's normal.",
            "Cardboard boxes and paper bags with the handles cut off are free favorites."]
    blocks.append({"type": "cards", "cards": [card("Toys to keep busy", toys)]})
    blocks.append({"type": "table", "title": "Safe vs. unsafe toys", "columns": ["Safer choices", "Avoid"], "rows": [
        ["Wand toys, used with you and put away after play", "**String, yarn, ribbon, thread, dental floss and tinsel:** if swallowed they can cut through the intestines. Never pull a string from a cat's mouth or bottom; see a vet."],
        ["Kicker toys and toy mice without glued-on eyes or bells", "Small parts that come off: bells, plastic eyes, loose feathers and pompoms"],
        ["Balls too big to swallow; ball-in-track toys", "Rubber bands, hair ties, bottle caps and milk-jug rings"],
        ["Puzzle feeders and treat balls", "Plastic bags and bags with handles (suffocation and strangling)"],
        ["Cardboard scratchers and boxes", f"Laser pointers on their own (always end on a real toy {c.he} can catch)"],
        ["Crinkle balls and catnip toys (check for tears)", "Your hands and feet as toys (teaches biting and scratching)"]], "note": "Throw a toy away once it's torn or has loose parts."})
    alone = ["Most healthy adult cats are fine alone for a workday. For trips, have someone visit at least once a day; don't leave a cat more than 24 hours without a check.",
             f"Leave a window perch, a puzzle feeder with part of {c.his} food, and 1-2 rotated toys.",
             f"Leave a worn T-shirt or blanket with your scent in {c.his} bed, and the radio on low if {c.he} likes it.",
             f"A timed automatic feeder keeps meals on schedule (and helps stop early-morning wake-ups).",
             "A synthetic feline pheromone diffuser helps some cats feel calmer."]
    alone += (x.rule("CB02") or []) + (x.rule("CB03") or [])
    alone.append("Signs of stress include overgrooming, hiding, peeing outside the box and not eating. Call your vet if you see them.")
    blocks.append({"type": "cards", "cards": [card("When home alone", alone)]})
    leash = {"columns": ["Good choices", "Avoid"], "rows": [
        ["**Breakaway (quick-release) collar** with an ID tag, plus a **microchip** with current details", "Regular buckle or elastic collars on cats: they can catch on furniture, or a front leg can slip through"],
        ["**Cat vest or H-style harness,** introduced slowly indoors with treats first", "Dog harnesses and collars; choke or prong collars"],
        ["**4-6 ft lightweight leash** clipped to the harness, for supervised outdoor time", "Retractable leashes, and clipping a leash to a collar"],
        ["**Catio,** enclosed pet stroller or secure screened window for safe fresh air", "Tying a cat out, or leaving a cat on a leash unattended"]]}
    blocks += pairs([card("Safe collars, harnesses & leashes", table=leash,
                          note=f"Fit check: two fingers should slide under a collar or harness strap. Many cats take a few weeks to accept a harness, so go at {c.his} pace. Keep the microchip registration current; tags fall off.")])
    scratch_title = "Scratching the couch" if "Scratch the furniture" in beh else "Scratching"
    decl = {"columns": ["Not recommended", "Why"], "rows": [
        ["Declawing", "We don't recommend declawing. It's not just removing the claw: it amputates the end bone of each toe, and can cause pain and long-term problems. Scratching is normal. Offer a sturdy scratching post, trim nails regularly, or ask your vet about other options. The AAFP strongly opposes declawing, the AVMA discourages it, and several US states ban it."],
        ["Tendonectomy", "Cuts the tendons so claws can't extend. Also discouraged, and the nails still need trimming."],
        [f"Spray bottles, yelling or tapping {c.his} nose", f"{_cap(c.he)} learns to fear you and scratches when you're not around"]]}
    scr = (x.rule("CB06") or ["Scratching is normal and healthy. It keeps claws in shape, stretches muscles and leaves " + c.his + " scent. The goal is to redirect it, not stop it."])
    scr += [f"**Give {c.him} better options:** a tall, heavy post covered in sisal rope (tall enough for a full stretch) and a flat cardboard scratcher. Put one right next to the couch and one near where {c.he} sleeps; cats scratch when they wake up.",
            "**Reward it:** rub catnip or silvervine on the post, drag a wand toy across it, and give a treat when " + c.he + " uses it.",
            "**Make the couch less appealing for a few weeks:** double-sided tape or a throw over favorite spots.",
            "**Trim nails every 2-3 weeks.** Soft nail caps, applied by you, your vet or a groomer, are another option."]
    night = (x.rule("CB07") or ["Cats are naturally most active at dawn and dusk, and a bored indoor cat often saves " + c.his + " energy for the night."])
    night += ["**Play hard, then feed:** a 10-15 min hunt-and-catch session right before bed, followed by the last small meal, matches a cat's natural hunt, eat, groom, sleep rhythm.",
              "**Use a timed feeder** for an early breakfast, so " + c.he + " stops waking you for food.",
              "**Don't reward the wake-up:** no talking, feeding or playing at 4 a.m. Wait for quiet, then get up at your normal time.",
              "More daytime enrichment (window perch, puzzle feeders, toy rotation) helps too.",
              "Sudden night-time yowling, restlessness or extra hunger in an older cat can mean an overactive thyroid, high blood pressure or cognitive decline, so check with your vet. {{red}}"]
    blocks += pairs([card(scratch_title, scr, table=decl, note="If scratching or marking suddenly increases, look for stress (a new pet, moved furniture) or pain, and check with your vet. {{red}}"),
                     card("Night-time zoomies & early wake-ups", night)])
    x.used.update({"CB01", "CB02", "CB03", "CB04", "CB05", "CB06", "CB07", "CB08", "CB10"})
    ex = x.extras("CB")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "peeing outside the litter box, scratching furniture, sudden hiding or aggression, or night-time yowling"})
    rem = ["Training: 2-5 min, 1-2 times a day", "Litter boxes: scoop daily; wash every 1-2 weeks", "Toy rotation: weekly", "Bedtime: play session, then last small meal", "Before you leave: puzzle feeder, rotated toy, window perch open"]
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Clicker training your cat in 5 minutes", "Carrier training for calmer vet visits", "Litter box setup that cats love", "Redirecting scratching to a post", "Harness training your cat, step by step"],
                        ["Tall sisal scratching post", "Cardboard scratcher", "Large uncovered litter box", "Unscented clumping litter", "Breakaway collar with ID tag", "Cat vest harness and lightweight leash", "Timed automatic feeder"]))
    intro = (f"This section focuses on {c.name}'s happiness and confidence at home. It offers simple, reward-based guidance on training, the litter box, toys and time alone, "
             "along with safe choices for collars and harnesses and gentle ways to manage scratching and night-time activity.")
    return intro, blocks


# =============================== HYGIENE ===============================
BRUSH = {
    "Short": ("1-2 times a week; more in shedding season", "Rubber grooming mitt or soft slicker brush. Overweight or older cats need extra help on the lower back and base of the tail, which they can't reach."),
    "Medium": ("2-3 times a week; more in shedding season", "Slicker brush and a metal comb. Check behind the ears and under the legs for tangles."),
    "Long": ("3-4x a week; daily when shedding or matting", "Slicker brush plus a wide-tooth metal comb down to the skin. Check behind the ears, under the legs and the \"pants\" for mats. Don't shave a cat at home."),
    "Hairless": ("No brushing; skin care weekly", "Wipe oily skin with a damp cloth as your vet advises, keep out of strong sun, and clean the ears weekly."),
}


def hygiene(x):
    c, a = x.c, x.a
    coat = a.get("coat_type") or "Short"
    blocks = [told([("Coat type", a.get("coat_type")), ("Brushing a week", a.get("coat_brushing")), ("Nail trims", a.get("nails")), ("Ear checks", a.get("ear_checks")), ("Ears", _list(a.get("ears"))),
                    ("Eyes", _list(a.get("eyes"))), ("Coat & skin", _list(a.get("coat_skin"))), ("Dental health", a.get("dental_health")), ("Home dental care", _list(a.get("dental_routine")))])]
    often, how = BRUSH.get(coat, BRUSH["Short"])
    rows = [[f"**Brushing** ({coat.lower()} coat)", often, how]]
    if coat != "Hairless":
        rows.append(["**Loose hair & hairballs**", "Brush 2-3x a week in shedding season", "Brushing means less swallowed hair. More than 1-2 hairballs a month, or retching or coughing with no hairball, needs a vet visit; coughing can be asthma."])
        rows.append(["**Hair around the house**", "Vacuum or lint-roll weekly; wash bedding weekly", "A pet-hair vacuum or lint roller for couches, cat trees and bedding. It also cuts dander for allergy-prone family members."])
    rows += [["**Nail trim**", "Every 2-3 weeks", "Clip just the sharp tip and avoid the pink quick. Older cats' nails can grow into the paw pad, so check monthly. A vet or groomer can do it."],
             ["**Ears**", "Check weekly", "Most cats don't need ear cleaning. Dark, crumbly debris (often ear mites), redness, odor or head shaking needs a vet."],
             ["**Eyes**", "Glance daily", "Wipe a little crust with a damp cotton pad." + (" Wipe tear stains daily." if "Tear staining" in (a.get("eyes") or []) else "") + " Squinting, cloudiness, or the third eyelid showing needs a vet."],
             ["**Teeth**", "Daily if possible, at least 3x a week", "See **Dental care, step by step** below. Use cat toothpaste only; human paste can contain fluoride or xylitol."],
             ["**Litter box**", "Scoop daily; wash every 1-2 weeks", "Check the clumps as you scoop: more or bigger clumps, blood or diarrhea are worth a call to your vet."],
             ["**Bath**", "Rarely; only if very dirty or your vet advises", "Cats groom themselves. Use cat shampoo only; dog and human products can be drying or toxic."],
             ["**Skin & coat check**", "While brushing", "Look for fleas or flea dirt, scabs, bald patches and lumps, including at vaccine sites."]]
    if c.p.get("brachycephalic") == "yes":
        rows.append(["**Face folds and eyes**", "Wipe daily", "Flat-faced cats get tear stains and fold infections: clean and dry gently; redness or smell needs a vet."])
    blocks.append({"type": "table", "title": "Grooming routine", "columns": ["Task", "How often", "How"], "rows": rows})
    blocks.append({"type": "table", "title": "Dental care, step by step", "intro": "Dental disease is one of the most common problems in adult cats, and many also get tooth resorption, a painful condition specific to cats. Use these three steps together; each one adds to the last. {{red}}",
                   "columns": ["Step", "How often", "How to do it safely"], "rows": [
                       ["**1. Liquid teeth cleaner in the water**", "Daily, in fresh water", f"Choose a **cat-specific, xylitol-free** product, ideally with the VOHC (Veterinary Oral Health Council) seal. Many cats dislike flavored water, so keep a plain bowl out too and stop if {c.he} drinks less."],
                       ["**2. Dental treats or dental food (VOHC-accepted)**", "Daily, within the treat budget", "Cats rarely gnaw on chews, so use VOHC-accepted dental treats or a dental kibble that scrapes plaque as " + c.he + " bites. Count them in the treat budget. No antlers, bones or hard dog chews (broken teeth)."],
                       ["**3. Brushing** (the most effective step)", "Daily is best; at least 3x a week", "Use cat toothpaste only (poultry or fish flavor). Week 1: let " + c.him + " lick paste from your finger. Week 2: rub the outer surfaces of the back teeth with a finger brush. Week 3 on: a small soft brush along the gum line for 15-30 seconds. Treat afterward."]],
                   "note": f"Ask your vet to check {c.his} teeth at each annual exam; dental x-rays under anesthesia are needed to find tooth resorption. Veterinary dental specialists don't recommend anesthesia-free cleanings. Bad breath, drooling, dropping food, chewing on one side or a red line along the gums need a vet visit."})
    x.used.update({"CH01", "CH03", "CH05", "CH08"})
    healthy = ["**Feed it from the inside:** a complete, balanced cat food supplies the protein, fatty acids, zinc and vitamins a coat needs. Fish oil (omega-3 EPA and DHA) made for cats can help; ask your vet first.",
                ("**Brush regularly,** especially as " + c.he + " gets heavier or older. Cats that can't reach their back get greasy, flaky or matted fur there." if coat != "Hairless" else "**Protect bare skin:** keep it clean and limit strong sun."),
                f"**Watch {c.his} grooming:** a dull, greasy or unkempt coat can be an early sign of illness, pain or arthritis, because sick or sore cats stop grooming.",
                "**Keep up flea control year-round.** Flea allergy is the most common cause of itchy, scabby skin in cats.",
                f"**Bathe only when needed.** Never use dog flea products, tea tree oil or other essential oils on a cat; {c.he}'ll lick them off."]
    vet = ["**Overgrooming:** bald or thin fur on the belly, inner thighs or legs can mean stress, allergy, fleas, or pain such as bladder inflammation.",
           "**Tiny scabs along the back or neck** (often flea allergy).",
           "**Round, scaly patches of hair loss:** could be ringworm, a fungus that spreads to people and other pets.",
           "**Black specks on the chin** that turn red or swollen (feline acne).",
           "**A swelling, limp or fever after a scuffle:** cat-bite abscesses need a vet the same day (in-person or tele-advisory).",
           "**Any lump at a vaccine site:** follow the 3-2-1 rule (see Medical). Other new lumps, or a sore that won't heal, need a check within a week or two.",
           f"Don't put human creams, dog products or essential oils on {c.his} skin; cats lick them off."]
    blocks += pairs([card("Healthy skin & coat", healthy), card("When skin needs a vet", vet)])
    ex = x.extras("CH")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "overgrooming or bald patches, ear debris or head shaking, bad breath or drooling, hairballs more than once or twice a month, or a new lump"})
    rem = [f"Brushing: {often}" if coat != "Hairless" else "Skin care: weekly", "Nail trim: every 2-3 weeks", "Ear and eye check: weekly", "Litter: scoop daily; wash the box every 1-2 weeks",
           "Dental water additive: daily, in fresh water", "Dental treat: daily, within the treat budget", "Teeth brushing: daily"]
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Brushing a " + coat.lower() + "-haired cat (and the spots " + c.he + " can't reach)" if coat != "Hairless" else "Caring for a hairless cat's skin", "Trimming cat nails without hitting the quick",
                         "Getting your cat used to tooth brushing in 3 weeks", "Checking ears, eyes and skin in 2 minutes"],
                        ["Rubber grooming mitt and soft slicker brush" if coat != "Hairless" else "Cat-safe skin wipes", "Cat nail clippers", "Cat toothbrush & enzymatic toothpaste kit (poultry flavor)",
                         "Cat dental water additive (xylitol-free, VOHC-accepted)", "VOHC-accepted dental treats for cats", "Pet-hair lint roller and hand vacuum"]))
    intro = (f"This section covers the everyday grooming that keeps {c.name} comfortable and healthy, from {c.his} coat, nails, ears and eyes to {c.his} teeth, skin and litter box. "
             "It sets out a simple routine, a step-by-step dental care plan, and the signs that mean it is time to see your vet.")
    return intro, blocks


BUILDERS = {"medical": medical, "nutritional": nutrition, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}


def build(c, fired, plan, areas_scored):
    x = S(c, fired, plan)
    out = {}
    for k in ("medical", "nutritional", "activity", "behavioral", "hygiene"):
        if k in areas_scored:
            intro, blocks = BUILDERS[k](x)
            out[k] = {"intro": intro, "blocks": blocks}
    return out
