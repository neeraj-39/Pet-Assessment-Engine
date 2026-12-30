"""Input fields for the Pet Parent App health assessment, Animal type: Horse.

The horse counterpart of engine/dog/inputs.py. Same four screens (Step 1-4) and the same field format.
Scope: horses and ponies (with miniatures and drafts), United States, pounds and Fahrenheit. Foster and rescue horses get the same questions.
Everything here is "Proposed" until an equine veterinarian has reviewed it.
"""
from . import urgency

CORE_STATUS = ["Up to date", "Overdue", "Not sure"]
LAST_DONE = ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]
SURGERIES = ["None", "Colic surgery", "Wound repair", "Fracture repair", "Castration", "Dental work (floating, wolf teeth)", "Eye surgery", "Laminitis treatment or hoof surgery", "Not sure"]
DONKEY = "Donkey or mule"
STOP_MESSAGE = ("This health check covers horses and ponies only. Donkeys and mules have different needs, "
                "so please ask your vet for advice made for them.")
BCS_LABELS = {
    "Extremely thin": "Extremely thin: bones stick out everywhere, no fat can be felt",
    "Very thin": "Very thin: ribs, spine and hip bones stand out",
    "Thin": "Thin: ribs are easy to see",
    "Ideal": "Ideal: ribs can be felt but not seen, back is level",
    "Overweight": "Overweight: ribs are hard to feel, soft fat at the withers, neck or tailhead",
    "Obese": "Obese: a crease down the back, bulging fat at the neck, shoulders or tailhead",
    "Not sure": "Not sure"}


def months(a):
    v = a.get("age")
    if v is None:
        return None
    return int(v.get("years") or 0) * 12 + int(v.get("months") or 0) if isinstance(v, dict) else int(v)


def _is(field, *values):
    return lambda a: a.get(field) in values


def _has(field, *values):
    return lambda a: any(v in (a.get(field) or []) for v in values)


def _older(m):
    return lambda a: months(a) is None or months(a) >= m


def mare_asked(a):
    """Asked right after sex. VALIDATE: the youngest age to ask about pregnancy (proposed: 12 months)."""
    return a.get("sex") == "Mare" and _older(12)(a)


def in_foal(a):
    return a.get("mare_status") in ("In foal or might be", "In foal and nursing a foal")


def nursing(a):
    return a.get("mare_status") in ("Nursing a foal", "In foal and nursing a foal")


def _sex_words(a):
    young = months(a) is not None and months(a) < 48
    return {"Mare": "Filly (female)" if young else "Mare (female)", "Gelding": "Gelding (castrated male)",
            "Stallion": "Colt (not gelded)" if young else "Stallion (not gelded)"}


def _weigh_options(a):
    """The girth formula was made for adult light horses, so ponies, miniatures, drafts and youngsters don't see it."""
    out = ["Scale", "Weight tape"]
    if a.get("horse_type") == "Horse" and _older(24)(a):
        out.append("I can measure girth and length")
    return out + ["Best guess"]


def _grain(a):
    return a.get("grain_units") in ("lb a day", "scoops a day")


def _insulin_risk(a):
    return any(x in (a.get("conditions") or []) for x in ("Laminitis (ever)", "EMS or insulin problems", "PPID (Cushing's)")) \
        or a.get("neck_crest") in ("Thick and firm", "Large or drooping") or a.get("body_condition") in ("Overweight", "Obese")


def _ridden(a):
    return a.get("work_level") in ("Light work", "Moderate work", "Heavy work", "Very heavy work")


_M = ["Scale", "Weight tape", "Best guess"]
F1, F2, F3, F4 = "Horse profile", "Concerns today", "Feeding, turnout and work", "Health background"

FIELDS = [
    # ---------------- Step 1: horse profile ----------------
    dict(id="species", step=1, section=F1, label="Animal type", type="single", options=["Horse"], required=True),
    dict(id="pet_name", step=1, section=F1, label="Horse's name", type="text", required=True),
    dict(id="owner_name", step=1, section=F1, label="Owner name", type="text", required=False),
    dict(id="horse_type", step=1, section=F1, label="Which best describes your horse?", type="single",
         options=["Horse", "Pony", "Miniature horse", "Draft horse", DONKEY], required=True),
    dict(id="breed", step=1, section=F1, label="Breed (type to search; pick Mixed or unknown if you're not sure)", type="breed", required=True),
    dict(id="age", step=1, section=F1, label="Age", type="age", required=True, max_years=45, help="0-45 years"),
    dict(id="sex", step=1, section=F1, label="Sex", label_fn=lambda a: "Sex", labels_fn=_sex_words, type="single", options=["Mare", "Gelding", "Stallion"], required=True),
    dict(id="mare_status", step=1, section=F1, label="Is she in foal (or might be), nursing a foal, or in season now?", type="single",
         options=["No", "In foal or might be", "Nursing a foal", "In foal and nursing a foal", "In season"], required=False, show_if=mare_asked),
    dict(id="months_in_foal", step=1, section=F1, label="How many months in foal, if you know?", type="number", required=False, min=0, max=13, show_if=in_foal),
    dict(id="foal_age_months", step=1, section=F1, label="How old is the foal she is nursing, in months?", type="number", required=False, min=0, max=12, show_if=nursing),
    dict(id="height_hands", step=1, section=F1, label="Height at the withers, in hands", type="number", required=False, min=4, max=20.9),
    dict(id="weight_method", step=1, section=F1, label="How do you know the weight?", type="single", options=_M, options_fn=_weigh_options, required=True),
    dict(id="weight", step=1, section=F1, label="Current weight", type="weight", required=True, min=30, max=3000, kg_range=(14, 1360), show_if=_is("weight_method", *_M)),
    dict(id="girth_in", step=1, section=F1, label="Heart girth, in inches (around the chest, behind the elbows and withers)", type="number", required=True, min=40, max=100,
         show_if=_is("weight_method", "I can measure girth and length")),
    dict(id="length_in", step=1, section=F1, label="Body length, in inches (point of shoulder to point of buttock)", type="number", required=True, min=40, max=100,
         show_if=_is("weight_method", "I can measure girth and length")),

    # ---------------- Step 2: Anything worrying you today? ----------------
    dict(id="concerns", step=2, section=F2, label="Anything worrying you today? (pick all that apply)", type="multi", options=["None"] + urgency.CONCERNS,
         options_fn=lambda a: ["None"] + urgency.concerns_for(a), required=True, help="Signs marked as an emergency stop the assessment so you can get help first."),
    dict(id="off_feed_signs", step=2, section=F2, label="You said your horse isn't eating. Do you also see any of these? (pick all that apply)", type="multi",
         options=[urgency.OFF_FEED_NONE] + urgency.OFF_FEED_SIGNS, required=True, show_if=lambda a: urgency.OFF_FEED in (a.get("concerns") or [])),
    dict(id="concerns_other", step=2, section=F2, label="Anything else worrying you? (type it, optional)", type="text", required=False,
         help="If this describes an emergency, the health check stops so you can get help first."),

    # ---------------- Step 3: feeding, turnout and work ----------------
    dict(id="forage_types", step=3, section=F3, label="What forage does your horse get? (pick all that apply)", type="multi",
         options=["Grass hay", "Alfalfa hay", "Mixed grass and alfalfa hay", "Haylage", "Pasture", "Cubes or pellets", "Not sure"], required=True),
    dict(id="hay_units", step=3, section=F3, label="How do you measure hay? (units)", type="single", options=["lb a day", "flakes a day", "Free choice (always there)", "No hay"], required=True),
    dict(id="hay_quantity", step=3, section=F3, label="How much hay a day?", type="number", unit_field="hay_units", required=False, min=0, max=80, show_if=_is("hay_units", "lb a day", "flakes a day")),
    dict(id="flake_weight_lb", step=3, section=F3, label="How much does one flake weigh, in pounds? (skip if you haven't weighed one)", type="number", required=False, min=0.5, max=20,
         show_if=_is("hay_units", "flakes a day")),
    dict(id="pasture_hours", step=3, section=F3, label="Hours on grass a day", type="number", required=False, min=0, max=24, show_if=_has("forage_types", "Pasture")),
    dict(id="pasture_type", step=3, section=F3, label="What is the grass like?", type="single", options=["Lush", "Average", "Sparse"], required=False, show_if=_has("forage_types", "Pasture")),
    dict(id="muzzle", step=3, section=F3, label="Does your horse wear a grazing muzzle?", type="single", options=["Yes", "No"], required=False, show_if=_has("forage_types", "Pasture")),
    dict(id="grain_units", step=3, section=F3, label="Grain or other concentrate feed: how do you measure it? (units)", type="single", options=["None fed", "lb a day", "scoops a day"], required=True),
    dict(id="grain_quantity", step=3, section=F3, label="How much grain or concentrate a day?", type="number", unit_field="grain_units", required=False, min=0, max=40, show_if=_grain),
    dict(id="grain_meals", step=3, section=F3, label="Split over how many meals?", type="number", required=False, min=1, max=8, show_if=_grain),
    dict(id="feed_brand", step=3, section=F3, label="Feed brand", type="text", required=False, show_if=_grain),
    dict(id="feed_product", step=3, section=F3, label="Exact feed name on the bag", type="text", required=False, show_if=_grain),
    dict(id="salt", step=3, section=F3, label="Is there a salt block or loose salt?", type="single", options=["Yes", "No"], required=False),
    dict(id="balancer", step=3, section=F3, label="Do you feed a ration balancer or a vitamin and mineral supplement?", type="single", options=["Yes", "No", "Not sure"], required=False),
    dict(id="water", step=3, section=F3, label="Clean water", type="single", options=["Always available", "Sometimes empty or frozen", "Offered a few times a day"], required=True),
    dict(id="appetite", step=3, section=F3, label="Appetite", type="single", options=["Normal", "Eating less", "Always hungry"], required=True),
    dict(id="body_condition", step=3, section=F3, label="Which description fits best?", label_fn=lambda a: "Which description fits best?", labels_fn=lambda a: BCS_LABELS, type="single",
         options=list(BCS_LABELS), required=True),
    dict(id="neck_crest", step=3, section=F3, label="The crest along the top of the neck", type="single", options=["None", "Slight", "Thick and firm", "Large or drooping", "Not sure"],
         required=False, show_if=lambda a: _older(13)(a) and a.get("sex") != "Stallion", help="Skipped for stallions, who grow a natural crest."),
    dict(id="turnout_hours", step=3, section=F3, label="Hours loose outside a day", type="number", required=True, min=0, max=24),
    dict(id="turnout_space", step=3, section=F3, label="Where?", type="single", options=["Pasture", "Dry lot", "Small paddock or run", "No turnout"], required=False),
    dict(id="work_level", step=3, section=F3, label="Work level", type="single",
         options=["Rest or retired", "Light work", "Moderate work", "Heavy work", "Very heavy work", "Breeding only"], required=True, show_if=_older(24)),
    dict(id="work_days", step=3, section=F3, label="Days of exercise a week (riding, driving, lunging or hand-walking)", type="number", required=False, min=0, max=7, show_if=_older(24)),
    dict(id="vet_rest", step=3, section=F3, label="Is your horse on vet-ordered rest?", type="single", options=["No", "Yes"], required=False),

    # ---------------- Step 4: health background ----------------
    dict(id="conditions", step=4, section=F4, label="Conditions now or in the past (pick all that apply)", type="multi", allow_other=True,
         options=["None", "Laminitis (ever)", "EMS or insulin problems", "PPID (Cushing's)", "Colic (last 12 months)", "Stomach ulcers", "Arthritis or lameness",
                  "Asthma or heaves", "Skin allergy", "Eye disease", "Neurological disease", "Tying up", "Skin tumors", "Chronic foot problems", "Heart murmur", "Not sure"], required=False),
    dict(id="laminitis_plan", step=4, section=F4, label="Do you have a laminitis plan with your vet and farrier?", type="single", options=["Yes", "No"], required=False, show_if=_has("conditions", "Laminitis (ever)")),
    dict(id="surgeries", step=4, section=F4, label="Past injuries or surgeries (pick all that apply)", type="multi", allow_other=True, options=SURGERIES,
         options_fn=lambda a: [x for x in SURGERIES if x != "Castration" or a.get("sex") == "Gelding"], required=False),
    dict(id="allergies", step=4, section=F4, label="Allergies or bad reactions (pick all that apply)", type="multi", allow_other=True,
         options=["None", "Insect bites", "Hay dust or mold", "Pollen", "Penicillin", "Vaccine reaction", "Not sure"], required=False),
    dict(id="allergy_confirmed", step=4, section=F4, label="Did a vet confirm the allergy?", type="single", options=["Yes", "Some of them", "No, only suspected"], required=False,
         show_if=lambda a: any(x not in ("None", "Not sure") for x in (a.get("allergies") or []))),
    dict(id="medications", step=4, section=F4, label="Medicines now (comma-separated)", type="textlist", required=False),
    dict(id="supplements", step=4, section=F4, label="Supplements (comma-separated)", type="textlist", required=False),
    dict(id="condition_notes", step=4, section=F4, label="Anything else in the past we should know?", type="text", required=False),
    dict(id="vac_tetanus", step=4, section=F4, label="Tetanus vaccine", type="single", options=CORE_STATUS, required=False),
    dict(id="vac_eeewee", step=4, section=F4, label="EEE/WEE (Eastern and Western encephalomyelitis) vaccine", type="single", options=CORE_STATUS, required=False),
    dict(id="vac_wnv", step=4, section=F4, label="West Nile vaccine", type="single", options=CORE_STATUS, required=False),
    dict(id="vac_rabies", step=4, section=F4, label="Rabies vaccine", type="single", options=CORE_STATUS, required=False),
    dict(id="vac_other", step=4, section=F4, label="Other vaccines given in the last year", type="multi", options=["None", "Influenza", "EHV (rhino)", "Strangles", "Potomac horse fever", "Not sure"], required=False),
    dict(id="vaccine_records", step=4, section=F4, label="Vaccine records", type="single", options=["Available", "Unknown", "Never vaccinated"], required=False),
    dict(id="coggins", step=4, section=F4, label="Last Coggins (EIA) test", type="single", options=["Within 12 months", "Over 12 months ago", "Never / not sure"], required=False),
    dict(id="fec", step=4, section=F4, label="Last fecal egg count", type="single", options=["Within 12 months", "Over 12 months ago", "Never / not sure"], required=False),
    dict(id="fec_result", step=4, section=F4, label="Result", type="single", options=["Low", "Medium", "High", "Not sure"], required=False, show_if=_is("fec", "Within 12 months")),
    dict(id="deworming", step=4, section=F4, label="How do you deworm?", type="single",
         options=["Guided by egg counts", "Once or twice a year", "Every 2 months", "Rotating products", "Not in the last year", "Not sure"], required=False),
    dict(id="acth_test", step=4, section=F4, label="ACTH blood test for PPID", type="single", options=["Within 12 months", "Over 12 months ago", "Never / not sure"], required=False, show_if=_older(180)),
    dict(id="insulin_test", step=4, section=F4, label="Insulin blood test", type="single", options=["Within 12 months", "Over 12 months ago", "Never / not sure"], required=False, show_if=_insulin_risk),
    dict(id="lifestyle", step=4, section=F4, label="Lifestyle (pick all that apply)", type="multi",
         options=["Shows or travels", "Boarded with other horses", "Trail rides", "Lives at home"], required=False),
    dict(id="company", step=4, section=F4, label="Contact with other horses", type="single", options=["Shares a field or paddock", "Can touch over a fence or stall", "Can only see other horses", "No contact"], required=False),
    dict(id="other_pets", step=4, section=F4, label="Other animals at home (pick all that apply)", type="multi",
         options=["No other animals", "Dogs", "Cats", "Birds", "Small mammals", "Reptiles or amphibians", "Farm animals"], required=False),
    dict(id="pet_contact", step=4, section=F4, label="Do they share space with your horse?", type="single", options=["Direct contact", "Kept apart"], required=False,
         show_if=lambda a: any(x != "No other animals" for x in (a.get("other_pets") or []))),
    dict(id="wildlife", step=4, section=F4, label="Contact with wildlife (birds, rodents, opossums, raccoons)", type="single", options=["Often", "Sometimes", "Rarely or never"], required=False),
    dict(id="household", step=4, section=F4, label="Anyone at home who needs extra care around animals? (pick all that apply)", type="multi",
         options=["None of these", "Children under 5", "Adults over 65", "Someone pregnant", "Someone with a weakened immune system"], required=False),
    dict(id="behaviors", step=4, section=F4, label="Does your horse do any of these? (pick all that apply)", type="multi",
         options=["None", "Cribbing or wind-sucking", "Weaving", "Stall walking", "Wood chewing", "Biting", "Kicking", "Bucking", "Rearing", "Hard to catch, load or shoe", "Upset when alone"], required=False),
    dict(id="behavior_change", step=4, section=F4, label="Has behavior changed lately, ridden or on the ground?", type="single", options=["No", "Yes"], required=False),
    dict(id="farrier_weeks", step=4, section=F4, label="Weeks since the last farrier visit", type="number", required=False, min=0, max=104),
    dict(id="shoes", step=4, section=F4, label="Shod or barefoot", type="single", options=["Shod", "Front shoes only", "Barefoot"], required=False),
    dict(id="hoof_picking", step=4, section=F4, label="Days a week the feet are picked out", type="number", required=False, min=0, max=7),
    dict(id="dental_exam", step=4, section=F4, label="Last dental exam", type="single", options=LAST_DONE, required=False),
    dict(id="grooming", step=4, section=F4, label="Grooming sessions a week", type="number", required=False, min=0, max=14),
    dict(id="coat_skin", step=4, section=F4, label="Coat and skin (pick all that apply)", type="multi",
         options=["Healthy", "Itching or rubbed mane and tail", "Crusts or scabs on the back", "Sores on the heels or pasterns", "Round bald patches", "New lump", "Sunburn on pink skin"], required=False),
    dict(id="slow_shedding", step=4, section=F4, label="Long or curly coat, or slow to shed in spring?", type="single", options=["No", "Yes", "Not sure"], required=False, show_if=_older(120)),
    dict(id="eyes", step=4, section=F4, label="Eyes", type="multi", options=["Healthy", "Watery or gunky", "Cloudy, swollen or half-shut"], required=False),
    dict(id="tack_fit", step=4, section=F4, label="Last saddle fit check", type="single", options=LAST_DONE, required=False, show_if=_ridden),
    dict(id="fly_control", step=4, section=F4, label="Fly control in season", type="single", options=["Yes", "No"], required=False),
    dict(id="shelter", step=4, section=F4, label="Shelter from sun, wind and rain", type="single", options=["Yes, always", "Only sometimes", "No"], required=False),
    dict(id="last_vet_visit", step=4, section=F4, label="Last wellness exam by a vet", type="single", options=LAST_DONE, required=False),
    dict(id="vet_name", step=4, section=F4, label="Your equine vet or clinic", type="text", required=False),
]
STEP_TITLES = {1: "Step 1 of 4: Horse profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, turnout and work", 4: "Step 4 of 4: Health background"}


def stop_message(a):
    """Donkeys and mules are outside this version: say so and stop."""
    return STOP_MESSAGE if a.get("horse_type") == DONKEY else None


def options(field, answers):
    f = field.get("options_fn")
    return f(answers) if f else field.get("options")


def visible(field, answers):
    f = field.get("show_if")
    return True if f is None else bool(f(answers))
