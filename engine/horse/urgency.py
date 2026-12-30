"""Urgency verdict for the horse assessment.

Same five bands (U1-U5) and the same rule as dog and cat: the verdict is the most urgent band found, and any U1 finding stops the assessment.
The vet usually comes to the horse, so the owner wording is "Call an emergency vet now".
Everything here is DRAFT until an equine veterinarian signs it off. Main sources: E04 (UF/IFAS first aid), E09, E11, E12, E13, E15.
"""
from ..dog import urgency as dog

BANDS = {"U1": "Call an emergency vet now", "U2": "Call your vet today", "U3": "Book a vet visit soon", "U4": "Mention at the next checkup", "U5": "Tip"}
BAND_MEANING = dog.BAND_MEANING
ABORT_TITLE, ABORT_STATUS = dog.ABORT_TITLE, dog.ABORT_STATUS
EMERGENCY_HEADLINE, RESUME_NOTE = dog.EMERGENCY_HEADLINE, dog.RESUME_NOTE
EMERGENCY_MESSAGE = "Based on your answers, this may be life-threatening. Call an emergency vet now. Don't wait to see if it improves."
TIPS_TITLE = "While you wait for the vet"
FEVER_F = 102       # Dr. Anil, review of v1.0 (E40). E04 uses 101.5 and E09 uses 101
WHILE_YOU_WAIT = [
    "Keep yourself safe first. A frightened or painful horse can kick, fall or roll without warning.",
    "Keep {name} calm and quiet, with another horse in sight if that helps.",
    "Don't give any medicine, including bute or Banamine (flunixin), unless the vet tells you to.",
    "If you can do it safely, note the temperature, pulse, breathing rate and gum color, and tell the vet.",
]
# Dr. Anil: open it and deliver without waiting (E42, page he linked E43); no force or repositioning without guidance (E40)
RED_BAG = "**Red, velvety bag showing first?** The foal is suffocating. Cut or tear the red membrane open now, taking care not to injure the foal, and deliver the foal. **Don't wait for the vet to arrive, and never let a missed call delay you.** Don't pull hard or try to turn the foal without guidance. See [what to do when foaling takes too long](https://horsesidevetguide.com/drv/Observation/374/foaling-prolonged-labor-2nd-stage-labor-lasting-over-20-minutes/)."
NO_RED_BAG = "**No red bag?** Follow the vet's instructions on the phone, and don't pull hard or try to turn the foal without guidance."
EXTRA_TIPS = {   # E04 unless noted
    "colic_u1": "Take all feed away but leave water. Let {name} lie quietly, or take short, gentle walks. Don't walk {him} to exhaustion, and don't get in the way of rolling.",
    "down_u1": "Stay clear of the legs, and don't try to pull {name} up.",
    "limb_u1": "Don't move {name} unless {he} is in danger. A suspected fracture needs a proper splint before any transport.",
    "laminitis_u1": "Don't make {name} walk. Take grain and grass away.",
    "choke_u1": "Take away all feed and water. Don't put a hose or syringe in the mouth, and don't give oil. Use a muzzle only if you can do it safely.",
    "airway_u1": "Keep {name} still, in fresh air, away from dust and hay.",
    "wound_u1": "Press firmly with a thick, clean bandage. If blood soaks through, add more on top; don't take it off to look. Don't pull out anything stuck in the wound or push tissue back in.",
    "nail_u1": "Leave the object in place if you can, stop it going deeper, and ask the vet before pulling anything out.",
    "snake_u1": "Keep {name} still. Don't cut the bite, use a tourniquet or pack it in ice. Take the halter off if the face is swelling.",
    "neuro_u1": "Stay well back and keep your hands away from the mouth: rabies is rare but possible.",
    "toxic_u1": "Take the feed or plant away from every horse, and keep the bag, label or a photo for the vet. Call now, even if {name} seems well.",
    "heat_u1": "Move {name} to shade with a fan if you have one. Run cool water over {him} without stopping and don't scrape it off. Let {him} drink. Don't cover {him} with wet towels.",
    "diarrhea_u1": "Keep {name} away from other horses, and wash your hands and boots.",
    "foaling_u1": RED_BAG + " " + NO_RED_BAG,
    "foal_u1": "Keep the foal warm, dry and next to the mare. Don't bottle-feed unless the vet says so. Tell the vet if no first manure has passed by about 3 hours.",
    "starved_u1": "Offer water. Don't give grain: a starved horse can become very ill if fed too fast. Ask the vet what and how much to feed.",
    "eye_u1": "Keep {name} in a dark stall or fly mask. Don't force the lids open, and don't use any ointment you have at home: some can make it worse.",
    "trauma_u1": "Injuries can be hidden. Even if {name} seems fine, a vet check is the safest option.",
}

# ---- Emergency words in free text ----
_NEGATORS = dog._NEGATORS
COLIC, DOWN, LIMB = "Strong belly pain, repeated or violent rolling, or any colic sign for 15 minutes", "Down and can't get up, or collapsed", "Won't put weight on a leg, or a leg looks bent or unstable"
FOUNDER, CHOKE, AIR = "Suddenly footsore: leaning back, hot feet, won't walk", "Choke or gagging: feed, foam or fluid coming from the nose or mouth", "Breathing fast, hard or noisy at rest"
WOUND, NAIL, SNAKE = "Heavy bleeding, or a deep wound near a joint, tendon, chest or belly", "Nail or other object stuck in the foot", "Snake bite"
NEURO, TOXIC, HEAT = "Seizure, staggering or sudden strange behavior", "Ate cattle or poultry feed, broke into the grain, or ate a toxic plant", "Overheated: very hot, weak or breathing hard"
DIARRHEA = "Profuse watery or bloody diarrhea, or diarrhea with dullness, fever or not eating"
FOALING = "Foaling trouble: struggling to give birth, a red bag, no front feet 10 minutes after the water breaks, or afterbirth still in after 3 hours"
EYE = "Sore, swollen, cloudy, bulging or half-shut eye, or an eye injury"
TRAUMA, NOSEBLEED, NO_PEE = "Kicked, fell, hit by a vehicle, or attacked", "Nosebleed", "Not peeing at all"
SMOKE, BACK_LEGS = "Breathed smoke or strong chemical fumes", "Dragging the back legs, or can't move them"
DARK_MANURE, PROLAPSE = "Bloody, black or tarry manure", "Red or pink tissue sticking out under the tail"   # confirmed as U1 (E42)
NEWBORN, WEAK_FOAL = "Newborn not standing by 1 hour or not nursing by 2 hours", "Foal is weak or has stopped nursing"
TEXT_SIGNS = [   # a phrase in [brackets] is checked for a negation just before it
    (COLIC, ["[signs of colic]", "[has colic]", "[having colic]", "[colicking]", "[colicky]", "keeps rolling", "rolling in pain", "won't stop rolling", "thrashing", "severe belly pain", "severe stomach pain"]),
    (DOWN, ["can't get up", "cannot get up", "won't get up", "unable to get up", "can't stand", "cannot stand", "[collapsed]", "[collapse]", "[unconscious]", "[unresponsive]"]),
    (LIMB, ["can't put weight", "won't put weight", "not putting weight", "non weight bearing", "non-weight-bearing", "three legged", "three-legged", "[broken leg]", "leg is broken", "[fracture]", "[fractured]"]),
    (FOUNDER, ["[foundering]", "can't walk", "won't walk", "sawhorse stance"]),
    (CHOKE, ["[choking]", "food coming out of his nose", "food coming out of her nose", "feed coming out of his nose", "feed coming out of her nose", "food from the nose", "feed from the nose", "feed out of the nose"]),
    (AIR, ["not breathing", "can't breathe", "cant breathe", "cannot breathe", "unable to breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "hard to breathe", "gasping", "blue gums"]),
    (WOUND, ["won't stop bleeding", "bleeding heavily", "bleeding badly", "[heavy bleeding]", "[gushing]", "deep cut", "deep wound", "[impaled]", "can see bone"]),
    (NAIL, ["stepped on a nail", "nail in his foot", "nail in her foot", "nail in his hoof", "nail in her hoof", "nail in the foot", "nail in the hoof"]),
    (SNAKE, ["[snake bite]", "[snakebite]", "bitten by a snake", "[rattlesnake]"]),
    (NEURO, ["[seizure]", "[seizures]", "[seizing]", "[convulsing]", "[convulsions]", "[staggering]", "[circling]"]),
    (TOXIC, ["[poison]", "[poisoned]", "[poisoning]", "[monensin]", "[rumensin]", "got into the grain", "broke into the grain", "got into the feed", "broke into the feed", "got in the grain"]),
    (HEAT, ["heat stroke", "[heatstroke]", "[overheated]"]),
    (FOALING, ["red bag", "[retained placenta]", "afterbirth", "foal is stuck", "foal stuck"]),
    (WEAK_FOAL, ["foal won't nurse", "foal not nursing", "foal can't stand", "foal is weak", "stopped nursing"]),
]
_TOXINS = ("oleander", "yew", "red maple", "maple leaves", "rhododendron", "cattle feed", "cow feed", "chicken feed", "poultry feed", "medicated feed", "rat poison", "antifreeze", "too much grain", "bag of grain")
_ATE = dog._ATE + ("eating", "eat")
_norm = dog._norm
TEXT_FIELDS = dog.TEXT_FIELDS


def text_emergencies(text):
    t, found = _norm(text), []
    for concern, phrases in TEXT_SIGNS:
        for ph in phrases:
            word = ph.strip("[]")
            i = t.find(" " + word + " ")
            if i < 0 or (ph.startswith("[") and dog.negated(t[:i].split()[-3:])):
                continue
            found.append((concern, word))
            break
    if not any(c == TOXIC for c, _ in found):
        ate, tox = next((w for w in _ATE if f" {w} " in t), None), next((w for w in _TOXINS if f" {w} " in t), None)
        if ate and tox:
            found.append((TOXIC, f"{ate} ... {tox}"))
    return found


EMERGENCY_CONCERNS = [COLIC, DOWN, LIMB, FOUNDER, CHOKE, AIR, WOUND, NAIL, SNAKE, NEURO, TOXIC, HEAT, DIARRHEA, EYE, TRAUMA, NOSEBLEED, NO_PEE, SMOKE, BACK_LEGS,
                      DARK_MANURE, PROLAPSE, FOALING, NEWBORN, WEAK_FOAL]
MILD_COLIC, FEVER, LAME = "Mild belly discomfort that has settled", f"Temperature over {FEVER_F}°F", "Lame at the walk"
LOOSE, HIVES, HOT_LEG = "Loose or watery manure, but bright and eating", "Hives or a swollen face", "Swollen leg or joint"
OFF_FEED, LESS_MANURE, STRAIN_MANURE = "Not eating, or refusing hay or feed", "Not passing manure, or much less than usual", "Straining to pass manure"
STRAIN_PEE, BLOOD_PEE, BELLY = "Straining to pee, or passing very little", "Blood in the pee, or red or brown pee", "Belly looks swollen or bloated"
NOT_DRINKING, SWEATING, MAGGOTS = "Not drinking, or drinking much less", "Sweating without exercise or heat", "Maggots or fly eggs on the skin or in a wound"
SMALL_WOUND, SORE_FOOT, CHEWING = "Wound or bleeding that isn't heavy", "Sore foot, or reluctant to move", "Trouble chewing or swallowing"
DULL, VULVA = "Weak, stumbling, holding the head tilted, or very dull", "Discharge from the vulva"
WEIGHT, REPEAT, COUGH, QUID, LUMP, RIDDEN, STIFF, ITCH = ("Losing weight", "Mild colic more than once lately", "Cough or runny nose", "Dropping chewed feed", "New lump",
                                                         "New behavior when ridden or handled", "Stiff or slightly lame", "Itching, hair loss or skin swelling")
DRINK_MORE, PEE_MORE, LOW_ENERGY = "Drinking more than usual", "Peeing more than usual", "Less energy than usual"
# Dr. Anil's table for a horse that isn't eating (E42): bright, comfortable and normal manure = U2; any of these as well = U1
OFF_FEED_NONE = "None of these: bright, comfortable and passing normal manure"
OFF_FEED_SIGNS = ["Dull or depressed", "Lying down more", "Pawing", "Sweating", "Bloated belly", "Fever", "No manure"]
PAWING, BELLY_LOOK, UP_DOWN = "Pawing repeatedly at the ground", "Looking at, kicking or biting the belly", "Repeatedly lying down and getting up"
OTHER_CONCERNS = [MILD_COLIC, PAWING, BELLY_LOOK, UP_DOWN, OFF_FEED, LESS_MANURE, STRAIN_MANURE, BELLY, SWEATING, NOT_DRINKING, STRAIN_PEE, BLOOD_PEE, LOOSE, FEVER, DULL, LAME, SORE_FOOT, HOT_LEG, SMALL_WOUND, MAGGOTS, CHEWING, HIVES, VULVA,
                  WEIGHT, LOW_ENERGY, DRINK_MORE, PEE_MORE, REPEAT, COUGH, QUID, LUMP, RIDDEN, STIFF, ITCH]
CONCERNS = EMERGENCY_CONCERNS + OTHER_CONCERNS
MARE_ONLY = (FOALING, VULVA)
NEWBORN_ONLY = (NEWBORN, WEAK_FOAL)


def _months(a):
    v = a.get("age")
    return None if v is None else int(v.get("years") or 0) * 12 + int(v.get("months") or 0) if isinstance(v, dict) else int(v)


def concerns_for(a):
    """Foaling signs only for mares, newborn signs only for foals under 1 month."""
    m = _months(a)
    return [x for x in CONCERNS if (x not in MARE_ONLY or (a.get("sex") == "Mare" and (m is None or m >= 12))) and (x not in NEWBORN_ONLY or m == 0)]


def text_hits(a):
    """Typed emergencies. A mare's or nursing owner may type a sign about her foal, so a foal sign is kept for foals and mares."""
    out = []
    for k, _ in TEXT_FIELDS:
        txt = " ".join((a.get(k) or "").split())
        for c, w in text_emergencies(txt):
            if c == FOALING and a.get("sex") != "Mare":
                continue
            if c == WEAK_FOAL and a.get("sex") != "Mare" and (_months(a) or 0) >= 6:
                continue
            out.append((c, w, txt if len(txt) <= 120 else txt[:117] + "..."))
    return out


def concerns(a):
    sel = list(a.get("concerns") or []) + [c for c, _, _ in text_hits(a)]
    return [x for x in dict.fromkeys(sel) if x != "None"]


def off_feed_with(a):
    """The signs that turn "not eating" into an emergency, from the follow-up question or the main list."""
    sel = concerns(a)
    if OFF_FEED not in sel:
        return []
    return [f"Not eating, with: {x.lower()}" for x in a.get("off_feed_signs") or [] if x in OFF_FEED_SIGNS] + [x for x in (DULL, UP_DOWN, PAWING, SWEATING, BELLY, FEVER, LESS_MANURE) if x in sel]


def emergency_selected(a):
    return [x for x in concerns(a) if x in EMERGENCY_CONCERNS] + off_feed_with(a)


# id, signs that trigger it, short sign, what to do, sources
U1_RULES = [
    ("colic_u1", (COLIC,), "Colic", "Call an emergency vet now. Some types of colic are fatal within hours, and early treatment gives the best chance.", ["E09", "E04"]),
    ("down_u1", (DOWN,), "Down or collapsed", "Call an emergency vet now. A horse that can't get up is in serious danger.", ["E37"]),
    ("limb_u1", (LIMB,), "Won't bear weight on a leg", "Call an emergency vet now. It may be a fracture, a deep infection in the foot or a joint injury.", ["E04", "E09"]),
    ("laminitis_u1", (FOUNDER,), "Possible laminitis (founder)", "Call an emergency vet now. Laminitis damages the foot fast, and early treatment improves the chance of recovery.", ["E11"]),
    ("choke_u1", (CHOKE,), "Choke", "Call an emergency vet now. The food pipe is blocked. Your horse can still breathe, but the blockage must be cleared by a vet.", ["E04", "E09"]),
    ("airway_u1", (AIR,), "Struggling to breathe", "Call an emergency vet now.", ["E04", "E09"]),
    ("wound_u1", (WOUND,), "Heavy bleeding or a deep wound", "Call an emergency vet now. A small wound near a joint, tendon, chest or belly can be far worse than it looks.", ["E04", "E09"]),
    ("nail_u1", (NAIL,), "Object in the foot", "Call an emergency vet now. Even a small puncture can reach deep structures in the foot.", ["E04", "E08"]),
    ("snake_u1", (SNAKE,), "Snake bite", "Call an emergency vet now. Swelling around the face can block the nostrils.", ["E04"]),
    ("neuro_u1", (NEURO,), "Seizure, staggering or strange behavior", "Call an emergency vet now, and keep people and other animals away.", ["E37"]),
    ("toxic_u1", (TOXIC,), "Dangerous feed or plant", "Call an emergency vet now, before any signs show. Some cattle and poultry feeds and a few garden plants can kill a horse, and too much grain can cause laminitis.", ["E15", "E33", "E07"]),
    ("heat_u1", (HEAT,), "Overheated", "Call an emergency vet now and start cooling. A temperature of 103°F or more in a hot, weak horse is heat exhaustion; over 106°F is heat stroke.", ["E04"]),
    ("diarrhea_u1", (DIARRHEA,), "Watery diarrhea in a sick horse", "Call an emergency vet now. Horses can lose dangerous amounts of fluid, and some causes spread to other horses.", ["E37", "E41"]),
    ("foaling_u1", (FOALING,), "Foaling trouble", "Call an emergency vet now if the water has broken and you can't see front feet within 10 minutes. Most foals arrive within 30 minutes of the water breaking, and the afterbirth should pass within 3 hours.", ["E39", "E12", "E13", "E40", "E42", "E43"]),
    ("foal_u1", (NEWBORN, WEAK_FOAL), "Weak or slow newborn foal", "Call an emergency vet now. A healthy foal stands by about 1 hour and nurses by 2 hours.", ["E13", "E40"]),
    ("eye_u1", (EYE,), "Sore, cloudy or injured eye", "Call an emergency vet now. Eyes can get worse within hours.", ["E09", "E04", "E40"]),
    ("trauma_u1", (TRAUMA,), "Kick, fall, collision or attack", "Call an emergency vet now, even if your horse seems fine. Injuries can be hidden.", ["E41"]),
    ("nosebleed_u1", (NOSEBLEED,), "Nosebleed", "Call an emergency vet now.", ["E41", "E09"]),
    ("urine_u1", (NO_PEE,), "Can't pee", "Call an emergency vet now. A horse that can't pee at all can become dangerously ill within hours.", ["E41", "E09"]),
    ("smoke_u1", (SMOKE,), "Breathed smoke or fumes", "Call an emergency vet now.", ["E41"]),
    ("back_legs_u1", (BACK_LEGS,), "Can't use the back legs", "Call an emergency vet now.", ["E41", "E09"]),
    ("dark_manure_u1", (DARK_MANURE,), "Bloody or very dark manure", "Call an emergency vet now.", ["E41", "E42"]),
    ("prolapse_u1", (PROLAPSE,), "Tissue sticking out under the tail", "Call an emergency vet now.", ["E41", "E42"]),
]
WORSE_U3 = "Book a vet visit soon. Call today if it gets worse or your horse stops eating or drinking."      # his wording for U3 signs (E41)
COLIC_U2 = "Call your vet today. If it lasts 15 minutes, comes back or gets stronger, treat it as an emergency."      # 15 minutes: agreed in E40
# "Call today" signs from Dr. Anil's options list (E41): id, sign, short sign, what to do, sources
U2_RULES = [
    ("pawing", PAWING, "Pawing at the ground", COLIC_U2, ["E41", "E40"]),
    ("belly_look", BELLY_LOOK, "Looking at, kicking or biting the belly", COLIC_U2, ["E41", "E40"]),
    ("up_down", UP_DOWN, "Repeatedly lying down and getting up", COLIC_U2, ["E41", "E40"]),
    ("off_feed", OFF_FEED, "Not eating or refusing feed", "Call your vet today.", ["E41", "E28", "E42"]),
    ("less_manure", LESS_MANURE, "No manure, or much less than usual", "Call your vet today.", ["E41", "E04"]),
    ("strain_manure", STRAIN_MANURE, "Straining to pass manure", "Call your vet today.", ["E41"]),
    ("belly", BELLY, "Swollen belly", "Call your vet today.", ["E41"]),
    ("sweating", SWEATING, "Sweating for no clear reason", "Call your vet today.", ["E41"]),
    ("not_drinking", NOT_DRINKING, "Not drinking", "Call your vet today.", ["E41", "E28"]),
    ("strain_pee", STRAIN_PEE, "Straining to pee", "Call your vet today.", ["E41", "E09"]),
    ("blood_pee", BLOOD_PEE, "Blood in the pee, or red or brown pee", "Call your vet today.", ["E41", "E09"]),
    ("wound", SMALL_WOUND, "Wound or bleeding", "Call your vet today.", ["E41", "E04"]),
    ("maggots", MAGGOTS, "Maggots", "Call your vet today.", ["E41"]),
    ("chewing", CHEWING, "Trouble chewing or swallowing", "Call your vet today.", ["E41", "E25"]),
]
LATE = ("Overdue", "Not sure")


def findings(a, p):
    sel, age, out = concerns(a), p.get("age_months", 96), []
    typed = {c: f'You wrote: "{txt}"' for c, w, txt in text_hits(a)}
    conds, coat, eyes, beh = (a.get(k) or [] for k in ("conditions", "coat_skin", "eyes", "behaviors"))
    bc, infoal = a.get("body_condition"), a.get("sex") == "Mare" and "foal" in (a.get("mare_status") or "").lower() and a.get("mare_status") != "Nursing a foal"

    def pick(*names):
        return [typed.get(x, x) for x in names if x in sel]

    def add(id, band, sign, guidance, matched, sources):
        out.append({"id": id, "band": band, "label": BANDS[band], "sign": sign, "guidance": guidance, "matched": matched, "sources": sources})

    # --- U1 ---
    for id, names, sign, guide, src in U1_RULES:
        m = pick(*names) + (["Eyes: cloudy, swollen or half-shut"] if id == "eye_u1" and "Cloudy, swollen or half-shut" in eyes else [])
        if m:
            add(id, "U1", sign, guide, m, src)
    thin = bc in ("Extremely thin", "Very thin")
    if thin and pick(DULL, DOWN):
        add("starved_u1", "U1", "Very thin and weak", "Call an emergency vet now. Feeding a starved horse needs a vet's plan.", ["Body condition: " + bc.lower()] + pick(DULL, DOWN), ["E14"])
    if off_feed_with(a):
        add("off_feed_u1", "U1", "Not eating, with other warning signs", "Call an emergency vet now.", pick(OFF_FEED) + off_feed_with(a), ["E42", "E41"])

    # --- U2: call today ---
    if pick(MILD_COLIC):
        add("mild_colic", "U2", "Mild belly discomfort that has settled", "Call your vet today and describe what you saw. If any sign comes back, lasts more than 15 minutes or gets stronger, treat it as an emergency.", pick(MILD_COLIC), ["E09", "E04"])
    if pick(FEVER):
        add("fever", "U2", "Fever", "Call your vet today. Keep your horse away from others until you know the cause.", pick(FEVER), ["E40", "E04", "E09"])
    if pick(LAME, HOT_LEG, SORE_FOOT):
        add("lame", "U2", "Lame at the walk, a sore foot or a swollen leg", "Call your vet today, and don't ride. If your horse stops putting weight on the leg, treat it as an emergency.", pick(LAME, HOT_LEG, SORE_FOOT), ["E09", "E04", "E41"])
    if pick(LOOSE):
        add("diarrhea", "U2", "Watery diarrhea", "Call your vet today. If your horse turns dull, stops eating or has a fever, treat it as an emergency.", pick(LOOSE), ["E37"])
    for id, name, sign, guide, src in U2_RULES:
        if pick(name) and not (id == "off_feed" and off_feed_with(a)):
            add(id, "U2", sign, guide, pick(name), src)
    if pick(HIVES):
        add("hives", "U2", "Hives or a swollen face", "Call your vet today. If breathing gets noisy or hard, treat it as an emergency.", pick(HIVES), ["E04", "E37"])
    if pick(DULL) and not thin:
        add("dull", "U2", "Weak, stumbling, head tilt or very dull", "Call your vet today and take a temperature if you can.", pick(DULL), ["E04", "E37"])
    if pick(VULVA):
        if infoal:
            add("discharge_foal", "U2", "Discharge from the vulva while in foal", "Call your vet today: it can be a sign of an infection that threatens the pregnancy.", pick(VULVA), ["E37"])
        else:
            add("discharge", "U3", "Discharge from the vulva", "Book a vet visit soon.", pick(VULVA), ["E37"])
    if thin and not any(f["id"] == "starved_u1" for f in out):
        add("very_thin", "U2", "Very thin", "Call your vet today for an exam and a feeding plan. Don't start grain: a starved horse must be fed small hay meals first.", ["Body condition: " + bc.lower()], ["E14"])

    # --- U3: book soon ---
    if pick(WEIGHT) or bc == "Thin":
        add("weight_loss", "U3", "Losing weight or too thin", "Book a vet visit soon to check teeth, worms and overall health before feeding more grain.", pick(WEIGHT) + (["Body condition: thin"] if bc == "Thin" else []), ["E25", "E37"])
    if a.get("slow_shedding") == "Yes" and "PPID (Cushing's)" not in conds:
        add("ppid_coat", "U3", "Long coat, or slow to shed", "Book a vet visit soon and ask about a PPID (Cushing's) blood test. It is common from age 15 and can be treated.", ["Coat: long or slow to shed"], ["E10"])
    if "Laminitis (ever)" in conds and a.get("neck_crest") in ("Thick and firm", "Large or drooping"):
        add("laminitis_risk", "U3", "Past laminitis with a thick crest", "Book a vet visit soon for an insulin test and a prevention plan, before the next bout.", ["Laminitis (ever)", "Crest: " + a["neck_crest"].lower()], ["E17", "E06"])
    if pick(REPEAT):
        add("repeat_colic", "U3", "Mild colic more than once", "Book a vet visit soon to look for the cause.", pick(REPEAT), ["E28"])
    if pick(COUGH):
        add("cough", "U3", "Cough or runny nose", "Book a vet visit soon. Rest your horse, and keep others away if there is a fever or thick discharge.", pick(COUGH), ["E20"])
    if pick(QUID):
        add("quidding", "U3", "Dropping chewed feed", "Book a dental exam with your vet soon: this usually means mouth pain.", pick(QUID), ["E25"])
    late = [n for k, n in (("vac_tetanus", "Tetanus"), ("vac_eeewee", "EEE/WEE"), ("vac_wnv", "West Nile"), ("vac_rabies", "Rabies")) if a.get(k) in LATE]
    if late or a.get("vaccine_records") in ("Unknown", "Never vaccinated"):
        add("vaccines_unknown", "U3", "Core vaccines unknown or due", "Book a vet visit soon to bring them up to date.", [f"{x}: overdue or not sure" for x in late] or ["Vaccine records: " + a["vaccine_records"].lower()], ["E01"])
    m = pick(LUMP) + (["Skin: new lump"] if "New lump" in coat and not pick(LUMP) else [])
    if m:
        add("lump", "U3", "New lump", "Book a vet visit soon to have it looked at.", m, ["E37"])
    m = pick(RIDDEN) + (["Behavior has changed lately"] if a.get("behavior_change") == "Yes" and not pick(RIDDEN) else [])
    if m:
        add("behavior_change", "U3", "Change in behavior", "Book a vet visit soon. Pain is a common reason, so check back, feet, teeth and saddle before training.", m, ["E23", "E32"])
    if pick(STIFF):
        add("stiff", "U3", "Stiff or slightly lame", "Book a vet visit soon and keep work light until then.", pick(STIFF), ["E37"])
    if "Watery or gunky" in eyes:
        add("eye_gunk", "U3", "Watery or gunky eyes", "Book a vet visit soon. If the eye looks sore, cloudy or half-shut, call an emergency vet now.", ["Eyes: watery or gunky"], ["E09"])
    if pick(DRINK_MORE, PEE_MORE):
        add("thirst", "U3", "Drinking or peeing more", WORSE_U3, pick(DRINK_MORE, PEE_MORE), ["E41"])
    if pick(LOW_ENERGY):
        add("low_energy", "U3", "Less energy than usual", WORSE_U3, pick(LOW_ENERGY), ["E41"])
    if a.get("appetite") == "Eating less" and not pick(OFF_FEED):
        add("eating_less", "U3", "Eating less", "Book a vet visit soon. Call today if your horse stops eating.", ["Appetite: eating less"], ["E19", "E25"])

    # --- U4: next checkup ---
    if bc in ("Overweight", "Obese") and not infoal and a.get("mare_status") != "Nursing a foal":
        add("overweight", "U4", "Overweight", "Mention at the next checkup and ask for a target weight. Extra weight raises the risk of insulin problems and laminitis.", ["Body condition: " + bc.lower()], ["E17"])
    if a.get("fec") in ("Over 12 months ago", "Never / not sure") and age >= 12:
        add("no_fec", "U4", "No recent fecal egg count", "Mention at the next checkup: one manure test shows whether your horse needs extra deworming.", ["Egg count: " + a["fec"].lower()], ["E02"])
    if a.get("coggins") in ("Over 12 months ago", "Never / not sure"):
        add("coggins", "U4", "Coggins test out of date", "Mention at the next checkup. You need a negative test to cross state lines, and most shows and barns ask for one.", ["Coggins: " + a["coggins"].lower()], ["E16", "E35"])
    old = age >= 180
    if a.get("last_vet_visit") in ("1-2 years ago", "Over 2 years ago", "Never / not sure") or (old and a.get("last_vet_visit") == "6-12 months ago"):
        add("exam_overdue", "U4", "Wellness exam overdue", "Book a check-up when you next speak to your vet: from age 15, every 6 months." if old else "Book a yearly check-up when you next speak to your vet.",
            ["Last exam: " + a["last_vet_visit"].lower()], ["E40"] if old else ["E37"])
    if a.get("dental_exam") in ("1-2 years ago", "Over 2 years ago", "Never / not sure") and age >= 12:
        add("dental_overdue", "U4", "Dental exam overdue", "Mention at the next checkup: every adult horse needs one a year.", ["Last dental exam: " + a["dental_exam"].lower()], ["E25"])
    m = pick(ITCH) + [f"Skin: {x.lower()}" for x in coat if x in ("Itching or rubbed mane and tail", "Round bald patches")]
    if m:
        add("itch", "U3", "Itching or hair loss", WORSE_U3, m, ["E41", "E34"])
    m = [f"Skin: {x.lower()}" for x in coat if x in ("Crusts or scabs on the back", "Sores on the heels or pasterns", "Sunburn on pink skin")]
    if m:
        add("skin", "U4", "Skin trouble", "Mention at the next checkup. Book sooner if it spreads, weeps or hurts.", m, ["E34"])
    if "Cribbing or wind-sucking" in beh:
        add("cribbing", "U4", "Cribbing or wind-sucking", "Mention at the next checkup: ask about ulcers, teeth and ways to add forage and turnout.", ["Behavior: cribbing or wind-sucking"], ["E24", "E23"])

    # --- U5: tips ---
    if a.get("fly_control") == "No":
        add("flies", "U5", "No fly control", "Tip: a fly mask and sheet work all day; sprays wear off within hours.", ["Fly control: no"], ["E31"])
    if a.get("salt") == "No":
        add("salt", "U5", "No salt", "Tip: put out plain salt, loose or as a block, next to fresh water.", ["Salt: no"], ["E03"])
    if a.get("hay_units") == "flakes a day" and not a.get("flake_weight_lb"):
        add("weigh_hay", "U5", "Hay isn't weighed", "Tip: weigh a few flakes with a luggage scale. Flakes vary a lot from bale to bale.", ["Hay: measured in flakes"], ["E37"])
    if a.get("tack_fit") in ("1-2 years ago", "Over 2 years ago", "Never / not sure"):
        add("tack", "U5", "Saddle fit not checked lately", "Tip: check the fit with no pad and look for even sweat marks after a ride.", ["Saddle fit: " + a["tack_fit"].lower()], ["E32"])
    order = list(BANDS)
    out.sort(key=lambda f: order.index(f["band"]))
    return out


def gaps(a, food_status=None):
    g = []
    if a.get("body_condition") in (None, "Not sure"):
        g.append("Body condition (needed for the nutrition score)")
    if a.get("hay_units") == "flakes a day" and not a.get("flake_weight_lb"):
        g.append("The weight of one flake of hay, so the amount can be checked")
    if a.get("hay_units") in ("lb a day", "flakes a day") and a.get("hay_quantity") in (None, ""):
        g.append("How much hay is fed a day")
    if a.get("grain_units") == "scoops a day":
        g.append("The weight of one scoop of grain, so the meal size can be checked")
    if not any(a.get(k) for k in ("vac_tetanus", "vac_eeewee", "vac_wnv", "vac_rabies", "vaccine_records")):
        g.append("Vaccines")
    for k, label in (("deworming", "How your horse is dewormed"), ("coggins", "Date of the last Coggins test"), ("last_vet_visit", "Date of the last wellness exam"),
                     ("dental_exam", "Date of the last dental exam"), ("company", "Contact with other horses (needed for the behavior score)")):
        if not a.get(k):
            g.append(label)
    if a.get("farrier_weeks") in (None, ""):
        g.append("Weeks since the last farrier visit (needed for the hygiene score)")
    return g


def verdict(fs, gs):
    if not fs:
        return {"band": None, "label": dog.verdict(fs, gs)["label"]}
    return {"band": fs[0]["band"], "label": BANDS[fs[0]["band"]]}
