"""Section layout of the Health Scorecard, matched to Abhishek's reference scorecard ("Dog sample health scorecard.docx").

Each area is built in the reference's order:
  intro -> What you told us -> Why -> fixed cards and tables -> extra rule cards -> Something specific going on?
  -> Make it easier on you -> Spencera training videos / Our Trusted & Recommended Brands.
Wording is reused from rules.py where a reference card has a matching rule, so the personal advice stays in one place.
Fixed sections that must never disappear are listed in REQUIRED (tests check them against every sample report).
"""
import csv, os
from . import careplan, mapping

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your dog?"],
    "medical": ["Core vaccines", "Lifestyle vaccines", "Heartworm", "Flea & tick protection", "Routine care", "Breed watch list",
                "Key vaccines and timing", "Spay / neuter: when, and why timing matters"],
    "nutritional": ["Daily calories", "Fresh, wet or dry: pros and cons", "How much to feed: pick one", "Water", "Treats",
                    "Good treat foods vs. foods to never give", "Homemade meals", "Easy homemade toppers (count as treats)",
                    "Trusted websites for food, treats and recipes"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "Adjust activity for joint conditions and age"],
    "behavioral": ["Training", "Potty breaks", "Toys to keep busy", "Safe vs. unsafe toys", "Safe leashes, collars & harnesses", "Safe bark control"],
    "hygiene": ["Grooming routine", "Dental care, step by step", "Healthy skin & coat", "When skin needs a vet"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"],
}

DISCLAIMER = [
    "This assessment is designed to help pet parents and adopters better understand their animal's medical, nutritional, activity, behavioral and hygiene needs, "
    "so they can care for them well and give them a healthy life. By using this report, you acknowledge that it is based on the information you provided as the pet parent, "
    "together with insights from Spencera AI drawn from trusted veterinary sources. AI can make mistakes, and this report is not a substitute for an examination by a veterinarian. "
    "If you have any concerns about your pet's health, please consult a licensed veterinarian.",
    "**This report is not for emergencies.** If your pet shows life-threatening signs, such as trouble breathing, collapse, a seizure, heavy bleeding or suspected poisoning, "
    "contact your nearest emergency veterinary hospital right away.",
]

CANCER_WORDS = ("hemangiosarcoma", "lymphoma", "osteosarcoma", "mast cell", "cancer", "histiocytic", "carcinoma")


def fix_status(c, st):
    """The owner's spay / neuter answer in the pet's own words (spayed for a female, neutered for a male)."""
    return {"Spayed / Neutered": c.fixed.capitalize(), "Not Spayed / Neutered": "Not " + c.fixed, "Scheduled": "Surgery scheduled"}.get(st, st)


def _cap(s):
    return s[:1].upper() + s[1:] if s else s


def _any(lst, *vals):
    return any(v in (lst or []) for v in vals)


def _join(items):
    items = [x for x in items if x]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1] if items else ""


def pairs(cards):
    cards = [c for c in cards if c]
    return [{"type": "cards", "cards": cards[i:i + 2]} for i in range(0, len(cards), 2)]


def card(title, paras=None, bullets=None, table=None, note=None):
    return {"title": title, "paras": paras or [], "bullets": bullets or [], "table": table, "note": note}


def brand_picks():
    with open(os.path.join(mapping.DATA, "brand-picks.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def told(items):
    rows = [(k, v) for k, v in items if v not in (None, "", [], "None")]
    return {"type": "told", "items": rows}


def _list(v):
    v = [x for x in (v or []) if x not in ("None", "Not Applicable/Unknown")]
    return ", ".join(v)


def _age_text(months):
    y, m = divmod(months, 12)
    return f"{y} year{'s' if y != 1 else ''}" if y else f"{m} month{'s' if m != 1 else ''}"


class S:
    """Everything the section builders need, on top of report.Ctx."""
    def __init__(self, c, fired, plan):
        self.c, self.a, self.p, self.r, self.s = c, c.a, c.p, c.r, c.s
        self.fired = fired            # rule id -> list of paragraphs
        self.plan = {x["title"]: x for x in plan}
        self.months = c.p.get("age_months", 36)
        self.puppy = self.months < 12          # first-year care: vaccine series, deworming, potty breaks
        self.growing = c.stage == "Puppy"      # still growing for this breed (10-24 months): food and joint advice
        self.size = c.p.get("size_class", "medium")
        self.n = c.s.get("nutrition")
        self.He = _cap(c.he)
        self.preds = (c.p.get("key_predispositions") or "").lower()
        self.cancer = any(w in self.preds for w in CANCER_WORDS)
        self.overweight = (c.r.get("bcs") or 5) >= 6 and not c.r.get("losing_weight") and not c.r.get("active_cancer")
        self.mixed = c.p["display_breed"] == "Mixed breed" or bool(c.p.get("generic"))
        self.used = set()

    def rule(self, *ids):
        for i in ids:
            if i in self.fired:
                self.used.add(i)
                return list(self.fired[i])
        return None

    def plan_rows(self, title):
        cd = self.plan.get(title)
        return [r for r in (cd["table"]["rows"] if cd else [])]

    def extras(self, area_prefix):
        """Fired rule cards that have no fixed place in the reference layout."""
        from . import rules
        out = []
        for ru in rules.RULES:
            if ru["id"].startswith(area_prefix) and ru["id"] in self.fired and ru["id"] not in self.used:
                self.used.add(ru["id"])
                out.append(card(ru["title"], self.fired[ru["id"]]))
        return out


def links(videos, brands):
    return {"type": "links", "videos": [{"name": v} for v in videos], "brands": [b if isinstance(b, dict) else {"name": b} for b in brands]}


# =============================== MEDICAL ===============================
def medical(x):
    c, a = x.c, x.a
    blocks = [told([
        ("Core vaccines", _join([f"{k} {a[f]}".lower().replace(k.lower(), k) for k, f in (("DAPP", "vac_dapp"), ("Rabies", "vac_rabies"), ("Leptospirosis", "vac_lepto")) if a.get(f)])),
        ("Lifestyle vaccines given", _list(a.get("vac_lifestyle"))),
        ("Vaccine records", a.get("vaccine_records")),
        ("Heartworm prevention", (a.get("heartworm") or "") + (f", {a.get('hw_months_missed')} of the last 12 months missed" if a.get("heartworm") == "Yes" and a.get("hw_months_missed") else "")),
        ("Flea & tick prevention", a.get("flea_tick")),
        ("Last wellness exam", a.get("last_vet_visit")),
        (f"{c.fix.capitalize()} status", fix_status(c, a.get("spay_neuter"))),
        ("Lifestyle", _list(a.get("lifestyle"))),
        ("Conditions", _list(a.get("conditions"))),
        ("Medicines", _list(a.get("medications"))),
        ("Supplements", _list(a.get("supplements"))),
        ("Joint plan with your vet", a.get("joint_plan")),
    ])]
    core = x.rule("M01")
    life = x.rule("M02") or [f"If {c.name} starts going to dog parks, daycare, boarding or groomers, ask your vet about **Bordetella** (kennel cough) and **canine influenza**.",
                             "Hiking in tick areas: ask about **Lyme** vaccine. Lakes, puddles and wildlife raise **leptospirosis** risk."]
    hw = x.rule("M04", "M05", "M03") or ["Give heartworm prevention **12 months a year** and test **every 12 months**, as the American Heartworm Society recommends.",
                                         f"Tell us whether {c.name} is on heartworm prevention to get advice for {c.him}."]
    fl = x.rule("M07", "M06") or [f"Keep {c.name} protected **all year**. Fleas and ticks spread Lyme disease, ehrlichiosis and tapeworms."]
    fl += ["Common vet options: monthly or 12-week chews from the **isoxazoline** family (NexGard, Bravecto, Simparica, Credelio). These are **prescription only**.",
           f"The FDA rates them safe and effective, but notes rare tremors, wobbliness or seizures. Tell your vet if {c.name} has ever had a seizure.",
           "Non-prescription spot-ons and collars exist too. Ask your vet which one suits your area's tick risk."]
    senior = c.stage in ("Senior", "Geriatric")
    rc = [f"{'Wellness exam every 6 months' if senior else 'Annual wellness exam (every 6 months once ' + c.he + ' is a senior)'}, including weight, body condition, teeth, heart and joints."]
    rc += x.rule("M12") or []
    if x.puppy:
        rc.append("Puppies: deworming from 2 weeks old, every 2 weeks, and stool tests at least 4 times in the first year.")
    else:
        rc.append("Stool tests at least twice a year for intestinal worms, as your vet advises.")
    for r in x.plan_rows("Preventive care"):
        if r[0] == "Heartgard Plus size":
            rc.append(f"**Heartgard Plus size:** {r[1]}. {r[2].replace(' {{red}}', '')}")
    if x.cancer and not x.puppy:
        rc.append(f"{c.breed_plural} have a higher cancer risk than many breeds. Feel for new lumps monthly and report any to your vet.")
    elif not x.puppy:
        rc.append("Feel for new lumps monthly and report any to your vet.")
    rc.append(f"Never give horse or farm wormers: livestock ivermectin can poison dogs, most of all collies and other herding breeds.")
    cards = [card("Core vaccines", core), card("Lifestyle vaccines", life), card("Heartworm", hw)]
    if x.rule("M17"):   # first in the section
        blocks.append({"type": "cards", "cards": [card("Active cancer or treatment", x.rule("M17"))]})
    j = x.rule("M08")
    if j:
        cards.append(card("Joints", j))
    cards += [card("Flea & tick protection", fl), card("Routine care", rc)]
    m16 = x.rule("M16")
    if m16:
        cards.append(card("Yearly heartworm and tick-borne disease screening", m16))
    cards.append(card("Breed watch list", x.rule("M09")))
    x.used.add("M14")
    cards += x.extras("M")
    blocks += pairs(cards)
    blocks += repro_care(x)
    blocks.append(vaccine_table(x))
    blocks.append(spay_neuter(x))
    blocks.append({"type": "cta", "examples": f"my pet has diarrhea, my pet is limping, my pet is itching a lot, my pet has behavioral issues, or whether to {c.fix} now or later"})
    rem = []
    if a.get("flea_tick") == "Yes":
        rem.append(f"Flea & tick dose: monthly (or every 12 weeks, matching {c.his} product)")
    if a.get("heartworm") == "Yes":
        rem.append("Heartworm preventive: monthly, all 12 months")
    if x.months >= 7:
        rem.append("Heartworm and tick-borne disease screening (e.g. SNAP 4Dx Plus): every 12 months")
    rem.append("Puppy vaccine visits: every 2-4 weeks until 16 weeks old, as your vet sets" if x.puppy else "Vaccines: each due date (DAPP, rabies, leptospirosis" + (", Bordetella, flu" if _any(a.get("lifestyle"), "Dog parks", "Daycare/boarding/grooming", "Travel") else "") + ")")
    rem.append("Wellness exam: " + ("every 6 months" if senior else "every 12 months"))
    if not x.puppy:
        rem.append("Lump and body check: monthly")
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["How to give a flea, tick & heartworm chew", "Monthly at-home lump and body check"],
                        ["Pet first-aid kit", "Monthly preventive reminder tags", "Trusted flea & tick and heartworm prevention products"] + (["Shop glucosamine and fish oil supplements at the best price"] if c.p.get("joint_risk") else [])))
    intro = (f"This section covers the care that keeps {c.name} protected and helps catch problems early. It brings together {c.his} vaccines, heartworm and flea and tick prevention, "
             f"{'joint care ' if c.p.get('joint_risk') else ''}and routine check-ups, then highlights the conditions {'dogs like ' + c.him if x.mixed else c.his + ' breed'} "
             f"{'are' if x.mixed else 'is'} prone to, the screening tests worth discussing with your vet, and when to {c.fix}.").replace("prevention, and routine", "prevention and routine")
    return intro, blocks


# Heat, pregnancy and nursing care: Dr. Anil's guide (23 Dec 2026), in owner wording. Only the states the owner ticked are shown.
# The urgency bands here must match urgency.REPRO_SIGNS (tests check this).
GO, TODAY, BOOK = "**Go to a vet now**", "See a vet today (in-person or tele-advisory)", "Book a vet visit"
REPRO_CARE = {
    "heat": {
        "title": "Caring for {name} during heat (estrus)",
        "care": ["Keep her away from intact males for the whole heat, even after bleeding stops.", "Walk her on a leash, and avoid dog parks and daycare.",
                 "Use diapers for hygiene, not to prevent pregnancy. Change them often and keep the area clean and dry.",
                 "Keep her normal feeding and exercise, with fresh water always out.", "Write down the start and end dates. Contact your vet after an accidental mating.",
                 "Don't express milk during a false pregnancy."],
        "normal": [["Vulva", "Swelling without much pain"], ["Discharge", "Bloody, pink or straw-colored, with no bad smell"],
                   ["Peeing and grooming", "More scent marking without discomfort; more licking"], ["Appetite", "A mild, short drop"],
                   ["Behavior", "Restless, clingy, irritable or mounting"], ["Around males", "Attracts males, moves her tail aside or accepts mating"],
                   ["Teats", "Slightly bigger, mostly after heat"], ["False pregnancy", "Nesting, mothering toys or a little milk after heat"]],
        "vet": [["Heat signs lasting longer than 4 weeks", BOOK], ["Bleeding outside normal heat, or abnormal or foul-smelling discharge", TODAY],
                ["Painful, hot or swollen teats", TODAY], ["Fever, vomiting, a lot of thirst or a reduced appetite", TODAY],
                ["Heavy bleeding, severe weakness, collapse or suspected pyometra", GO]],
        "after": "**Pyometra** is a serious womb infection that often develops in the two months after heat. It can happen with no discharge you can see. Get emergency care if you suspect it."},
    "pregnant": {
        "title": "Caring for {name} while she is pregnant",
        "care": ["Confirm the pregnancy with your vet.", "Feed a complete and balanced diet suitable for pregnancy and nursing, and raise the amount gradually in late pregnancy.",
                 "Offer smaller meals more often, and unlimited fresh water.", "Encourage gentle exercise, as long as she is comfortable.",
                 "Avoid calcium supplements unless your vet prescribes them.", "Ask your vet before giving medicines, vaccines or deworming products.",
                 "Prepare a quiet, clean and comfortable whelping area."],
        "vet": [["Vomiting that keeps going, or loss of appetite", TODAY], ["Abnormal or foul-smelling discharge from the vulva", TODAY], ["Past the due date your vet gave", TODAY],
                ["Strong contractions for 20-30 minutes without a puppy", GO], ["More than 2 hours between puppies when more are expected", GO],
                ["Green or black-green discharge before the first puppy", GO], ["A puppy stuck in the birth canal", GO], ["Heavy bleeding, severe weakness or collapse", GO]]},
    "nursing": {
        "title": "Caring for {name} while she is nursing",
        "care": ["Feed a complete and balanced diet suitable for nursing, and raise the amount with the litter size and her body condition.", "Keep fresh water out at all times.",
                 "Keep the bedding clean, warm and dry.", "Check her teats every day for redness, swelling or pain.",
                 "Watch the discharge from the vulva: it should slowly decrease and never smell foul.", "Weigh the puppies every day and check that they nurse regularly."],
        "vet": [["Hot, hard, red or painful teats (possible mastitis)", TODAY], ["Fever or foul-smelling discharge (possible womb infection)", TODAY],
                ["Keeps refusing to eat or drink", TODAY], ["Little or no milk", TODAY], ["Rejecting or neglecting the puppies", TODAY],
                ["Puppies crying all the time or not gaining weight", TODAY],
                ["Heavy panting with restlessness, trembling, stiffness or seizures (possible low blood calcium)", GO], ["Heavy bleeding from the vulva, severe weakness or collapse", GO],
                ["Puppies very weak, cold, unresponsive or unable to nurse", GO]]},
}


def repro_care(x):
    out = []
    for st in x.c.repros:
        d = REPRO_CARE[st]
        cards = [card(d["title"].format(name=x.c.name), bullets=d["care"])]
        if d.get("normal"):
            cards.append(card("What is normal during heat", table={"columns": ["Sign", "What is normal"], "rows": d["normal"]}))
        out += [{"type": "cards", "cards": cards}]
        out.append({"type": "table", "title": {"heat": "When to see the vet during or after heat", "pregnant": "When to see the vet during pregnancy and birth", "nursing": "When to see the vet while nursing"}[st],
                    "columns": ["Sign", "What to do"], "rows": d["vet"], "after": [d["after"]] if d.get("after") else []})
    return out


def vaccine_table(x):
    c, a = x.c, x.a
    cols = ["Vaccine", "Protects against"] + (["Puppy series"] if x.puppy else []) + ["Adult boosters"]
    rows = [
        ["**DAPP** (core)", "Distemper, adenovirus (hepatitis), parvovirus, +/- parainfluenza", "Start at 6-8 weeks; repeat every 2-4 weeks; last dose at 16 weeks or older", "Booster within 1 year of the puppy series, then every 3 years"],
        ["**Rabies** (core; required by law)", "Rabies, which is fatal and spreads to people", "One dose at 12-16 weeks (timing set by state law)", "Booster 1 year later, then every 1 or 3 years depending on the vaccine and your state"],
        ["**Leptospirosis** (core since 2024)", "Bacteria from wildlife urine, puddles and standing water; can cause kidney and liver failure and spreads to people", "2 doses, 2-4 weeks apart, from about 8 weeks of age", "Every year (protection doesn't last as long as DAPP)"],
        ["**Bordetella** (lifestyle)", "\"Kennel cough\"", "From about 8 weeks, if around other dogs", "Usually yearly for boarding, daycare, groomers, dog parks and classes; some facilities ask for it every 6 months"],
        ["**Canine influenza** (lifestyle)", "Dog flu (H3N2, H3N8)", "2 doses, 2-4 weeks apart", "Yearly for social dogs, boarding and travel"],
        ["**Lyme** (lifestyle)", "Lyme disease from ticks", "2 doses, 2-4 weeks apart, if you live in or visit tick areas", "Yearly, always alongside tick prevention"],
    ]
    if not x.puppy:
        rows = [[r[0], r[1], r[3]] for r in rows]
    paras = []
    if x.puppy:
        paras.append("**Puppies:** until about 1-2 weeks after the last puppy shots, skip dog parks, pet-store floors and unknown dogs. Well-run puppy classes that require first shots are fine and important for socialization.")
    paras += ["**Unknown history or overdue (adopted dogs):** most vets restart with 2 doses of DAPP and lepto 2-4 weeks apart, plus rabies. Ask about titer tests for DAPP; rabies titers don't replace the legally required shot.",
              "**After a shot:** mild soreness, sleepiness or a small lump for 1-2 days is common. **Go to an emergency vet right away** for face swelling, hives, vomiting, trouble breathing or collapse, usually within minutes to hours.",
              "**Keep the records** (dates and products) in the Spencera app for boarding, travel and new vets."]
    late = [n for k, n in (("vac_dapp", "DAPP"), ("vac_rabies", "rabies"), ("vac_lepto", "leptospirosis")) if a.get(k) in ("Overdue", "Not sure")]
    if x.puppy:
        mine = f"finish the puppy series (DAPP until at least 16 weeks, rabies at 12-16 weeks, 2 leptospirosis doses), then boosters 1 year later"
    else:
        mine = "DAPP every 3 years, rabies as your state and vaccine require, leptospirosis every year"
    if _any(a.get("lifestyle"), "Dog parks", "Daycare/boarding/grooming", "Travel"):
        mine += f", and, since {c.he} visits dog parks, daycare, boarding or travels, ask about Bordetella and canine influenza"
    mine += (f". {_cap(c.he)} hikes or works outdoors, so ask about Lyme where ticks carry it" if _any(a.get("lifestyle"), "Hiking/trails", "Hunting/working")
             else ". Lyme only if your vet sees tick risk where you live or travel")
    if late:
        mine += f". {_cap(_join(late))} {'is' if len(late) == 1 else 'are'} overdue or not confirmed: book a catch-up visit"
    if a.get("vaccine_records") in ("Unknown", "Never vaccinated"):
        mine += ". With no records, your vet will likely restart the core series"
    paras.append(f"**For {c.name} ({_age_text(x.months)}):** {mine}.")
    return {"type": "table", "title": "Key vaccines and timing",
            "intro": "Based on the AAHA Canine Vaccination Guidelines (2022, updated 2024). **Core** vaccines are recommended for every dog; **lifestyle** vaccines depend on where your dog goes and what it's exposed to. Your vet sets the exact schedule and products.",
            "columns": cols, "rows": rows, "after": paras}


GOLDEN_UCD = {"columns": ["", "Joint disorders", "Cancers", "Suggested timing"],   # spay_neuter() keeps only the row for the pet's own sex
              "rows": [["**Males**", "5% intact vs. 25% if neutered before 6 months, 11% at 6-11 months", "15% intact vs. 16-19% when neutered in the first year", "Wait until **after 1 year**"],
                       ["**Females**", "4% intact vs. 18% if spayed before 6 months, 11% at 6-11 months", "5% intact vs. 11-17% when spayed at any age", "Leave intact, or spay at **about 1 year** and watch closely for cancers"]]}


# Suggested spay / neuter age by breed, from the table Dr. Anil added to the Dog v2.1 review (22 Dec 2026; UC Davis studies): breed -> (male, female) months.
# None = not studied. Golden Retrievers keep the fuller UC Davis row above (males 12 months; females leave intact).
UCD_AGE = {"French Bulldog": None, "Labrador Retriever": (6, 12), "German Shepherd Dog": (24, 24), "Dachshund": (6, 12), "Poodle (Toy)": (6, 6),
           "Poodle (Miniature)": (12, 6), "Poodle (Standard)": (24, 6), "Beagle": (12, 6), "Rottweiler": (12, 6), "German Shorthaired Pointer": (12, 12),
           "Bulldog (English)": (6, 6)}


def spay_neuter(x):
    c, a = x.c, x.a
    purebred = not a.get("breed_secondary")
    ucd = UCD_AGE.get(c.p.get("breed")) if purebred else None
    big = x.size in ("large", "giant")
    female = a.get("sex") == "Female"
    paras = ["**Most people don't know about this. We recommend reading this section.**",
             f"**Overall it adds years.** AAHA's 2019 Canine Life Stage Guidelines note that {c.fixed} dogs live longer on average. In a University of Georgia study of 40,139 dogs, the average age at death was 9.4 years for sterilized dogs vs. 7.9 for intact dogs.",
             "**But it shifts what dogs get sick from.** Intact dogs died more often from infections and trauma; sterilized dogs more often from cancer and immune diseases.",
             "**Why timing matters:** sex hormones help tell growth plates when to close. Removing them before a large dog stops growing is thought to change bone length and joint angles, which raises the risk of hip dysplasia, elbow dysplasia and cruciate ligament (knee) tears."
             + (" Early spaying can also raise the risk of urine leaking in large females." if female else "")]
    size_tbl = {"columns": ["Expected adult size", "When to spay" if female else "When to neuter"],
                "rows": ([["Small: under 45 lb", "Before first heat (5-6 months)"], ["Large: 45 lb or more", "5-15 months; your vet weighs breast-cancer vs. joint risk"]] if female
                         else [["Small: under 45 lb", "About 6 months"], ["Large: 45 lb or more", "After growth stops (about 9-15 months)"]]),
                "note": "AAHA 2019 Canine Life Stage Guidelines, proposed ages for sterilization."}
    sub = []
    if c.p.get("breed") == "Golden Retriever" and purebred:
        row = GOLDEN_UCD["rows"][1 if female else 0]
        sub.append({"title": "Golden Retrievers specifically (UC Davis, 2020)", "columns": GOLDEN_UCD["columns"][1:], "rows": [row[1:]]})
    mo = ucd[1 if female else 0] if ucd else None
    if mo:
        sub.append({"title": f"{c.breed_plural} specifically (UC Davis)", "columns": ["Suggested age"], "rows": [[f"**{mo} months**"]]})
    after = []
    if c.p.get("breed") in UCD_AGE and purebred and not mo:
        after.append(f"**Breed-specific data:** the UC Davis studies did not cover {c.breed_plural}, so use the size guide above with your vet.")
    elif not sub and not x.mixed:
        after.append(f"**Breed-specific data:** a 2020 UC Davis study gives joint and cancer risks by age of {c.fixing} for 35 breeds. Ask your vet what it shows for {c.breed_plural}.")
    if female:
        after += ["**Other option to ask about:** an ovary-sparing spay (removes the uterus but keeps the ovaries, so there are no pregnancies or pyometra, but heat behavior and breast-cancer risk remain). Fewer vets offer it, and long-term data are still limited.",
                  "**If you wait or keep a dog intact,** you'll need to prevent litters (most females come into heat twice a year) and know the signs of pyometra (lethargy, drinking more, discharge).",
                  "**Health risks of staying intact:** pyometra, mammary tumors, unintended pregnancy, abnormal discharge, reproductive complications and abnormal heat cycles."]
    else:
        after += ["**Other option to ask about:** a vasectomy (keeps testosterone). Fewer vets offer it, and long-term data are still limited.",
                  "**If you wait or keep a dog intact,** you'll need to prevent litters, and watch for prostate problems and roaming.",
                  "**Health risks of staying intact:** benign prostate enlargement, prostatitis, testicular tumors, testicular swelling or uneven size, perineal hernia and hormone-dependent tumors around the anus."]
    st = a.get("spay_neuter")
    if c.preg:
        mine = f"{c.he} is {'pregnant or might be' if c.repro == 'pregnant' else 'nursing'}. Talk to your vet about spay timing once the puppies are weaned."
    elif st == "Spayed / Neutered":
        mine = f"{c.he} is {c.fixed}."
        if c.p.get("joint_risk"):
            mine += (f" As a {'dog this size' if c.p.get('generic') else c.p['display_breed']}, {c.he} carries a higher joint risk: keep {c.him} lean, ask your vet about omega-3s, have {c.his} {mapping.joints_to_check(c.p['key_predispositions'])} "
                     "checked at each annual exam, and report any limping or stiffness early.")
        if x.cancer:
            mine += " Feel for new lumps monthly."
    elif st in ("Not Spayed / Neutered", "Scheduled"):
        if big:
            when = "after growth stops (about 9-15 months)" if not female else "between 5 and 15 months, weighing breast-cancer against joint risk with your vet"
        else:
            when = "at about 6 months" if not female else "before the first heat (5-6 months)"
        mine = (f"{c.he} is not {c.fixed} yet{' (surgery scheduled)' if st == 'Scheduled' else ''}. For {'a large' if big else 'a smaller'} {'female' if female else 'male'}, "
                f"the guideline age is {when}" + (f", and the UC Davis data above suggest {mo} months for this breed" if mo else
                (", and the UC Davis table above suggests leaving her intact, or spaying at about 1 year" if female else ", and the UC Davis table above suggests waiting until about 1 year") if sub else "")
                + ". Agree the timing with your vet.")
        if x.months >= max(15, mo or 0) and st != "Scheduled":
            mine += f" At {_age_text(x.months)} {c.he} is past the usual ages, so the decision is about {c.his} health and your ability to prevent litters."
    else:
        mine = f"Check {c.his} records, or ask your vet whether {c.he} is {c.fixed}."
    if female and st != "Spayed / Neutered" and not c.preg:
        after.append("**Pyometra risk:** spaying before the first heat cuts mammary (breast) cancer risk the most and prevents pyometra, a life-threatening womb infection that affects about 1 in 4 intact females by age 10.")
    after.append(f"**For {c.name}:** {_cap(mine)}")
    after.append("*These studies show associations from hospital and insurance records, not proof of cause, and results differ by breed, size and sex. Decide the timing with your veterinarian based on your dog's breed, expected size, sex, lifestyle and your ability to prevent litters.*")
    return {"type": "feature", "title": "Spay / neuter: when, and why timing matters", "paras": paras, "tables": [size_tbl] + sub, "after": after}


# =============================== NUTRITIONAL ===============================
def _cups(v):
    q = round(v * 4) / 4
    whole, frac = int(q), q - int(q)
    f = {0: "", 0.25: "¼", 0.5: "½", 0.75: "¾"}[frac]
    return (f"{whole}{f}" if whole else f or "¼") if q > 0 else "-"


def nutrition(x):
    c, a, n = x.c, x.a, x.n
    rx = "Prescription" in mapping.diets(a)
    food = " ".join(v for v in (a.get("food_brand"), a.get("food_product")) if v)
    blocks = [told([
        ("Diet", _list(mapping.diets(a))),
        ("Prescription diet", a.get("rx_diet_type")),
        ("Current food", food),
        ("Amount fed", f"{a.get('food_quantity')} {a.get('food_units')}" if a.get("food_quantity") else None),
        ("Weight", f"{c.weight} lb" if c.weight else None),
        ("Body condition", None if c.preg else mapping.bcs_text(a)),
        ("Ribs, waist, belly", _join([a[k] for k, _ in mapping.BCS_QUESTIONS if a.get(k)])),
        ("Appetite", a.get("appetite")),
        ("Treats a day", a.get("treats")),
        ("Label says complete and balanced", a.get("complete_balanced")),
    ])]
    cal = x.rule("N01")
    if not cal:
        cal = [r[2].replace(" {{red}}", "") for r in x.plan_rows("Daily calorie target")] or ["Add body condition and weight to get a calorie target."]
        cal = ["**No calorie number for " + c.name + ".** " + " ".join(cal)]
    x.used.add("N02")
    if n and not x.growing and not c.preg and not rx:
        nut = card("Daily nutrient minimums", ["Grams (g), milligrams (mg) and IU are the units printed on every US pet food label, so they stay as-is."],
                   table={"columns": ["Nutrient", "Per 1,000 kcal", f"{c.name} / day", "Unit"],
                          "rows": [[r["name"], f"{r['per_1000']:,}", f"{r['daily']:,}", r["unit"]] for r in n["nutrients"]]},
                   note=f"AAFCO adult-maintenance minimums, scaled to {c.name}'s daily calories. Any food labeled \"complete and balanced for adult maintenance\" (AAFCO) already meets these, so there's no need to add vitamins or minerals.")
    elif x.growing:
        nut = card("Daily nutrient minimums", [f"Growing puppies need more protein, fat, calcium and phosphorus per calorie than adults. Choose a food labeled **complete and balanced for growth**"
                                               + (" of large-size dogs" if x.size in ("large", "giant") else "") + ". It already meets these minimums, so don't add vitamins or calcium."])
    else:
        nut = None
    cards = [card("Daily calories", cal), nut]
    blocks += pairs(cards)
    w = x.rule("N05")
    if w:
        blocks.append({"type": "cards", "cards": [card("Weight", w)]})
    choose = [f"**{r[0]}:** {r[1]}. {r[2].replace(' {{red}}', '').replace('{{red}}', '')}".strip() for r in x.plan_rows("Recommended nutrition")]
    sup = [f"**{r[0]}:** {r[1]}. {r[2].replace(' {{red}}', '').replace('{{red}}', '')}".strip() for r in x.plan_rows("Supplements")]
    food_card = card("Choosing a food", (x.rule("N03") or []) + (x.rule("N08") or []), bullets=choose)
    blocks += pairs([food_card, card("Supplements", bullets=sup) if sup else None])
    blocks.append({"type": "table", "title": "Fresh, wet or dry: pros and cons", "columns": ["Type", "Pros", "Cons"], "rows": [
        ["**Fresh / gently cooked**", "Very tasty; high moisture; minimally processed; pre-portioned packs make calorie control easy", "Most expensive; needs fridge or freezer space; short shelf life; subscription delivery"],
        ["**Wet (canned)**", "About 75-80% water, which helps hydration; tasty for picky eaters; more filling per calorie", "Costs more per calorie than dry; spoils once opened; can be messy"],
        ["**Dry (kibble)**", f"Lowest cost; easy to store and measure; many {'small-breed' if x.size == 'small' else 'large-breed' if x.size in ('large', 'giant') else 'size-specific'} and breed-specific formulas; works in puzzle feeders", "Calorie-dense, so it's easy to overfeed; less moisture; quality varies by brand"]]})
    blocks.append(feeding_table(x, rx))
    blocks += pairs([card("Water", water(x)), card("Treats", treats(x))])
    blocks.append({"type": "table", "title": "Good treat foods vs. foods to never give", "columns": ["Good choices (plain, in small pieces)", "Approx. kcal", "Never give (toxic or dangerous)"], "rows": [
        ["Baby carrots: crunchy and good for chewing", "about 4 each", "**Grapes, raisins, currants:** can cause kidney failure"],
        ["Green beans, steamed or raw", "about 15 per ½ cup", "**Onions, garlic, chives, leeks** (raw, cooked or powdered)"],
        ["Cucumber slices", "about 8 per ½ cup", "**Chocolate, coffee, caffeine**"],
        ["Blueberries", "about 40 per ½ cup", "**Xylitol** (sugar-free gum, candy, some peanut butters and toothpaste)"],
        ["Apple slices, **no core or seeds**", "about 25 per ¼ apple", "**Macadamia nuts**; also avoid other salted or moldy nuts"],
        ["Seedless watermelon, **no rind** (frozen cubes in summer)", "about 23 per ½ cup", "Cherry, peach and plum pits; apple cores"],
        ["Plain canned pumpkin (not pie filling)", "about 5 per tablespoon", "Raw yeast bread dough; alcohol"],
        ["Cooked sweet potato, plain", "about 45 per ¼ cup", "Cooked bones; fatty scraps, ham, bacon and skin (pancreatitis risk)"],
        ["Banana (occasional; higher in sugar)", "about 50 per ½ banana", "Avocado pit and skin; corn on the cob (blockage)"],
        ["Steamed broccoli florets (small amounts)", "about 15 per ½ cup", "Unripe tomatoes and tomato plants; wild mushrooms"]],
        "note": f"Calories are approximate USDA-style values for plain foods. If {c.name} eats something on the \"never\" list, call your vet or the ASPCA Animal Poison Control Center at (888) 426-4435 (a fee may apply) right away; don't wait for symptoms."})
    if mapping.active_cancer(a):
        blocks += pairs([card("Homemade meals", [f"Keep to the plan from your vet or oncologist. Ask them before you cook for {c.name} or change {c.his} food; a board-certified veterinary nutritionist can design a recipe if one is needed."]),
                         card("Easy homemade toppers (count as treats)", [f"Ask your vet or oncologist before adding any topper. If {c.name} is eating less, tell them soon."])])
    elif rx:
        blocks += pairs([card("Homemade meals", [f"{c.name} is on a prescription diet, so skip homemade meals unless your vet or a board-certified veterinary nutritionist designs one for {c.his} condition. Extra foods can undo what the diet is doing."]),
                         card("Easy homemade toppers (count as treats)", ["Ask your vet before adding any topper. If they agree, a spoon of the wet version of the same prescription diet is the safest way to make meals more exciting."])])
    else:
        small = n and n["treat_kcal"] < 60
        blocks += pairs([card("Homemade meals", homemade(x)),
                         card("Easy homemade toppers (count as treats)", ["These aren't full meals. Use them to make kibble more exciting while staying within the treat budget."],
                              bullets=["**Turkey & pumpkin:** 2 Tbsp cooked lean ground turkey (drained) + 1 Tbsp plain pumpkin. About 60 kcal.",
                                       "**Egg scramble:** 1 egg cooked with no butter, oil or salt, half per meal. About 70 kcal per egg.",
                                       "**Chicken & green beans:** 1 oz plain boiled chicken breast, shredded, + ¼ cup chopped green beans. About 55 kcal.",
                                       "**Frozen \"pupsicle\":** blend ½ cup blueberries + ½ cup plain pumpkin + water, then freeze in an ice-cube tray. About 10 kcal per cube.",
                                       "**Stuffed toy filler:** plain pumpkin and a few kibbles in a rubber toy, frozen overnight, for alone-time."],
                              note="When you add a topper, cut treats that day by the same calories." + (f" For {c.name}'s size, use half portions or less." if small else ""))])
    blocks.append({"type": "table", "title": "Trusted websites for food, treats and recipes", "columns": ["Website", "Use it for"], "rows": [
        ["[BalanceIT.com](https://balanceit.com)", "Free homemade recipe builder, run by a board-certified veterinary nutritionist, plus the supplement to balance recipes"],
        ["[ACVN directory (acvn.org)](https://acvn.org)", "Find a board-certified veterinary nutritionist; many offer remote consults"],
        ["[PetDiets.com](https://petdiets.com)", "Custom homemade-diet consults from veterinary nutritionists"],
        ["[Tufts Petfoodology](https://petfoodology.org)", "Plain-language, evidence-based articles on pet food, treats and home cooking"],
        ["[WSAVA Global Nutrition Toolkit](https://wsava.org/global-guidelines/global-nutrition-guidelines/)", "How to choose a pet food; body-condition and calorie tools"],
        ["[AAFCO: Talks Pet Food](https://talkspetfood.aafco.org)", "How to read a pet food label and what \"complete and balanced\" means"],
        ["[ASPCA Animal Poison Control](https://www.aspca.org/pet-care/animal-poison-control)", "Full list of people foods to avoid, and an emergency hotline"],
        ["[AKC: fruits and vegetables dogs can eat](https://www.akc.org/expert-advice/nutrition/)", "Quick yes/no checks on everyday produce"]]})
    x.used.add("N04")
    extras = x.extras("N")
    if extras:
        blocks += pairs(extras)
    blocks.append({"type": "cta", "examples": "sudden changes in appetite or thirst, vomiting or diarrhea after a food change" + (", or eating less during treatment" if mapping.active_cancer(a) else ", or how fast your dog should lose weight")})
    rem = []
    if x.overweight and not x.growing and not c.preg:
        tgt = f" until {c.he} reaches {n['ideal_weight_lb']} lb" if n else ""
        rem.append(f"Weigh-in: every 2-4 weeks{tgt}, then monthly")
    elif x.growing:
        rem.append("Weigh-in: every 2 weeks while growing")
    rem += ["Fresh water and bowl wash: daily", "Food reorder: when about a week of food is left"]
    if sup and any("Omega-3" in s for s in sup):
        rem.append("Fish oil or another supplement: only if your vet advises it")
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Measuring your dog's food the right way", "Body condition check: is my dog at ideal weight?", "Safe fruit & veggie treats in 2 minutes"],
                        ["Spencera measuring cup set", "Slow-feeder bowl", "Travel water bottle with bowl"]))
    intro = (f"This section looks at what {c.name} needs to eat and drink, and keeps it simple. It begins with {c.his} total daily calories and the daily nutrient minimums behind them. "
             "It then compares fresh, wet and dry food, and turns the numbers into practical choices: how much of each food to feed, trusted brands to consider, "
             "and guidance on water, treats and safe homemade options.")
    return intro, blocks


def feeding_table(x, rx):
    c, a, n = x.c, x.a, x.n
    stage = "puppy" if x.growing else ("adult_overweight" if x.overweight else "adult")
    picks = [p for p in brand_picks() if x.size in p["sizes"].split(";") and (p["stage"] == ("puppy" if x.growing else "adult") or stage in p["stage"].split(";"))]
    meal = n["meal_kcal"] if n else None
    rows = []
    f = (a.get("_food") or {}).get("row")
    if f and f.get("kcal_per_cup"):
        k = float(f["kcal_per_cup"])
        rows.append([f"{f['brand']} **(current food)**", f"{f['product']} - {f['variant']}", "Dry", f"{int(k)} / cup",
                     f"**{_cups(meal / k)}** cups" if meal and not x.growing else "-", "Mid"])
    for p in picks:
        if f and p["brand"] == f["brand"] and p["recipe"].endswith(f["variant"]):
            continue
        if p["type"] == "Fresh":
            amt = f"Order for **{n['total_kcal']:,} kcal/day**" if n else "Set by your vet's plan"
            kc = "Pre-portioned"
        elif p["kcal_per_cup"] and meal and not x.growing:
            kcup, kkg = float(p["kcal_per_cup"]), float(p["kcal_per_kg"])
            amt = f"**{_cups(meal / kcup)}** cups ({round(meal / kkg * 1000):,} g)"
            kc = f"{int(kcup)} / cup"
        else:
            amt = "Use the bag's puppy chart" if x.growing else "-"
            kc = f"{p['kcal_per_cup']} / cup" if p["kcal_per_cup"] else "See bag"
        rows.append([p["brand"], p["recipe"], p["type"], kc, amt, p["budget"]])
    if mapping.active_cancer(a):
        intro = f"Feed the food and amount your vet or oncologist advises. The brands below are for reference only; don't switch {c.name}'s food without asking them."
    elif rx:
        intro = f"{c.name} is on a prescription diet, so feed the amount your vet set. The brands below are for reference only; don't switch without your vet."
    elif x.growing:
        intro = (f"Puppies' portions change every few weeks with age and expected adult size, so use the puppy feeding chart on the bag and weigh {c.name} every 2 weeks. "
                 f"{'Feed 3-4 small meals a day.' if c.p.get('tiny') and x.months <= 5 else 'Feed 3 meals a day up to about 5 months, then 2.' if x.months <= 5 else 'Feed 2-3 meals a day.'} Pick a recipe made for {'large-breed ' if x.size in ('large', 'giant') else ''}puppies.")
    elif n:
        intro = (f"Daily amounts give {c.name} {c.his} meal calories ({meal:,} kcal; treats are on top, up to {n['treat_kcal']:,} kcal). "
                 f"Split them into {n['meals_per_day']} meals and use a standard 8 oz measuring cup" + (" or, better, a kitchen scale for a dog this small." if x.size == "small" else "."))
    else:
        intro = "We can't set amounts without a calorie target. Pick a food from the list and follow the bag's chart with your vet's advice."
    extra = [r for r in x.plan_rows("Meal plan") if r[0] in ("Working dogs", "Cold weather")]
    note = ("Calories per cup come from the brand or retailer label; some are third-party estimates. Labels change, so always check the bag. Switch foods gradually over 7 days. "
            + " ".join(f"{r[0]}: {r[1].lower()}." for r in extra) + " Naming brands needs a \"no paid placement / partner\" disclosure before launch.")
    return {"type": "table", "title": "How much to feed: pick one", "intro": intro,
            "columns": ["Brand", "Recipe", "Type", "kcal", "Amount / day", "Budget"], "rows": rows, "note": note}


def water(x):
    c, n = x.c, x.n
    w = c.weight or 0
    base = n["water_floz"] if n else round(w)
    up = max(base, round(w))
    more = (f"The common rule of thumb, 1 fl oz per pound, puts the upper end near {up} fl oz on hot or active days." if up > base * 1.15
            else f"{_cap(c.he)} may drink more on hot or active days.")
    out = [f"**How much:** a baseline of about **{base}** fl oz (about {_cups(base / 8)} cup{'s' if base / 8 > 1.1 else ''}) a day. {more} Let {c.him} drink freely; you don't need to measure.",
           "**Keep it fresh:** refill with fresh water at least daily and wash the bowl daily. Stainless steel or ceramic bowls are easiest to keep clean.",
           "**Make it easy:** keep a bowl on each floor and carry water on walks over 20 minutes. Soaking kibble or adding wet food adds water too."]
    if x.size in ("large", "giant"):
        out.append(f"**Around exercise:** offer small drinks often rather than letting {c.him} gulp a huge amount right before or after hard play. Gulping air and water is a bloat risk in deep-chested dogs.")
    out += ["**Avoid:** puddles, ponds and lakes with green scum. They can carry leptospirosis or toxic blue-green algae.",
            f"**Call your vet** if {c.he} suddenly drinks much more or much less than usual. Rising thirst can be an early sign of diabetes or kidney disease. Also call if you see dehydration signs: sticky gums, sunken eyes or skin that stays tented."]
    return out


def treats(x):
    c, n = x.c, x.n
    if "Prescription" in mapping.diets(x.a):
        return [f"On a prescription diet, ask your vet which treats are allowed; many vets suggest pieces of the diet itself or the matching prescription treats."]
    if mapping.active_cancer(x.a):
        return [f"Ask your vet or oncologist which treats suit {c.name}, and how many."]
    out = []
    if n:
        out.append(f"**Budget:** up to **{n['treat_kcal']:,}** kcal a day (10% of {c.his} calories). Training treats, chews and table scraps all count.")
    else:
        out.append("**Budget:** treats should stay under 10% of daily calories. Training treats, chews and table scraps all count.")
    out += x.rule("N04") or []
    out.append("**Make most treats veggies and fruit.** They're crunchy, filling and low in calories" + (f", which helps {c.name} lose {c.his} extra pounds." if x.overweight else "."))
    out += ["Cut everything into bite-size pieces, wash it, and serve plain: no butter, salt, seasoning or sauces.",
            f"Introduce one new food at a time and stop if {c.he} gets an upset stomach."]
    if n:
        t = n["treat_kcal"]
        if t >= 110:
            s = "**Sample day within budget (about 115-140 kcal):** 10 baby carrots, ½ cup blueberries or green beans, and 10-15 small training treats (check the bag's kcal)."
        elif t >= 50:
            s = "**Sample day within budget (about 50-75 kcal):** 5 baby carrots, ¼ cup blueberries or green beans, and 5-10 small training treats (check the bag's kcal)."
        else:
            s = f"**Sample day within budget (about {max(10, t - 10)}-{t} kcal):** 2-3 baby carrots or a few blueberries, and 3-5 tiny training treats (check the bag's kcal)."
        out.append(s)
    return out


def homemade(x):
    c = x.c
    return ["**Most online and cookbook recipes are not balanced.** A 2025 Texas A&M Dog Aging Project study found only about 6% of homemade dog recipes met essential nutrient needs. Calcium, zinc, vitamin D, vitamin E and choline are often missing.",
            f"**Safest path:** get a recipe made for {c.name} by a **board-certified veterinary nutritionist**, or build one in **BalanceIT**, which veterinarians recommend.",
            "**A balanced recipe always includes:** a cooked lean protein (chicken, turkey, lean beef, fish or eggs), a cooked carbohydrate (rice, oats, potato or sweet potato), vegetables, a measured oil for essential fats, **and a vitamin-mineral supplement made for homemade dog diets.** Without the supplement it is not complete.",
            "**Follow it exactly.** Weigh ingredients on a kitchen scale and don't swap ingredients or skip the supplement or calcium without asking the nutritionist.",
            "Cook meat and eggs thoroughly, use no salt, onion, garlic or seasoning, refrigerate portions for up to 3 days and freeze the rest.",
            "Plan vet rechecks 2-3 times a year (weight, body condition, and blood work if your vet advises)."]


# =============================== ACTIVITY ===============================
def activity(x):
    c, a = x.c, x.a
    t = x.s.get("activity_target_min") or 60
    m = int(x.r.get("activity_min_per_day", 0))
    brachy = c.p.get("brachycephalic") in ("yes", "mild")
    blocks = [told([("Activity level", a.get("activity_level")), ("Minutes a day", a.get("activity_minutes")), ("Lifestyle", _list(a.get("lifestyle"))),
                    ("Body condition", None if c.preg else mapping.bcs_text(a)), ("Conditions", _list(a.get("conditions")))])]
    how = x.rule("A01") or [f"Aim for about **{t}** minutes a day, split into 2-3 sessions."]
    how.append("Each of these counts as roughly **30 minutes of walking**:")
    equiv = ["10 min of fetch or running", "15 min of swimming", "30 min brisk walk", "10 min of training or sniff games (brain work tires dogs too)"]
    if brachy:
        equiv = ["15 min of gentle indoor play", "30 min easy walk in the cool part of the day", "10 min of training or sniff games (brain work tires dogs too)"]
    ideas = practical(x, brachy)
    preg = c.repro in ("pregnant", "nursing")
    if preg:   # activity drops in pregnancy and nursing: gentle-movement advice replaces the target and the sample day
        x.rule("A02")   # breed-group ideas (fetch, swimming) don't suit a pregnant or nursing dog
        blocks += pairs([card("How much", x.rule("A06") or [], bullets=PREG_EQUIV), card("Practical ways to do it", [], bullets=preg_ideas(x))])
        blocks.append({"type": "cards", "cards": [sample_day_preg(x)]})
    else:
        blocks += pairs([card("How much", how, bullets=equiv), card("Practical ways to do it", x.rule("A02") or [], bullets=ideas)])
        blocks.append({"type": "cards", "cards": [sample_day(x, t, brachy)]})
    ex = x.extras("A")
    if ex:
        blocks += pairs(ex)
    blocks.append(joint_table(x))
    blocks.append({"type": "cta", "examples": "limping, stiffness after rest, bunny-hopping, or tiring much faster than usual"})
    blocks.append({"type": "reminders", "items": ["Morning and evening walks at set times"] + (["Midday break or dog-walker visit"] if x.r.get("hours_alone", 0) >= 6 else [])
                   + (["Weekend swim or longer outing"] if not brachy and not x.puppy else [])})
    blocks.append(links(["Fetch and sniff games for busy days", "Building up to jogging with your dog safely" if not brachy and x.size != "small" else "Indoor games for small or flat-faced dogs"],
                        (["Ball launcher", "Hands-free running leash"] if x.size in ("medium", "large", "giant") and not brachy else ["Snuffle mat", "Treat-dispensing puzzle toy"]) + ["Collapsible travel water bowl"]))
    intro = (f"This section aims to give {c.name} the right amount of activity, with insights tailored to {c.his} breed, age{' and joints' if c.p.get('joint_risk') else ''}, "
             "and practical options that fit into a busy day. It starts with how much exercise " + c.he + " needs, offers easy ways to reach it and a sample day, "
             "then shows how to adjust activity safely as " + c.his + " needs change.")
    if preg:
        intro += f" While {c.he} is {'pregnant' if c.repro == 'pregnant' else 'nursing'} it focuses on gentle, safe movement, and activity is not scored until the puppies are weaned."
    return intro, blocks


PREG_EQUIV = ["Gentle leash walks, for as long as she is comfortable", "A slow sniff walk where she sets the pace", "Calm indoor games, like hiding treats to find", "Plenty of rest"]


def preg_ideas(x):
    c = x.c
    if c.repro == "nursing":
        return ["Short outings close to home, then straight back to the puppies.", "A \"find it\" game with treats from the daily food, indoors or in the yard.", "A clean, warm, dry bed for rest."]
    return [f"Easy leash walks at {c.his} pace.", "A \"find it\" game with treats from the daily food, indoors or in the yard.", "A soft bed in the quiet spot you are preparing for the birth."]


def sample_day_preg(x):
    c = x.c
    if c.repro == "nursing":
        return card(f"Sample day for {c.name} (while nursing)", ["**Morning:** short, easy walk close to home, then straight back to the puppies", "**Midday:** quick potty break and quiet time",
                    "**Evening:** short, easy walk or a calm sniff in the yard",
                    f"*Rest is part of the plan. Go to a vet now if {c.he} pants heavily and is restless, trembling or stiff.*"])
    return card(f"Sample day for {c.name} (while pregnant)", [f"**Morning:** easy leash walk at {c.his} pace", "**Midday:** potty break and gentle sniff games", "**Evening:** short, easy walk",
                f"*Stop whenever {c.he} seems tired. See the vet table in the Medical section for signs that can't wait.*"])


def practical(x, brachy):
    c, a, g = x.c, x.a, x.p.get("group")
    out = []
    if brachy:
        out += ["Two or three 10-15 min walks in the coolest part of the day, on a harness.", "Indoor fetch down a hallway for 5 min.", "Hide treats around the house for a 10-min \"find it\" game.", "Short training sessions: sit, down, touch."]
    elif x.size == "small" or g == "Toy":
        out += ["Two 15-20 min walks around the neighborhood, letting " + c.him + " sniff.", "Indoor fetch or tug for 10 min.", "Hide treats around the house for a 10-min \"find it\" game.", "A puzzle feeder for one meal a day."]
    else:
        if g in ("Sporting", "Designer", "Mixed", "Herding", "Working"):
            out.append("Throw a ball for 10-15 min in a fenced, off-leash dog park.")
        if not x.puppy and x.size != "giant":
            out.append("Jog together for 15 min on grass or trail. Build up slowly and avoid hot pavement.")
        out.append(f"Two 30-min walks around the neighborhood, letting {c.him} sniff.")
        if _any(a.get("lifestyle"), "Swimming/water") or g in ("Sporting",):
            out.append("Swim 15 min at a dog-friendly lake or beach. It's easy on the joints.")
        out.append("Hide treats around the yard or house for a 10-min \"find it\" game.")
        if g == "Herding":
            out.append("Agility or herding-ball games: they use brain and body together.")
        if g == "Hound":
            out.append("A slow \"sniffari\" walk where " + c.he + " chooses the route.")
    return out


def sample_day(x, t, brachy):
    c = x.c
    if x.puppy:
        paras = [f"**Morning:** 5-10 min of free play and a short walk; a 5-min training game.",
                 "**Midday:** potty break and gentle play on soft ground.",
                 "**Evening:** short walk to meet new sights and sounds (socialization) and a 5-min training game.",
                 "*Puppies need lots of naps. Stop before " + c.he + " gets overtired, and avoid forced running and repeated jumping.*"]
        return card(f"Sample day for {c.name}", paras)
    mor = max(10, round(t * 0.5 / 5) * 5)
    mid = 10 if t >= 45 else 5
    eve = max(5, t - mor - mid + 10)
    ball = "rolling the ball along the ground rather than throwing it high" if c.p.get("joint_risk") else "or a game of tug"
    paras = [f"**Morning:** {mor - 10}-min walk + 10 min {'fetch, ' + ball if not brachy else 'indoor play'}" if mor > 15 else f"**Morning:** {mor}-min walk",
             f"**Midday:** {mid}-min potty break{' or dog walker' if x.r.get('hours_alone', 0) >= 6 else ''}",
             f"**Evening:** {max(5, eve - 10)}-min walk + 10-min sniff game" + (" (swap in a 15-min swim on weekends)" if not brachy and x.size != "small" else ""),
             f"*Exercise in the cooler part of the day in summer. Stop and call your vet if {c.he} limps, coughs, or tires much faster than usual.*"]
    total = mor + mid + max(5, eve - 10) + 10
    return card(f"Sample day for {c.name} ({total} min)", paras)


def joint_table(x):
    c = x.c
    rows = [[f"**Breed prone to hip or elbow dysplasia** (Goldens, Labs, German Shepherds), or {c.fixed} before 1 year", "Leash walks on grass or trails, swimming, hill walking at a slow pace, sniff games. Keep the dog lean.", "Repeated high ball or frisbee throws, jumping in and out of cars or onto beds, sudden sharp turns, long runs on pavement"],
            ["**Hip dysplasia diagnosed**", "2-3 short walks a day (15-20 min each), swimming or underwater treadmill with a rehab vet, gentle strengthening exercises your vet shows you, rugs or traction on slippery floors, a ramp for the car", "Weekend-only long hikes, rough play with other dogs, stairs where you can avoid them, forcing a sore dog to keep going"],
            ["**Cruciate (CCL) tear, or after TPLO surgery**", "Follow your surgeon's rehab plan exactly. It's usually strict crate or room rest with short leash-only potty walks at first, then walks lengthened gradually over about 8-12 weeks, often with physical therapy. Return to full activity only after your vet clears the dog (often around 4-6 months).", "Off-leash running, jumping and stairs during recovery. Many dogs later tear the other knee, so keep the dog lean and avoid explosive play afterwards too."],
            ["**Arthritis or senior dog**", "Same amount of gentle exercise every day, a 5-min slow warm-up, shorter and more frequent walks, a soft orthopedic bed, and pain control from your vet", "Long rests followed by long outings; letting stiffness go unmentioned. Limping is pain, not \"just age\"."],
            ["**Large-breed puppy** (growth plates open until about 12-18 months)", "Free play on soft ground, short walks, puppy classes", "Forced jogging or running beside a bike, long hikes, repeated jumping, until your vet says growth is done"],
            ["**Overweight dog**", "Start with walking; add 5 min a week. Weight loss alone often eases joint pain.", "Jumping straight to running or long hikes"]]
    if x.size == "small" or "patellar" in x.preds or "kneecap" in x.preds:
        rows.insert(2, ["**Kneecap that slips (patellar luxation)**, common in small breeds", "Short, steady walks, keeping the dog lean, ramps or steps to furniture", "Jumping off sofas and beds, long sessions of high-speed fetch"])
    mine = []
    if c.p.get("joint_risk"):
        mine.append(f"as a {'dog this size' if c.p.get('generic') else c.p['display_breed']}{' who is ' + c.fixed if x.a.get('spay_neuter') == 'Spayed / Neutered' else ''}, favor walking and swimming and keep ball play low and short")
    if x.overweight:
        mine.append("build up slowly while " + c.he + " loses weight")
    if c.stage in ("Senior", "Geriatric"):
        mine.append("keep walks shorter and more frequent")
    if x.growing and x.size in ("large", "giant"):
        mine.append("stick to free play until growth is done")
    if not mine:
        mine.append(f"keep activity steady from day to day")
    note = (f"*Why lean matters: in Purina's 14-year Labrador Retriever study (Kealy et al., JAVMA 2002), dogs kept lean lived about 1.8 years longer and developed hip osteoarthritis later than their heavier littermates.* "
            f"**For {c.name}:** {_join(mine)}. See your vet if {c.he} limps, is stiff after rest, bunny-hops when running, or struggles to get up. *Spencera doesn't diagnose joint disease.*")
    return {"type": "table", "title": "Adjust activity for joint conditions and age",
            "intro": "For dogs at risk of, or living with, a joint problem, the goal changes from \"tire them out\" to **steady, low-impact movement every day**. Frequent short sessions are better than one long or intense one.",
            "columns": ["Condition or stage", "Do", "Avoid"], "rows": rows, "note": note}


# =============================== BEHAVIORAL ===============================
def behavioral(x):
    c, a = x.c, x.a
    beh = [b for b in (a.get("alone_behaviors") or []) if b != "None"]
    hrs = x.r.get("hours_alone", 0)
    blocks = [told([("Training", a.get("training_level")), ("Crate trained", a.get("crate_trained")), ("Hours alone a day", a.get("hours_alone")),
                    ("When alone or stressed", _list(beh)), ("Lifestyle", _list(a.get("lifestyle")))])]
    tr = ["**Basic obedience:** sit, stay, come, leave it and loose-leash walking. Train in 5-10 min sessions, 2-3 times a day, rewarding with treats and praise. Never punish."]
    tr += x.rule("B04") or []
    tr.append("**Crate training:** make the crate a cozy den with a bed and a chew. Feed meals in it and build up alone time slowly. Never use it as punishment.")
    tr += x.rule("B05") or []
    if x.puppy:
        pot = [f"Puppies can usually hold it for about their age in months plus one, in hours. At {x.months} month{'s' if x.months != 1 else ''}, take {c.name} out about every {min(x.months + 1, 6)} hours in the day,",
               "plus after waking, eating, playing and before bed. Reward outside straight away."]
    else:
        pot = [f"Adults: let {c.him} out **3-5 times a day**: first thing, after meals, midday and before bed.", "Try not to leave an adult dog more than 6-8 hours without a break."]
    if hrs >= 6:
        pot.append(f"{c.name} is alone {int(hrs)}+ hours, so add a midday walker or visit.")
    if "House-training accidents" in beh:
        pot.append("Accidents in a house-trained dog can be a bladder infection or other illness, so check with your vet before retraining.")
    blocks += pairs([card("Training", tr), card("Potty breaks", pot)])
    toys = ["Keep 3-4 toys out and **rotate them weekly** so they stay new.",
            f"Give a stuffed rubber food toy or puzzle feeder when you leave. Chewing {c.his} own toy beats chewing your shoes."]
    if "Chews/destroys things" in beh or x.puppy:
        toys.append(f"Put shoes and cords out of reach while {c.he} learns.")
    blocks.append({"type": "cards", "cards": [card("Toys to keep busy", toys)]})
    sz = {"small": "small", "medium": "medium-sized", "large": "large", "giant": "giant"}[x.size]
    blocks.append({"type": "table", "title": "Safe vs. unsafe toys", "columns": ["Safer choices", "Avoid"], "rows": [
        [f"Durable rubber toys sized for {sz} dogs (stuffable)", "Balls or toys small enough to fit fully in the mouth (choking)"],
        ["Puzzle feeders and snuffle mats", "Cooked bones (they splinter) and rawhide (choking, blockage)"],
        ["Rope and tug toys, with supervision", "Antlers, bones, hooves and other very hard chews (broken teeth). Fingernail test: if it doesn't dent, it's too hard."],
        ["Plush toys built for chewers, with supervision", "Socks, string, ribbon, hair ties and toys with loose eyes or squeakers once torn"],
        [f"Tennis-style balls larger than {c.his} throat", "Sticks and rocks"]], "note": "Throw a toy away once it's torn or small enough to swallow."})
    high = a.get("activity_level") in ("High", "Very High")
    if beh or high or hrs > 8:
        alone = ["Leave the **TV or radio on low** (talk radio or calm music) so the house isn't silent.",
                 f"Leave a **worn T-shirt or cloth with your scent** in {c.his} bed. Your smell helps {c.him} feel you're around.",
                 "Exercise before you leave, and keep goodbyes and hellos calm and low-key."]
        alone += (x.rule("B01") or []) + (x.rule("B02") or [])
        alone.append(f"If {c.he} howls, drools, scratches doors or destroys things every time you leave, it may be separation anxiety. Ask your vet or a certified trainer.")
        blocks.append({"type": "cards", "cards": [card("When home alone", alone)]})
    leash = {"columns": ["Good choices", "Avoid"], "rows": [
        ["**6-ft fixed leash** (nylon, leather or biothane) for everyday walks", "**Retractable leashes:** poor control near traffic, and the cord can cause burns, cuts and finger injuries"],
        ["**Front-clip no-pull harness** for dogs who pull. It turns the dog gently toward you without pressure on the throat.", "**Choke chains and prong collars:** they can injure the neck and eyes and add fear and stress"],
        ["**Flat collar** with ID tags; a **martingale** for dogs who back out of collars" if not (c.p.get("brachycephalic") in ("yes", "mild") or x.size == "small") else "**Flat collar** for ID tags only; walk on a **harness**, since small and flat-faced dogs have delicate windpipes", "**Shock (e-) collars** for walking or training"],
        ["**15-30 ft long line** clipped to a harness for recall practice in open spaces", "Clipping a long line to the collar, which can jerk the neck"]] + (
        [["**Head halter** (only after gradual introduction with treats) for strong pullers", "Jerking on a head halter, or leaving a dog tied up unattended"]] if x.size in ("large", "giant") else [])}
    bark = {"columns": ["Not recommended", "Why"], "rows": [
        ["Shock / e-collars and automatic \"bark collars\"", "Pain and fear; can trigger aggression. Veterinary behaviorists (AVSAB) advise against aversive tools."],
        ["Citronella or spray collars", "Still aversive; they can go off from other dogs' barks and don't fix the cause"],
        ["Ultrasonic devices", "Little evidence they work, and they can distress your dog and other pets"],
        ["Debarking surgery", "The AVMA strongly discourages it: it doesn't address why the dog barks and often doesn't stop the barking"]]}
    blocks += pairs([card("Safe leashes, collars & harnesses", table=leash,
                          note="Fit check: two fingers should slide under a collar or harness strap. Add reflective gear for dark walks. Keep the microchip registration current; tags fall off. Reward walking on a loose leash with treats and stop whenever the dog pulls."),
                     card("Safe bark control",
                          ["Barking is communication. Find out **why** the dog barks (alerting at windows, boredom, fear, being left alone, or wanting attention) and treat the cause.",
                           "**Meet needs first:** enough exercise and brain games (see Activity) solves a lot of boredom barking.",
                           "**Window barking:** block the view with frosted window film or close blinds, and play white noise or the radio.",
                           "**Teach \"quiet\":** after 2-3 barks, say \"quiet\" calmly, wait for a pause, then reward. Also reward calm, quiet moments.",
                           "**Attention or demand barking:** don't answer it. Turn away, then reward the first moment of quiet.",
                           "**Fear of triggers** (doorbell, other dogs): pair the trigger, at a distance the dog can handle, with high-value treats, and build up slowly.",
                           "**Don't yell;** to a dog it sounds like you're barking too."], table=bark,
                          note="If barking starts suddenly or changes, especially in an older dog, it can signal pain, hearing loss or cognitive decline, so check with your vet. For ongoing problems, work with a certified trainer (CPDT-KA or KPA-CTP) who uses reward-based methods, or a veterinary behaviorist (DACVB).")])
    ex = x.extras("B")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "sudden fear or aggression, destruction or howling when left alone, or accidents in a house-trained dog"})
    rem = ["Training sessions: 5-10 min, 2-3 times a day", "Potty breaks: every few hours while you're home", "Toy rotation: weekly"]
    if beh or hrs >= 6:
        rem.append("Before you leave: stuffed food toy, TV or radio on, scented cloth in the bed")
    blocks.append({"type": "reminders", "items": rem})
    blocks.append(links(["Sit, stay, come in 5-minute sessions", "Crate training step by step", "Home alone: calm departures", "Teaching \"quiet\" with rewards", "Loose-leash walking in a front-clip harness"],
                        [f"Stuffable rubber chew toy ({'small' if x.size == 'small' else 'large' if x.size in ('large', 'giant') else 'medium'})", "Puzzle feeder", "Snuffle mat", "Front-clip no-pull harness",
                         "6-ft fixed leash (nylon, leather or biothane)", "15-30 ft long line for recall training"]))
    intro = (f"This section focuses on {c.name}'s happiness and confidence, at home and out in the world. It offers simple, reward-based guidance on training, potty breaks, toys and time alone, "
             "along with safe choices for leashes and harnesses and gentle ways to manage barking.")
    return intro, blocks


# =============================== HYGIENE ===============================
BRUSH = {
    "Short": ("1x a week; more in shedding season", "Rubber curry brush or bristle brush. It lifts dead hair and spreads skin oils."),
    "Medium": ("2x a week", "Slicker brush and a metal comb. Check behind the ears and under the legs for tangles."),
    "Long or double": ("2-3x a week; daily in spring and fall shedding", "Slicker brush plus undercoat rake. Check behind the ears and the \"pants\" for mats. Don't shave a double coat."),
    "Curly (poodle-type)": ("3x a week to daily; professional groom every 4-6 weeks", "Slicker brush and comb down to the skin; mats form fast in curly coats."),
    "Hairless": ("No brushing; skin care 2-3x a week", "Wipe the skin, use a dog-safe moisturizer, and a dog-safe sunscreen outdoors as your vet advises."),
}


def hygiene(x):
    c, a = x.c, x.a
    coat = a.get("coat_type") or ("Long or double" if c.p.get("group") in ("Sporting", "Herding", "Working") else "Short")
    blocks = [told([("Coat type", a.get("coat_type")), ("Brushing a week", a.get("coat_brushing")), ("Nail trims", a.get("nails")), ("Ear shape", a.get("ear_shape")),
                    ("Ear checks", a.get("ear_checks")), ("Ears", _list(a.get("ears"))), ("Eyes", _list(a.get("eyes"))), ("Coat & skin", _list(a.get("coat_skin"))),
                    ("Dental health", a.get("dental_health")), ("Home dental care", _list(a.get("dental_routine")))])]
    how, often = BRUSH.get(coat, BRUSH["Short"])[1], BRUSH.get(coat, BRUSH["Short"])[0]
    rows = [[f"**Brushing** ({coat.lower()} coat)", often, how]]
    if coat in ("Long or double", "Short", "Medium"):
        rows.append(["**Loose hair (deshedding)**", "1-2x a week, 10-15 min; more in spring and fall",
                     "A deshedding comb such as the FURminator pulls out loose undercoat before it lands on your floor. Use it on a dry, brushed coat with light strokes, and don't overdo it, which can irritate skin."
                     + (" A wide-tooth metal comb finishes behind the ears and on the \"pants\"." if coat == "Long or double" else "")])
    if coat != "Hairless":
        rows.append(["**Hair around the house**", "Vacuum 2-3x a week in shedding season; wash bedding weekly", "A pet-hair vacuum with a motorized brush tool lifts hair from couches, dog beds and the car. Vacuuming also cuts dander for allergy-prone family members."])
    rows += [["**Nail trim**", "Every 3-4 weeks", "If you hear clicking on the floor, they're too long. Trim small bits and avoid the pink quick. A vet or groomer can do it."],
             ["**Ears**", "Check weekly; clean after swimming or baths",
              ("Floppy ears trap moisture. " if a.get("ear_shape") == "Floppy" else "") + "Use a vet-approved cleaner and cotton (no swabs deep inside). See your vet for redness, smell, discharge or head shaking."],
             ["**Paws**", "Check weekly and after hikes", "Look for cracks, dryness, cuts or burrs between the toes. Trim fur between the pads, use a dog-safe paw balm, and rinse off winter road salt."],
             ["**Nose**", "Glance daily", "A dry nose alone is normal. Cracked, crusty, bleeding or color-changing skin needs a vet visit."],
             ["**Teeth**", "Daily if possible, at least 3x a week", "See **Dental care, step by step** below: water additive, dental chew, then brushing with dog toothpaste only (human paste may contain xylitol, which is toxic)."],
             ["**Bath**", "Every 4-8 weeks, or when dirty", "Use dog shampoo and rinse well. Dry thoroughly, especially the ears."],
             ["**Eyes & skin**", "While brushing", "Look for discharge, hot spots, lumps and ticks." + (" Wipe tear stains daily with a damp cloth." if "Tear staining" in (a.get("eyes") or []) else "")]]
    if c.p.get("brachycephalic") in ("yes", "mild"):
        rows.append(["**Face folds**", "Wipe 2-3x a week", "Clean and dry skin folds gently; redness or smell needs a vet."])
    blocks.append({"type": "table", "title": "Grooming routine", "columns": ["Task", "How often", "How"], "rows": rows})
    # Dr. Anil, 22 Dec 2026: daily brushing, one VOHC-accepted chew for healthy adults, and no antlers for any dog
    sore = a.get("dental_health") in ("Damaged", "Significant Buildup", "Bleeding Gums", "Inflamed Gums")
    first = ("Puppy teeth are fragile, so ask your vet which chew is safe. " if x.puppy else f"With {c.his} dental problems, ask your vet before giving any chew. " if sore
             else "Older teeth break more easily, so ask your vet which chew suits. " if c.stage == "Senior" else "")
    chew = ["**2. Chew: VOHC-accepted dental chew**", "One a day, supervised", first + f"Pick one in the right size for {c.name}, count it in the treat budget, and stay with {c.him} while {c.he} chews. "
            "**Avoid antlers, bones, hooves and other very hard chews,** because they can break teeth."]
    blocks.append({"type": "table", "title": "Dental care, step by step", "intro": "Most dogs show signs of dental disease by age 3. Use these three steps together; each one adds to the last.",
                   "columns": ["Step", "How often", "How to do it safely"], "rows": [
                       ["**1. Liquid teeth cleaner in the water**", "Daily, in fresh water", "Add the measured amount to the water bowl each day. Choose a **dog-specific, xylitol-free** product, ideally with the VOHC (Veterinary Oral Health Council) seal. Keep a plain-water bowl available too if the dog drinks less, and stop if there's an upset stomach. Water additives help freshen breath and slow plaque, but they don't replace brushing."],
                       chew,
                       ["**3. Brushing** (the most effective step)", "Daily is best; at least 3x a week", "Brush every day if you can. Use a dog toothbrush or finger brush and **dog toothpaste only**. Lift the lip and brush the outer surfaces of the back teeth with small circles for about 30 seconds per side. Start slowly with a taste of paste, then a few teeth, and reward after."]],
                   "note": "Ask your vet to check the teeth at each annual exam; most dogs need a professional cleaning under anesthesia at some point. Bad breath, red gums, loose teeth or dropping food are signs to book a visit."
})
    x.used.update({"H01", "H03", "H05"})
    skin_risk = [w for w, label in (("atopic", "skin allergies"), ("dermatitis", "skin allergies"), ("allerg", "skin allergies"), ("hypothyroid", "an underactive thyroid"), ("seborrh", "greasy, flaky skin")) if w in x.preds]
    labels = list(dict.fromkeys(label for w, label in (("atopic", "skin allergies"), ("dermatitis", "skin allergies"), ("allerg", "skin allergies"), ("hypothyroid", "an underactive thyroid"), ("seborrh", "greasy, flaky skin")) if w in x.preds))
    vet = []
    if labels:
        vet.append(f"**{c.breed_plural} are prone to** {_join(labels)}, which show up in the skin and coat.")
    vet += ["Book a visit for: constant scratching, licking or chewing paws; repeated ear infections; red, greasy or smelly skin; hair loss or a thin, dull coat; weight gain with low energy (possible thyroid); or a **hot spot** (a wet, red, painful patch that spreads fast).",
            "Don't put human creams, tea tree oil or other essential oils on your dog's skin; some are toxic if licked.",
            "New lumps, or a sore that won't heal, need a check within a week or two."]
    healthy = ["**Feed it from the inside:** a complete, balanced diet supplies the protein, zinc, vitamins A and E and omega-6 fats a coat needs. Fish oil (omega-3 EPA and DHA) can help itchy or dry skin; ask your vet for the dose.",
               ("**Brush regularly:** it spreads natural skin oils, removes dead undercoat so skin can breathe, and lets you spot problems early." if coat != "Hairless" else "**Protect bare skin:** keep it clean and moisturized and limit strong sun."),
               "**Bathe only when needed** (every 4-8 weeks) with a gentle dog shampoo, such as oatmeal. Bathing too often or using human shampoo strips oils and dries the skin. Rinse thoroughly.",
               f"**Dry {c.him} all the way to the skin** after baths and swims." + (" A damp undercoat is the most common start of \"hot spots\"." if coat == "Long or double" else ""),
               "**Keep up flea control year-round.** Flea allergy is one of the most common causes of itchy skin in dogs.",
               "In dry winter air, a humidifier can help flaky skin." + (" Never shave a double coat; it protects against sun and heat." if coat == "Long or double" else "")]
    blocks += pairs([card("Healthy skin & coat", healthy), card("When skin needs a vet", vet)])
    ex = x.extras("H")
    if ex:
        blocks += pairs(ex)
    blocks.append({"type": "cta", "examples": "itching, hot spots, ear odor or head shaking, cracked paws, or a hair-loss patch"})
    tgt = x.r.get("brushing_target_per_week")
    rem = [f"Brushing: {BRUSH.get(coat, BRUSH['Short'])[0]}" if coat != "Hairless" else "Skin care: 2-3x a week", "Nail trim: every 3-4 weeks",
           "Ear check: weekly" + (", and after every swim" if _any(a.get("lifestyle"), "Swimming/water") else ""), "Paw and nose check: weekly",
           "Dental water additive: daily, in fresh water", "Dental chew: daily, supervised", "Teeth brushing: daily", "Bath: every 4-8 weeks"]
    blocks.append({"type": "reminders", "items": rem})
    big = x.size in ("large", "giant")
    blocks.append(links(["Brushing your dog's coat type", "Trimming nails without hitting the quick", "Cleaning ears and checking paws", "Dental care in 3 steps: water additive, safe chewing, brushing"],
                        ([{"name": "FURminator Long Hair deShedding Tool, Large (for dogs over 50 lb)", "url": "https://www.furminator.com"}] if coat == "Long or double" and big else
                         [{"name": "FURminator deShedding Tool sized for your dog", "url": "https://www.furminator.com"}] if coat in ("Long or double", "Short", "Medium") else [])
                        + ["Pet-hair hand vacuum (couches, dog beds, car)" if coat != "Hairless" else "Dog-safe sunscreen", "Brush set for your dog's coat", "Quiet nail grinder",
                           "Dog dental water additive (xylitol-free, VOHC-accepted)", "Dog toothbrush & enzymatic toothpaste kit", "Paw balm"]
                        + ["VOHC-accepted dental chews sized for your dog"]))
    intro = (f"This section covers the everyday grooming that keeps {c.name} comfortable and healthy, from {c.his} coat, nails, ears and paws to {c.his} teeth and skin. "
             "It sets out a simple routine, a step-by-step dental care plan, and the signs that mean it is time to see your vet.")
    return intro, blocks


BUILDERS = {"medical": medical, "nutritional": nutrition, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}


def build(c, fired, plan, areas_scored):
    """Return the area sections for areas_scored, in report order."""
    x = S(c, fired, plan)
    out = {}
    for k in ("medical", "nutritional", "activity", "behavioral", "hygiene"):
        if k in areas_scored:
            intro, blocks = BUILDERS[k](x)
            out[k] = {"intro": intro, "blocks": blocks}
    return out
