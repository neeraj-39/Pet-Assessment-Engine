"""Urgency verdict for the cat assessment.

Same five bands (U1-U5) and the same rule as the dog assessment: the verdict is the most urgent band found, and any U1 finding
aborts the assessment so the report shows only the emergency message.
Everything specific to cats is DRAFT until the vet panel signs it off (see the Cat Clinical Review v1.2, section 2). The wider typed-word
list, the weight rules and the heat, pregnancy and nursing signs were carried over from Dr. Anil's dog review (22-23 Dec 2026) and worded for cats;
signs marked "Merck" come from the Merck Veterinary Manual table "When to See a Veterinarian".
Shared wording (bands, emergency message, text-sign matching) is reused from engine/dog/urgency.py so the two animals never drift apart.
"""
import re
from ..dog import urgency as dog

BANDS, BAND_MEANING = dog.BANDS, dog.BAND_MEANING
ABORT_TITLE, ABORT_STATUS = dog.ABORT_TITLE, dog.ABORT_STATUS
EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call the emergency clinic on the way if you can, so they're ready for {name}.",
    "Keep {name} calm and in a carrier or a closed box with a towel; handle {him} gently.",
    "Don't give any food, water or medicine unless a vet tells you to.",
    "If {name} ate or chewed something harmful (a lily, a medicine, a cleaner), take the packaging, plant or a photo of it with you.",
]
EXTRA_TIPS = {
    "overheated": "Keep {name} somewhere cool and shaded, out of the sun.",
    "eye_bulging_u1": "Keep the eye moist. Don't try to push it back.",
    "panleukopenia_risk": "Keep {name} away from other cats.",
    "urinary_block": "Don't press on {name}'s belly. A blocked bladder can burst.",
    "poison_cat": "Bring a photo or a piece of the plant. Don't wait for signs: lily poisoning damages the kidneys within hours.",
}

# ---- Emergency words in free text (screen 2 "anything else" box, and the Notes box) ----
_NEGATORS = dog._NEGATORS
TEXT_SIGNS = [
    ("Breathing fast, hard or open-mouth", ["not breathing", "can't breathe", "cant breathe", "cannot breathe", "unable to breathe", "struggling to breathe",
                                            "trouble breathing", "difficulty breathing", "hard to breathe", "gasping", "[choking]", "blue gums", "turning blue",
                                            "open mouth breathing", "open-mouth breathing", "panting"]),
    ("Collapsed or can't stand", ["[collapsed]", "[collapse]", "[unconscious]", "[unresponsive]", "can't stand", "cannot stand", "can't get up", "not moving"]),
    ("Seizure", ["[seizure]", "[seizures]", "[seizing]", "[convulsion]", "[convulsions]", "[fitting]"]),
    ("Ate or touched something harmful", ["[poison]", "[poisoned]", "[poisoning]", "[antifreeze]", "rat bait", "rat poison", "[xylitol]", "[lily]", "[lilies]",
                                          "[permethrin]", "dog flea", "dog flea treatment"]),
    ("Straining to pee with little or no pee", ["can't pee", "cannot pee", "can't urinate", "unable to urinate", "no urine", "not peeing", "straining to pee",
                                                  "straining to urinate", "blocked", "urinary blockage"]),
    ("Overheated: panting, limp or stretched out", []),
    ("Hit by a car, fell, or attacked", ["hit by a car", "hit by car", "car accident", "fell from", "attacked by"]),
    ("Swollen or tight belly", ["[bloat]", "[bloated]", "swollen belly", "swollen stomach", "tight belly", "hard belly"]),
    ("Eye bulging out", ["eye bulging", "eye popped", "eye is out", "eye came out"]),
    ("Swallowed string, thread or a hair tie", ["swallowed string", "swallowed thread", "swallowed a hair tie", "string hanging", "thread hanging", "swallowed tinsel", "swallowed yarn"]),
]
# Dr. Anil's wider word lists (22 Dec 2026) are shared with the dog module, so an owner's words are read the same way for both animals.
_DOG_NAME = {"Breathing fast, hard or open-mouth": "Breathing fast, hard or noisy", "Ate or touched something harmful": "Ate something harmful",
             "Straining to pee with little or no pee": "Not peeing at all", "Hit by a car, fell, or attacked": "Hit by a car, fell, or attacked by an animal"}
# Left out for cats: retching with nothing coming up is usually a hairball, and bloat with a twisted stomach is a dog condition.
_NOT_FOR_CATS = ("trying to vomit but nothing comes out", "stomach twisted", "[twisted stomach]", "[gastric torsion]", "[gastric dilatation]", "[gdv]")
YELLOW = "Yellow gums, skin or whites of the eyes"
TEXT_SIGNS.append((YELLOW, ["[yellow gums]", "gums are yellow", "gums look yellow", "[yellow skin]", "skin is yellow", "skin looks yellow", "[yellow eyes]",
                            "eyes are yellow", "whites of her eyes are yellow", "whites of his eyes are yellow", "[jaundice]", "[jaundiced]"]))   # same day on its own
_DOG_WORDS = dict(dog.TEXT_SIGNS)
TEXT_SIGNS = [(c, ws + [w for w in _DOG_WORDS.get(_DOG_NAME.get(c, c), []) if w not in ws and w not in _NOT_FOR_CATS]) for c, ws in TEXT_SIGNS]
# Medicine words are read in context, as for dogs (dog.med_context, 29 Dec 2026): accident or overdose stops, prescribed carries on, unclear gets a question
MED_FIELDS, MED_QUESTION, MED_OK, MED_OPTIONS, med_pending = dog.MED_FIELDS, dog.MED_QUESTION, dog.MED_OK, dog.MED_OPTIONS, dog.med_pending
# Coat colours that look like a poison: "chocolate point", "chocolate Burmese"
_NOT_POISON = {"chocolate": ("point", "coat", "brown", "color", "colour", "colored", "coloured", "siamese", "burmese", "persian", "himalayan", "british", "tabby", "tortie")}
_ATE = dog._ATE
_TOXINS = tuple(dict.fromkeys(("lily", "lilies", "chocolate", "grapes", "raisins", "xylitol", "antifreeze", "rat poison", "ibuprofen", "paracetamol",
                               "acetaminophen", "tylenol", "advil", "naproxen", "onions", "garlic", "cannabis", "weed", "essential oil",
                               "permethrin") + dog._TOXINS))
# A cat called Lily: her name is not a poison, but "a lily", "lily plant", "lily pollen" and "lilies" still count
_LILY_NAME = re.compile(r"(?<! a )(?<! the )(?<! some )lily(?! (?:plant|flower|pollen|leaf|leaves|petal|petals|stem|bulb|vase|bouquet))")
_norm = dog._norm


def text_emergencies(text, name=""):
    t = _norm(text)
    if "lily" in _norm(name or "").split():
        t = _LILY_NAME.sub(" ", t)
    found = []
    for concern, phrases in TEXT_SIGNS:
        for ph in phrases:
            check_neg = ph.startswith("[")
            word = ph.strip("[]")
            i = t.find(" " + word + " ")
            if i < 0:
                continue
            before, after = t[:i].split()[-3:], t[i + len(word) + 1:].split()[:1]
            if check_neg and dog.negated(before):
                continue
            if after and after[0] in _NOT_POISON.get(word, ()):
                continue
            found.append((concern, word))
            break
    if not any(c == "Ate or touched something harmful" for c, _ in found):
        ate = next((w for w in _ATE if " " + w + " " in t), None)
        tox = next((w for w in _TOXINS if " " + w + " " in t or " " + w + "s " in t), None)
        if ate and tox:
            found.append(("Ate or touched something harmful", f"{ate} ... {tox}"))
    return found


TEXT_FIELDS = dog.TEXT_FIELDS


def text_hits(a):
    out = []
    for k, label in TEXT_FIELDS:
        txt = " ".join((a.get(k) or "").split())
        hits = text_emergencies(txt, a.get("pet_name"))
        kind, word = dog.med_context(txt)
        if (kind == "stop" or (kind == "ask" and a.get(MED_FIELDS[k]) != MED_OK)) and not any(c == "Ate or touched something harmful" for c, _ in hits):
            hits.append(("Ate or touched something harmful", word))
        out += [(c, w, txt if len(txt) <= 120 else txt[:117] + "...") for c, w in hits]
    return out


# ---- "Anything worrying you today?" (cat list; DRAFT). Emergency signs first. ----
MERCK_U1, MERCK_U2 = dog.MERCK_U1, dog.MERCK_U2   # the Merck table names no species, so the same signs are used
# Heat, pregnancy, birth and nursing: sign -> (band, states it is offered in). The signs and bands are Dr. Anil's (23 Dec 2026), written for dogs and
# worded here for cats. VALIDATE for cats. Changed for cats: heat lasting over 3 weeks (Merck cat pages), and any bleeding in heat, which is not normal in a cat.
_ALL = ("heat", "pregnant", "nursing")
REPRO_SIGNS = {
    "Heavy bleeding from the vulva, or severe weakness": ("U1", _ALL),
    "Strong contractions for 20-30 minutes without a kitten": ("U1", ("pregnant", "nursing")),
    "More than 2 hours between kittens when more are expected": ("U1", ("pregnant", "nursing")),
    "Green or black-green discharge before the first kitten": ("U1", ("pregnant",)),
    "Kitten stuck in the birth canal": ("U1", ("pregnant", "nursing")),
    "Heavy panting with restlessness, trembling, stiffness or seizures": ("U1", ("nursing",)),
    "Kittens very weak, cold, unresponsive or unable to nurse": ("U1", ("nursing",)),
    "Past the due date your vet gave": ("U2", ("pregnant",)),
    "Hot, hard, red, swollen or painful teats": ("U2", ("heat", "nursing")),
    "Fever": ("U2", ("heat", "nursing")),
    "Little or no milk": ("U2", ("nursing",)),
    "Mother rejecting or ignoring the kittens": ("U2", ("nursing",)),
    "Kittens crying all the time or not gaining weight": ("U2", ("nursing",)),
    "Heat signs that don't stop for more than 3 weeks": ("U3", ("heat",)),
}
REPRO_U1 = [k for k, v in REPRO_SIGNS.items() if v[0] == "U1"]
LONG_HEAT = "Heat signs that don't stop for more than 3 weeks"
DISCHARGE = "Discharge from the vulva: bloody, pus-like or foul-smelling"
NO_HAIRBALL = "Retching or coughing with no hairball"
SOME_PEE = "Straining to pee, but some pee comes out"   # Dr. Anil, 24 Dec 2026: any straining to pee is an emergency
EMERGENCY_CONCERNS = [
    "Breathing fast, hard or open-mouth", "Collapsed or can't stand", "Seizure", "Ate or touched something harmful",
    "Straining to pee with little or no pee", SOME_PEE, "Not peeing at all", "Hit by a car, fell, or attacked", "Swollen or tight belly",
    "Eye bulging out", "Swallowed string, thread or a hair tie", "Overheated: panting, limp or stretched out",
] + MERCK_U1 + REPRO_U1
OTHER_CONCERNS = [
    "Peeing or pooping outside the litter box", "Weak or wobbly", "Wound or bleeding", "Red or squinting eye",
    "Black, tarry or bloody poop", YELLOW, "Vomiting again and again, or for over 24 hours",
    DISCHARGE] + [k for k in REPRO_SIGNS if k not in REPRO_U1] + MERCK_U2 + ["Vomiting", "Hairballs more than once or twice a month", NO_HAIRBALL, "Diarrhea", "Coughing or wheezing",
    "Sneezing or runny nose", "Limping or not jumping like before", "Low energy or hiding", "Losing weight", "Drinking more", "Peeing more", "Blood in pee",
    "A lump", "Straining to poop", "Itching, overgrooming or hair loss", "Bad breath or drooling",
]
CONCERNS = EMERGENCY_CONCERNS + OTHER_CONCERNS
FEMALE_ONLY = (DISCHARGE,)
RENAMED = {"Discharge from the vulva": DISCHARGE}   # answers saved before 23 Dec 2026


def concerns_for(a):
    """The list offered to this cat: female, heat, pregnancy and nursing signs appear only where they apply."""
    from . import mapping
    states = mapping.repro_states(a)
    return [x for x in CONCERNS if (x not in FEMALE_ONLY or a.get("sex") == "Female") and (x not in REPRO_SIGNS or any(st in REPRO_SIGNS[x][1] for st in states))]


def concerns(a):
    sel = [RENAMED.get(x, x) for x in a.get("concerns") or []]
    sel += [c for c, _, _ in text_hits(a)]
    return [x for x in dict.fromkeys(sel) if x != "None"]


NOT_EATING_WITH = ("Weak or wobbly", "Collapsed or can't stand", "Vomiting again and again, or for over 24 hours", YELLOW)


_TYPED_WITH = (("Weak or wobbly", ("weak", "wobbly", "very weak", "can't walk straight")),
               ("Vomiting again and again, or for over 24 hours", ("keeps vomiting", "keeps throwing up", "vomiting again and again", "won't stop vomiting", "can't stop vomiting", "vomiting all day", "vomited many times")))


# "not eating much" or "not eating treats" is eating less, not nothing
_TYPED_NOT_EATING = (r" (?:not eating|not eaten|isn't eating|won't eat|wont eat|will not eat|hasn't eaten|hasnt eaten|refuses to eat|refusing to eat|refusing food|refuses food|stopped eating|no appetite)"
                     r"(?! (?:much|as|all|enough|well|properly|treats|everything|his|her|a) )(?= )")


def not_eating_emergency(a):
    """Dr. Anil's cat guide, rule 1: not eating, with weakness, collapse, repeated vomiting, or yellow gums, eyes or skin."""
    from . import mapping
    txt = [_norm(a.get(k) or "") for k, _ in TEXT_FIELDS]
    said = any(re.search(_TYPED_NOT_EATING, t) for t in txt)   # typed "won't eat" counts like the question
    if not mapping.hours_not_eating(a) and not said:
        return []   # typed weakness or repeated vomiting counts here only, together with not eating
    typed = [sign for sign, words in _TYPED_WITH for t in txt if any(" " + w + " " in t and not dog.negated(t[:t.find(" " + w + " ")].split()[-3:]) for w in words)]
    return list(dict.fromkeys([x for x in concerns(a) if x in NOT_EATING_WITH] + typed))


def emergency_selected(a):
    from . import mapping
    return [x for x in concerns(a) if x in EMERGENCY_CONCERNS] + (not_eating_emergency(a) or (["Nothing eaten for 2 days or more"] if mapping.hours_not_eating(a) >= 48 else []))


def _has(lst, *v):
    return any(x in (lst or []) for x in v)


def _diets(a):
    d = a.get("diet_type")
    return d if isinstance(d, list) else ([d] if d else [])


def findings(a, p):
    sel = concerns(a)
    age = p.get("age_months", 48)
    young = age < 12
    from . import mapping
    states = mapping.repro_states(a)
    preg = states[:1] in (["pregnant"], ["nursing"])
    b, _ = mapping.bcs(a)
    female_intact = a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered"
    male = a.get("sex") == "Male"
    out = []

    def add(id, band, sign, guidance, matched=None):
        out.append({"id": id, "band": band, "label": BANDS[band], "sign": sign, "guidance": guidance, "matched": matched or []})

    typed = {c: f'You wrote: "{txt}"' for c, w, txt in text_hits(a)}

    def pick(*names):
        return [typed.get(x, x) for x in names if x in sel]

    # --- Concerns today: emergencies (U1) ---
    m = pick("Breathing fast, hard or open-mouth", "Collapsed or can't stand", "Seizure")
    if m:
        add("concern_u1", "U1", "Emergency sign", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can. Open-mouth breathing is never normal in a cat.", m)
    if pick("Ate or touched something harmful"):
        add("poison_cat", "U1", "Ate or touched something harmful", "Go to a vet now. Cats can be poisoned by lilies (even pollen or vase water), human medicines, dog flea products and many cleaners and plants. Take the packaging or plant with you.", pick("Ate or touched something harmful"))
    m = pick("Straining to pee with little or no pee", SOME_PEE, "Not peeing at all")
    if m:
        add("urinary_block", "U1", "Straining to pee", "Go to a vet now, even if some pee comes out. A blocked bladder, most often in a male cat, can be fatal within a day or two. Don't wait to see if it passes.", m)
    if pick("Overheated: panting, limp or stretched out"):
        add("overheated", "U1", "Overheated", "Go to a vet now. On the way, keep your cat somewhere cool and shaded, out of the sun.", pick("Overheated: panting, limp or stretched out"))
    if pick("Hit by a car, fell, or attacked"):
        add("injured", "U1", "Hit, fell or attacked", "Go to a vet now, even if your cat seems fine: injuries and bite wounds can be worse than they look.", pick("Hit by a car, fell, or attacked"))
    if pick("Swollen or tight belly"):
        add("swollen_belly", "U1", "Swollen or tight belly", "Go to a vet now: a swollen or tight belly can be life-threatening.", pick("Swollen or tight belly"))
    if pick("Eye bulging out"):
        add("eye_bulging_u1", "U1", "Eye bulging out", "Go to a vet now and keep the eye moist. Don't try to push it back.", pick("Eye bulging out"))
    if pick("Swallowed string, thread or a hair tie"):
        add("linear_foreign_body", "U1", "Swallowed string, thread or a hair tie", "Go to a vet now. Never pull a string out of the mouth or bottom: it can cut through the intestines.", pick("Swallowed string, thread or a hair tie"))
    if pick("Black, tarry or bloody poop") and pick("Weak or wobbly"):
        add("black_poop_weak", "U1", "Bloody poop with weakness", "Go to a vet now: blood in the poop with weakness can mean serious blood loss.", pick("Black, tarry or bloody poop", "Weak or wobbly"))
    # Is your cat eating? (Dr. Anil's cat guide, rules 1 and 2; two days or more approved by him in the v1.0 review)
    hours = mapping.hours_not_eating(a)
    ate = {12: "Nothing eaten for 12 hours", 24: "Nothing eaten for 24 hours", 48: "Nothing eaten for 2 days or more"}.get(hours)
    if not_eating_emergency(a):
        add("not_eating_ill", "U1", "Not eating, with another serious sign", "Go to a vet now: a cat that isn't eating and is weak, keeps vomiting, or has yellow gums, eyes or skin can be very ill, for example with fatty liver disease.",
            [ate] + not_eating_emergency(a))
    if hours >= 48:
        add("not_eating_2d", "U1", "Nothing eaten for 2 days or more", "Go to a vet now: a cat that stops eating can develop fatty liver disease within days, and overweight cats are at the highest risk.", [ate])
    # Panleukopenia: a kitten without a current FVRCP who is vomiting or has diarrhea
    # The first test is the original rule; the other two carry over Dr. Anil's wider parvo rule (panleukopenia is the cat's own parvovirus).
    vomit, diarrhea = pick("Vomiting", "Vomiting again and again, or for over 24 hours"), pick("Diarrhea")
    listless = pick("Low energy or hiding", "Weak or wobbly") + ([ate] if ate else [])
    unprotected = a.get("vac_fvrcp") != "Up to date" or a.get("vaccine_records") in ("Unknown", "Never vaccinated")
    if (vomit or diarrhea) and ((young and a.get("vac_fvrcp") != "Up to date") or ((young or unprotected) and listless) or (age < 6 and vomit and diarrhea)):
        who = "kitten" if young else "cat"
        add("panleukopenia_risk", "U1", f"{'Kitten' if young else 'Cat that may not be vaccinated'} with vomiting or diarrhea",
            f"Go to a vet now and call ahead: this could be panleukopenia (feline distemper), which can be fatal within days. Keep the {who} away from other cats.",
            vomit + diarrhea + listless)
    m = pick(*MERCK_U1)
    if m:
        add("merck_u1", "U1", "Emergency sign", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can.", m)
    m = pick(*REPRO_U1)
    if m:
        add("repro_u1", "U1", "Emergency during heat, birth or nursing", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can.", m)
    # Pyometra in an unspayed female
    if pick(DISCHARGE) and female_intact:
        severe = pick("Low energy or hiding", "Vomiting", "Vomiting again and again, or for over 24 hours", "Swollen or tight belly", "Drinking more") + ([ate] if ate else [])
        if severe:
            add("pyometra_u1", "U1", "Discharge from the vulva with illness", "Go to a vet now: in an unspayed female this can be a womb infection that becomes life-threatening.", pick(DISCHARGE) + severe)
        else:
            add("pyometra_u2", "U2", "Discharge from the vulva", "See a vet today (in-person or tele-advisory): in an unspayed female this can be the start of a womb infection.", pick(DISCHARGE))
    elif pick(DISCHARGE):
        add("vulva_discharge", "U2", "Discharge from the vulva", "See a vet today (in-person or tele-advisory).", pick(DISCHARGE))   # Dr. Anil, 24 Dec 2026: same day for spayed cats too

    # --- Same day (U2) ---
    m = pick("Weak or wobbly", "Wound or bleeding", "Red or squinting eye")
    if m:
        add("concern_u2", "U2", "Weak, wounded or sore eye", "See a vet today (in-person or tele-advisory). A cat-bite wound can turn into an abscess within a day or two.", m)
    if pick("Black, tarry or bloody poop") and not pick("Weak or wobbly"):
        add("black_poop_cat", "U2", "Black or bloody poop", "See a vet today (in-person or tele-advisory). Go now if your cat is weak or has pale gums.", ["Black, tarry or bloody poop"])
    if 12 <= hours < 48 and mapping.not_eating_today(a):
        add("not_eating_24h", "U2", ate, "See a vet today (in-person or tele-advisory): " + ("kittens get weak quickly when they don't eat." if young else "cats that stop eating can get fatty liver disease quickly."), [ate])
    if pick(YELLOW) and not hours:
        add("yellow_gums", "U2", "Yellow gums, skin or eyes", "See a vet today (in-person or tele-advisory): yellow gums, skin or eyes can mean liver disease or a blood problem. Go now if your cat stops eating, is weak or keeps vomiting.", pick(YELLOW))
    if pick("Vomiting again and again, or for over 24 hours"):
        add("vomiting_repeated", "U2", "Repeated vomiting", "See a vet today (in-person or tele-advisory). Go now if there is blood in it or your cat is weak.", ["Vomiting again and again, or for over 24 hours"])
    if pick("Coughing or wheezing", NO_HAIRBALL) and _has(a.get("conditions"), "Asthma"):
        add("asthma_flare", "U2", "Coughing or wheezing with asthma", "See a vet today (in-person or tele-advisory). Go now if breathing looks hard or your cat breathes with an open mouth.", pick("Coughing or wheezing", NO_HAIRBALL))

    m = pick(*[k for k, v in REPRO_SIGNS.items() if v[0] == "U2"])
    if states:   # signs that are U3 for other cats but same-day during heat, pregnancy or nursing (Dr. Anil)
        m += ([ate] if hours == 12 and not young else []) + (pick("Vomiting", "Drinking more") if "heat" in states else [])
    if m:
        add("repro_u2", "U2", {"pregnant": "Sign to check while pregnant", "nursing": "Sign to check while nursing"}.get((states or ["heat"])[0], "Sign to check during heat"), "See a vet today (in-person or tele-advisory).", m)
    m = pick(*MERCK_U2)
    if m:
        add("merck_u2", "U2", "Needs a same-day check", "See a vet today (in-person or tele-advisory).", m)

    # After heat (Dr. Anil confirmed two months for cats): a womb infection can follow heat, sometimes with no discharge
    after = a.get("recent_heat") == "Yes" and not states and female_intact
    m = (pick("Vomiting", "Drinking more") + ([ate] if hours == 12 and not young else []) + (["Appetite: decreased"] if a.get("appetite") == "Decreased" else [])) if after else []
    if m:
        add("after_heat_u2", "U2", "Sign to check after heat", "See a vet today (in-person or tele-advisory): a womb infection (pyometra) can follow heat, sometimes with no discharge. Go now if she is weak, or has a swollen belly or discharge.", m)

    # --- Soon (U3) and checkup (U4) ---
    if pick(LONG_HEAT):
        add("long_heat", "U3", "Heat that doesn't stop", "Book a vet visit.", pick(LONG_HEAT))
    if pick("Peeing or pooping outside the litter box"):
        add("outside_box", "U3", "Peeing or pooping outside the litter box", "Book a vet visit soon: this is often bladder inflammation, crystals or arthritis, not behavior. Go the same day if there is straining or blood.", ["Peeing or pooping outside the litter box"])
    if hours == 12 and not young and not states and not after:
        add("concern_not_eating_cat", "U3", "Nothing eaten for 12 hours", "Book a vet visit soon, and see a vet today (in-person or tele-advisory) if your cat has not eaten for a day.", [ate])
    m = pick(*([] if "heat" in states or after else ["Vomiting", "Drinking more"]), "Diarrhea", *([] if _has(a.get("conditions"), "Asthma") else ["Coughing or wheezing", NO_HAIRBALL]), "Sneezing or runny nose", "Limping or not jumping like before", "Low energy or hiding", "Losing weight",
             "Peeing more", "Blood in pee", "A lump", "Straining to poop", "Bad breath or drooling")
    if m:
        add("concern_u3", "U3", "A health worry", "Book a vet visit soon. See a vet today (in-person or tele-advisory) if it gets worse or your cat stops eating or drinking.", m)
    if pick("Hairballs more than once or twice a month"):
        add("hairballs", "U4", "Hairballs more than once or twice a month", "Mention at the next checkup. Book sooner if your cat retches or coughs with no hairball: it can be asthma or another illness.", ["Hairballs more than once or twice a month"])
    if pick("Itching, overgrooming or hair loss"):
        add("concern_itch", "U4", "Itching, overgrooming or hair loss", "Mention at the next checkup. Book sooner if it's new, spreading, or the skin is raw: overgrooming can mean stress, fleas or pain.", ["Itching, overgrooming or hair loss"])

    # --- Profile answers ---
    ears, eyes, coat = a.get("ears") or [], a.get("eyes") or [], a.get("coat_skin") or []
    if _has(ears, "Head tilt or poor balance"):
        add("rf_08_head_tilt", "U2", "Head tilt or poor balance", "See a vet today (in-person or tele-advisory). Until then, keep your cat somewhere low and safe so it can't fall.", ["Ears: head tilt or poor balance"])
    m = [x for x in ears if x in ("Ear Discharge", "Bad Odor", "Redness / Irritation", "Dark crumbly debris")]
    if m:
        add("ears_discharge_odor", "U3", "Dirty, smelly, red or runny ear", "Book a vet visit soon. Dark crumbly debris is often ear mites. Don't put anything in the ear until a vet has looked.", ["Ears: " + x.lower() for x in m])
    if _has(ears, "Head shaking"):
        add("ears_head_shaking", "U3", "Shaking head a lot", "Book a vet visit soon: lots of head shaking often means sore ears.", ["Ears: head shaking"])
    if _has(coat, "Fleas / Parasites"):
        add("coat_parasites", "U3", "Fleas or mites", "Book a vet visit soon and ask which treatment is safe for cats. Never use a dog flea product on a cat.", ["Coat: fleas or parasites"])
    if a.get("appetite") == "Decreased" and not after and not hours:
        add("rf_05_not_eating_cat", "U3", "Eating less", "Book a vet visit soon if your cat keeps eating less: cats can get very ill when they eat little. See a vet today (in-person or tele-advisory) if it has been a full day.", ["Appetite: decreased"])
    m = [x for x in eyes if x in ("Redness", "Squinting", "Cloudy", "Third eyelid showing")]
    if m:
        add("rf_07_eyes", "U2", "Red, squinting or cloudy eye, or the third eyelid showing", "See a vet today (in-person or tele-advisory): a sore eye can get worse fast.", ["Eyes: " + x.lower() for x in m])
    d = a.get("dental_health")
    if d in ("Significant Buildup", "Damaged", "Bleeding Gums", "Inflamed Gums"):
        add("rf_09_dental", "U3", "Sore gums or broken tooth", "Book a vet visit soon: heavy tartar, red or bleeding gums, or a broken tooth can hurt, and cats hide the pain.", ["Dental: " + d.lower()])
    m = [x for x in eyes if x in ("Discharge", "Swelling")]
    if m:
        add("eyes_discharge", "U3", "Eye gunk or swelling", "Book a vet visit soon. Meanwhile, gently wipe the eye with a clean, damp cotton pad.", ["Eyes: " + x.lower() for x in m])
    if _has(eyes, "Vision Concerns"):
        add("eyes_vision", "U3", "Trouble seeing", "Book a vet visit soon to check your cat's eyesight; high blood pressure can damage the eyes.", ["Eyes: vision concerns"])
    if _has(eyes, "Tear staining"):
        add("eyes_tear_staining", "U5", "Tear staining", "Tip: wipe the area daily with a damp cloth. Mention it if the eye also looks red or sore.", ["Eyes: tear staining"])
    m = [x for x in coat if x in ("Itching / Scratching", "Redness or Irritation")]
    if m:
        add("coat_itch_redness", "U4", "Itchy or red skin", "Mention at the next checkup. Book sooner if it spreads, keeps your cat awake, or the skin breaks.", ["Coat: " + x.lower() for x in m])
    if _has(coat, "Hairballs more than once or twice a month") and not pick("Hairballs more than once or twice a month"):
        add("hairballs", "U4", "Hairballs more than once or twice a month", "Mention at the next checkup. Book sooner if your cat retches or coughs with no hairball.", ["Coat: frequent hairballs"])
    # Weight (Dr. Anil's 11 cat rules, first match wins). Rules 1 and 2 (not eating) and rule 3 (losing weight) are above.
    said = [f"Body condition: {mapping.bcs_text(a)}"]
    if not preg and not mapping.losing_weight(a) and not mapping.not_eating_today(a) and b:
        if b <= 3:
            add("weight_underweight", "U3", "Too thin", "Book a vet visit soon: being too thin can have a medical cause, such as an overactive thyroid, kidney or dental disease.", said)
        elif b >= 6 and p.get("life_stage") == "Kitten":
            add("weight_over", "U4", "Kitten above ideal weight", "Mention at the next checkup and ask your vet to check growth. Never put a growing kitten on a diet.", said)
        elif b >= 8:
            add("weight_over", "U4", "Obese", "Mention at the next checkup and ask your vet to set the target weight and guide the weight loss. Never crash-diet a cat.", said)
        elif b >= 6:
            add("weight_over", "U4", "Overweight", "Mention at the next checkup and ask for a target weight and feeding plan. Extra weight raises the risk of diabetes and arthritis in cats. Never crash-diet a cat.", said)
        elif mapping.outside_breed_range(a, p):
            add("weight_recheck", "U5", "Weight outside the breed's usual range", "Tip: check the weight you entered and the body condition answers. If both are right, there is nothing to do.",
                [f"Weight: {p['weight_lb']:.1f} lb (usual range {p['adult_weight_lb']} lb)"])
    diets = _diets(a)
    m = [x for x in diets if x in ("Raw", "Freeze-dried raw")]
    if m:
        add("diet_raw", "U4", "Eats raw food", "Mention at the next checkup: raw food can carry germs that make cats and people sick, and raw foods have been linked to bird-flu deaths in cats since 2024.", ["Diet: " + x.lower() for x in m])
    if "Home Cooked" in diets:
        add("diet_home_cooked", "U4", "Eats home-cooked food", "Mention at the next checkup: home-cooked meals often miss key nutrients such as taurine unless a vet nutrition specialist wrote the recipe.", ["Diet: home cooked"])
    if a.get("treats") == "Table food often":
        add("treats_table_food", "U5", "Lots of table food", "Tip: keep treats under a tenth of daily food and table food rare. Onions, garlic, grapes, chocolate and milk are a problem for cats.", ["Treats: table food often"])
    if a.get("heartworm") == "No":   # Dr. Anil, 24 Dec 2026: can wait for the checkup for indoor-only cats
        indoor = a.get("living") == "Indoors only" and not _has(a.get("lifestyle"), "Goes outside")
        add("heartworm_cat", "U4" if indoor else "U3", "No heartworm prevention", ("Ask at the next checkup about heartworm prevention made for cats, even if your cat lives indoors." if indoor
            else "Book a vet visit soon to ask about heartworm prevention made for cats.") + " There is no approved treatment for heartworm in cats.", ["Heartworm prevention: no"])
    if a.get("flea_tick") == "No":
        add("flea_none", "U4", "No flea prevention", "Mention at the next checkup and ask which flea prevention made for cats suits your cat. Never use a dog product.", ["Flea prevention: no"])
    if a.get("retrovirus_status") == "Never tested or not sure":
        add("retrovirus_unknown", "U4", "FeLV / FIV status unknown", "Mention at the next checkup: ask for a FeLV and FIV test (often combined with a heartworm test), most of all before a new cat joins the home.", ["FeLV / FIV: never tested or not sure"])
    late = [n for k, n in (("vac_fvrcp", "FVRCP"), ("vac_rabies", "rabies")) if a.get(k) in ("Overdue", "Not sure")]
    if young and a.get("vac_felv") in ("Overdue", "Not sure", "Not given"):
        late.append("FeLV")
    if a.get("vaccine_records") in ("Unknown", "Never vaccinated") or late:
        m = (["Vaccination records: " + a["vaccine_records"].lower()] if a.get("vaccine_records") in ("Unknown", "Never vaccinated") else []) + [f"{x}: overdue or not sure" for x in late]
        add("vaccines_unknown", "U3", "Vaccines unknown or due", "Book a vet visit soon to check which vaccines are due. Bring any records you have, and ask for a FeLV and FIV test first.", m)
    senior = age >= 120
    v = a.get("last_vet_visit")
    if v and ((senior and v != "Within 6 months") or v in ("1-2 years ago", "Over 2 years ago", "Never / not sure")):
        add("exam_overdue", "U4", "Wellness exam overdue", f"Mention it when you book: {'senior cats need a check-up every 6 months' if senior else 'adult cats need a check-up once a year'}.", ["Last wellness exam: " + v.lower()])
    if a.get("cat_behaviors") and "Pee or poop outside the litter box" in a["cat_behaviors"] and not pick("Peeing or pooping outside the litter box"):
        add("outside_box", "U3", "Peeing or pooping outside the litter box", "Book a vet visit soon: this is often bladder inflammation, crystals or arthritis, not behavior.", ["Behavior: outside the litter box"])
    order = list(BANDS)
    out.sort(key=lambda f: order.index(f["band"]))
    return out


def gaps(a, food_status=None):
    g = []
    from . import mapping
    if mapping.repro(a) not in ("pregnant", "nursing") and not mapping.not_eating_today(a):
        b, src = mapping.bcs(a)
        if src == "conflict":
            g.append("Body condition: your rib, waist and belly answers point to different scores. Check again, or ask your vet for a score")
        elif not b:
            g.append("Body condition (ribs, waist and belly), so we can set a calorie target")
    if not (a.get("food_brand") and a.get("food_product")) and a.get("food_units") != "kcal/day":
        g.append("The food brand and exact product name, so the amount fed can be checked")
    elif food_status in ("ambiguous", "no_key", "not_found"):
        g.append("A food product we can match (check the spelling of the brand and product), so the amount fed can be checked")
    if not any(a.get(k) for k in ("vac_fvrcp", "vac_rabies", "vaccine_records")):
        g.append("Vaccines")
    for k, label in (("heartworm", "Heartworm prevention"), ("flea_tick", "Flea prevention"), ("last_vet_visit", "Date of the last wellness exam"),
                     ("spay_neuter", "Spay or neuter status"), ("dental_health", "Teeth and gums"), ("retrovirus_status", "FeLV / FIV test result")):
        if not a.get(k):
            g.append(label)
    if a.get("litter_boxes") in (None, ""):
        g.append("Litter boxes in the home (needed for the behavior score)")
    if a.get("coat_brushing") in (None, ""):
        g.append("Coat brushing a week (needed for the hygiene score)")
    return g


# Points off the Medical score for reported concerns, with the same points and cap as the dog module (PROPOSED there and here: VALIDATE).
CONCERN_POINTS, CONCERN_CAP = dog.CONCERN_POINTS, dog.CONCERN_CAP
SCORED_U3 = ("Coughing or wheezing", NO_HAIRBALL, "Limping or not jumping like before", "Drinking more", "Peeing more", "Blood in pee", "A lump", "Straining to poop")
SCORED_U3_FINDINGS = ("ears_discharge_odor", "eyes_discharge", "eyes_vision", "rf_09_dental", "long_heat", "concern_not_eating_cat")
# Not scored: one-off vomiting or diarrhea, sneezing, low energy, itching, hairballs, tear staining. Weight, vaccines, heartworm, fleas, exams and litter-box
# problems have their own penalties.


def concern_points(a, p):
    pts, names = 0, []
    for f in findings(a, p):
        if f["band"] == "U2" or f["id"] in SCORED_U3_FINDINGS or (f["id"] == "concern_u3" and any(x in SCORED_U3 for x in f["matched"])):
            pts += CONCERN_POINTS[f["band"]]
            names.append(f["sign"].lower() if f["id"] != "concern_u3" else ", ".join(x for x in f["matched"] if x in SCORED_U3).lower())
    return min(CONCERN_CAP, pts), names


verdict = dog.verdict
