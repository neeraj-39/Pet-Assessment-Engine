"""Urgency signs and findings for guinea pigs. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

The signs and levels marked GP13 were decided by Dr. Anil Chougule in his options review (21 November 2026), and those marked GP16 in his review of Small Mammals v1.0 (29 December 2026).
"""
from ..dog import urgency as dog
from ..shared import core, small

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats guinea pigs. Not every emergency clinic does.",
    "Put {name} in a small carrier with a towel and hay, away from heat, cold and noise.",
    "Don't give any medicine you have at home. Common antibiotics, such as penicillin types, can kill a guinea pig.",
]
OPT = "GP13"             # Dr. Anil's options review: his signs and levels
REV = "GP16"             # his review of Small Mammals v1.0
GUT, NODROP, AIR, DOWN, FIT, TOXIC, PEE, HEAT = ("Not eating hay or usual food", "Not passing droppings (poop), or passing fewer or smaller droppings than usual", "Breathing fast, hard or noisy, or with an open mouth", "Collapsed or can't stand", "Seizure, shaking uncontrollably, or rolling over and over",
                                                 "Ate something harmful", "Not peeing at all, or trying to pee with little or nothing coming out", "Overheated: panting, limp or stretched out")
BELLY, LEGS, FLY, FALL, CHOKE, SMOKE, PINK, EYEOUT, BLEED = ("Belly looks swollen or unusually large", "Dragging the back legs", "Maggots or flies on the skin", "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Choking or gagging", "Breathed smoke or nonstick pan fumes",
                                                             "Something pink sticking out of the bottom", "Eye suddenly bulging out, or bulging after an injury", "Bleeding")
BIRTH, LATE = "Trouble giving birth: straining with no pup, or heavy bleeding", "Pregnant for more than 70 days"
STRAIN, WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, NOSE, LIMP, WEAK, REDPEE = ("Straining to pee, but pee comes out", "Weak or wobbly, stumbling or losing balance", "Wound that isn't bleeding", "Eye that has slowly started to bulge", "Red or squinting eye", "Diarrhea", "Repeated coughing, or unusual breathing sounds", "Sneezing or runny nose, or crusty eyes",
                                                                           "Limping, or stiff or swollen joints", "Unusually quiet, tired or less active", "Blood in the pee, or squeaking while peeing")
NOPOOP, BLACK, DROOL, FOOT, JAW, RETCH = "Straining to poop, or trouble passing droppings", "Black, tarry or bloody poop", "Drooling or difficulty chewing", "Swollen, sore or red feet", "Swollen jaw or cheek", "Retching, or dropping chewed food from the mouth"
LESS, HUNCH, TILT, VULVA = "Eating a little less", "Sitting hunched with fluffed-up fur", "Head tilt", "Blood or discharge from the vulva"
THIN, THIRST, PEEMORE, LUMP, ITCHBAD, ITCH = "Losing weight", "Drinking more", "Peeing more", "A lump", "New, lasting, painful or widespread itching or hair loss", "Mild itching or hair loss"
FEMALE = (BIRTH, LATE, VULVA)

SIGNS = core.Signs(
    [("gut_u1", (GUT,), "Not eating", "Go to a vet now: for guinea pigs this is an emergency. A guinea pig that stops eating can die within a day or two.", "Don't force food into {name} unless a vet tells you to.", ["GP03", "GP06", OPT]),
     ("nodrop_u1", (NODROP,), "No droppings, or fewer than usual", "Go to a vet now: for guinea pigs this is an emergency.", "Take a few of the last droppings, or a photo of them, with you.", ["GP02", OPT, REV]),
     ("air_u1", (AIR,), "Trouble breathing", "Go to a vet now. Pneumonia is common in guinea pigs and gets worse fast.", "Keep {name} upright and don't cover the nose.", ["GP06", OPT]),
     ("down_u1", (DOWN,), "Collapsed or can't stand", "Go to a vet now.", "Wrap {name} in a towel. A warm, not hot, bottle beside {him} helps.", ["GP04", "GP12", OPT]),
     ("fit_u1", (FIT,), "Seizure or rolling", "Go to a vet now.", "Pad the carrier with rolled towels so {name} can't hurt {him}self.", ["GP12", OPT]),
     ("toxic_u1", (TOXIC,), "Ate something harmful", "Go to a vet now. Guinea pigs can't vomit, so don't wait for signs.", "Take the plant, food or packaging, or a photo of it, with you.", ["GP07", "GP12", OPT]),
     ("pee_u1", (PEE,), "Can't pee", "Go to a vet now: a pet that can't pee can become dangerously ill within hours. A stone may be blocking the way out.", None, ["GP06", OPT]),
     ("heat_u1", (HEAT,), "Overheated", "Go to a vet now. Guinea pigs can die of heatstroke in a warm room.", "Move {name} somewhere cool and shaded, and wipe the ears and feet with cool, not icy, water. Don't delay the trip.", ["GP09", "GP10", OPT, REV]),
     ("belly_u1", (BELLY,), "Swollen belly", "Go to a vet now: a swollen or tight belly can be life-threatening. Gas builds up quickly.", "Don't give food or gas drops first.", ["GP01", "GP02", OPT]),
     ("legs_u1", (LEGS,), "Dragging the back legs", "Go to a vet now, keeping your guinea pig still and calm on the way.", "Lift {name} on a flat, firm surface, such as a board with a towel.", [OPT, REV]),
     ("flystrike_u1", (FLY,), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", "Pick off any maggots you can see if it doesn't delay you. Don't bathe {name}, use insecticides, or delay the trip to remove maggots.", [OPT, REV]),
     ("hurt_u1", (FALL,), "Accident or animal attack", "Go to a vet now, even if your guinea pig seems fine: injuries can be hidden.", "Lift {name} with the whole body supported, and keep {him} still.", ["GP12", OPT]),
     ("choke_u1", (CHOKE,), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["GP12", OPT]),
     ("smoke_u1", (SMOKE,), "Breathed smoke or fumes", "Go to a vet now, even if your guinea pig looks fine.", "Get {name} into fresh air first.", [OPT, REV]),
     ("pink_u1", (PINK,), "Tissue out of the bottom", "Go to a vet now.", "Keep the tissue clean and moist, and don't push it back in.", [OPT, REV]),
     ("eye_u1", (EYEOUT,), "Eye suddenly bulging", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", [OPT, REV]),
     ("bleed_u1", (BLEED,), "Bleeding", "Go to a vet now. Guinea pigs are small and can't lose much blood.", "Press gently on the bleeding with a clean cloth.", ["GP12", OPT]),
     ("birth_u1", (BIRTH,), "Trouble giving birth", "Go to a vet now. Difficult births are common in guinea pigs, and she may need surgery.", "Bring any pups along, warm and dry, in a small box.", ["GP03", "GP05"]),
     ("late_u1", (LATE,), "Overdue to give birth", "Go to a vet now. A pregnancy past 70 days puts her and the pups in danger.", None, ["GP06", REV])],
    [STRAIN, WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, NOSE, LIMP, WEAK, REDPEE, NOPOOP, BLACK, DROOL, FOOT, JAW, RETCH, LESS, HUNCH, TILT, VULVA, THIN, THIRST, PEEMORE, LUMP, ITCHBAD, ITCH],
    [(GUT, ["hasn't eaten since", "hasn't eaten today", "not eaten since", "won't eat anything", "not eating at all", "stopped eating"]), (NODROP, ["no droppings", "no poop", "not pooping", "hasn't pooped"]),
     (AIR, ["can't breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "gasping", "open mouth breathing", "mouth breathing", "not breathing"]),
     (BELLY, ["swollen belly", "bloated belly", "[bloated]", "[bloat]", "tight belly"]), (PEE, ["can't pee", "not peeing", "straining to pee"]), (RUNS, ["watery diarrhea", "has diarrhea"]),
     (DOWN, ["[collapsed]", "gone limp", "went limp", "is limp", "[unconscious]", "[unresponsive]", "can't stand", "not moving"]), (HEAT, ["heat stroke", "[heatstroke]", "[overheated]"]), (FIT, ["[seizure]", "[seizures]", "keeps rolling", "[convulsions]"]),
     (LEGS, ["dragging his back legs", "dragging her back legs", "can't move his back legs", "can't move her back legs", "[paralyzed]"]), (FLY, ["[maggots]", "[maggot]", "[flystrike]", "fly eggs"]), (CHOKE, ["is choking", "[choking]", "keeps gagging"]), (SMOKE, ["breathed smoke", "smoke in the room", "teflon fumes"]),
     (FALL, ["bitten by a dog", "bitten by a cat", "attacked by", "was dropped", "got stepped on", "was stepped on"]), (BLEED, ["bleeding heavily", "won't stop bleeding", "is bleeding"]), (TOXIC, ["[poison]", "[poisoned]", "rat bait"]), (BIRTH, ["pup is stuck", "baby is stuck", "can't give birth"])],
    ("chocolate", "avocado", "rhubarb", "lily", "azalea", "onion", "potato leaves", "tomato leaves", "rat poison", "antifreeze", "pills"),
    lambda s, a: s not in FEMALE or a.get("sex") == "Female")
SOON = "Book a vet visit soon. See a vet today if it gets worse, or your guinea pig stops eating or drinking."


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked, typed or combined. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    f = core.Findings(SIGNS, a, BANDS)
    age, preg, bc = p.get("age_months", 24), p.get("expecting"), a.get("body_condition")
    f.emergencies()
    if a.get("droppings") in ("None in 12 hours", "Fewer or smaller") and not f.pick(NODROP):
        f.add("nodrop_u1", "U1", "No droppings, or fewer than usual", "Go to a vet now: for guinea pigs this is an emergency.", ["Droppings: " + a["droppings"].lower()], [OPT, REV])
    if preg == "pregnant" and f.pick(LESS, WEAK):
        f.add("toxemia_u1", "U1", "Pregnant and eating less or weak", "Go to a vet now. Late in pregnancy this can be toxemia, which kills quickly.", f.pick(LESS, WEAK), ["GP05"])
    if preg == "pregnant" and age >= 6 and a.get("had_litter") in ("No", "Not sure"):
        f.add("first_litter", "U2", "First litter after 6 months of age", "See a vet today to plan the birth. Her pelvis may no longer open wide enough, and most of these sows need a cesarean.", ["Pups before: " + a["had_litter"].lower()], ["GP05", REV])
    elif preg == "pregnant":
        f.add("pregnant", "U3", "Pregnant, or might be", "Book a vet visit soon to confirm it and plan the birth.", ["Breeding status: pregnant or might be"], ["GP05", "GP12"])
    less = f.pick(LESS) + (["Appetite: eating less"] if a.get("appetite") == "Eating less" else [])
    if less:
        f.add("eating_less", "U2", "Eating less", "See a vet today. If your guinea pig stops eating, or passes fewer or smaller droppings, go now.", less, ["GP03", "GP06"])
    ey = a.get("eyes") or []
    m = f.pick(NOSE) + [f"Eyes: {x.lower()}" for x in ey if x in small.RUNNY_EYES]
    if m:
        f.add("nose", "U2", "Runny nose, sneezing or crusty eyes", "See a vet today: it can be pneumonia, which gets harder to treat the longer it goes. Go now if breathing looks hard.", m, ["GP01", "GP06", OPT])
    m = f.pick(EYE) + [f"Eyes: {x.lower()}" for x in ey if x in small.SORE_EYES]
    if m:
        f.add("eye", "U2", "Sore eye", "See a vet today.", m, [OPT])
    te = a.get("teeth") or ""
    m = f.pick(DROOL) + ([f"Teeth and mouth: {te.lower()}"] if te not in ("", "Normal", "Not sure") else []) + (["Appetite: picky, drops food"] if (a.get("appetite") or "").startswith("Picky") else [])
    if m:
        f.add("teeth", "U2", "Drooling, or trouble chewing", "See a vet today. Overgrown back teeth can trap the tongue and stop a guinea pig eating.", m, ["GP04", "GP06", OPT])
    f.table([("jaw", "U2", (JAW,), "Swollen jaw or cheek", "See a vet today.", [OPT]),
             ("limp", "U2", (LIMP,), "Limping, or stiff or swollen joints", "See a vet today: a limping guinea pig needs quick care. Mention the diet: stiff joints can be a sign of too little vitamin C.", ["GP02", OPT]),
             ("strain_pee", "U2", (STRAIN,), "Straining to pee", "See a vet today. If no pee comes out at all, go to a vet now.", ["GP06", OPT]),
             ("red_pee", "U2", (REDPEE,), "Blood in the pee, or pain when peeing", "See a vet today: bladder stones are common. If no pee comes out, go now.", ["GP05", "GP06", OPT]),
             ("wobbly", "U2", (WOBBLY,), "Weak or wobbly", "See a vet today.", [OPT]),
             ("wound", "U2", (WOUND,), "Wound", "See a vet today. Go now if it bleeds, or an animal bit your guinea pig.", [OPT]),
             ("bulge", "U2", (BULGE,), "Slowly bulging eye", "See a vet today: a bulging eye needs checking quickly. Go now if it is sudden or follows an injury.", [OPT, REV]),
             ("diarrhea", "U2", (RUNS,), "Diarrhea", "See a vet today: diarrhea can make a small pet very ill within a day. Tell the vet about any antibiotic given in the last 2 weeks. Go now if your guinea pig is weak, cold or not eating.", ["GP01", "GP05", OPT]),
             ("cough", "U2", (COUGH,), "Coughing or breathing sounds", "See a vet today. Go now if breathing looks hard.", ["GP06", OPT]),
             ("quiet", "U2", (WEAK, HUNCH), "Unusually quiet, tired or hunched", "See a vet today. Guinea pigs hide illness until they are very sick.", ["GP01", OPT]),
             ("strain_poop", "U2", (NOPOOP,), "Straining to poop", "See a vet today. Go now if there are no droppings, the belly is swollen, or your guinea pig refuses food.", [OPT]),
             ("black_poop", "U2", (BLACK,), "Black, tarry or bloody poop", "See a vet today.", [OPT, REV]),
             ("retch", "U2", (RETCH,), "Retching or dropping chewed food", "See a vet today. Guinea pigs can't normally vomit, so food coming back out needs a check.", [OPT]),
             ("head_tilt", "U2", (TILT,), "Head tilt", "See a vet today.", ["GP01", REV]),
             ("vulva", "U2", (VULVA,), "Blood or discharge from the vulva", "See a vet today.", ["GP06"])])
    sk = a.get("skin") or []
    m = f.pick(FOOT) + (["Feet: red or sore"] if "Red or sore feet" in sk else [])
    if m:
        f.add("foot", "U2", "Swollen, sore or red feet (bumblefoot)", "See a vet today. Foot sores go deep and need treatment, not just softer bedding.", m, ["GP05", "GP06", OPT])
    if bc == "Very thin":
        f.add("very_thin", "U2", "Very thin", "See a vet today to check teeth, lungs and kidneys.", ["Body condition: very thin"], ["GP06", "GP19"])
    f.table([("thirst", "U3", (THIRST,), "Drinking more", SOON, [OPT]), ("pee_more", "U3", (PEEMORE,), "Peeing more", SOON, [OPT])])
    thin = f.pick(THIN) + (["Body condition: thin"] if bc == "Thin" else [])
    if thin:
        f.add("weight_loss", "U3", "Losing weight or thin", "Book a vet visit soon. Dental disease is a common cause. See a vet today if your guinea pig stops eating or drinking.", thin, ["GP06", OPT])
    m = f.pick(LUMP) + (["Skin: a lump"] if "A lump" in sk else [])
    if m:
        f.add("lump", "U3", "A lump", "Book a vet visit soon. Lumps near the nipples are often cancer, in males too.", m, ["GP06", OPT])
    if "Wet or dirty bottom" in sk:
        f.add("messy", "U2", "Wet or dirty bottom", "See a vet today, and clean the area every day. In warm weather it attracts flies.", ["Skin: wet or dirty bottom"], [REV])
    m = f.pick(ITCHBAD) + [f"Skin: {x.lower()}" for x in sk if x in ("Hair loss", "Itching", "Fleas or parasites")]
    if m:
        extra = " In a female, hair loss on both sides can come from ovarian cysts." if a.get("sex") == "Female" and age >= 12 else ""
        f.add("skin", "U3", "Itching or hair loss", "Book a vet visit soon: mites are very itchy, and ringworm spreads to people, so wash your hands." + extra, m, ["GP03", "GP06", OPT] + (["GP05"] if extra else []))
    m = f.pick(ITCH) + (["Skin: flaky skin"] if "Flaky skin" in sk else [])
    if m:
        f.add("skin_mild", "U4", "Mild itching, flakes or hair loss", "Mention at the next checkup. Book sooner if it's new, spreading, or keeping your guinea pig awake.", m, [OPT])
    c = a.get("vitamin_c") or []
    if c and not {"Bell pepper or other vitamin C vegetables every day", "Vitamin C by mouth (tablet or liquid)"} & set(c):
        f.add("vitamin_c", "U3", "No reliable vitamin C", "Start vitamin C vegetables today, and book a vet visit soon if you see a rough coat, stiffness or weight loss.", ["Vitamin C: " + ", ".join(x.lower() for x in c)], ["GP02", "GP04"])
    if a.get("company") == "Males and females, not neutered" and not preg:
        f.add("mixed", "U3", "Males and females together", "Separate them today and book a vet visit soon: she may already be pregnant, and a first litter after 6 months is dangerous." if a.get("sex") == "Female" else "Separate them today: females can get pregnant from about 6 weeks old, and birth is risky for them.", ["Company: males and females, not neutered"], ["GP05", "GP11"])
    if bc in ("Overweight", "Obese") and not preg:
        f.add("overweight", "U4", "Overweight", "Mention at the next checkup and ask for a target weight.", ["Body condition: " + bc.lower()], ["GP06", "GP19"])
    if core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12:
        f.add("exam", "U4", "Check-up overdue", "Book a yearly check-up that includes the back teeth.", ["Last check-up: " + a["last_vet_visit"].lower()], ["GP01", "GP03"])
    if a.get("bedding") == "Pine or cedar":
        f.add("bedding", "U5", "Unsafe bedding", "Tip: change to paper bedding. Pine and cedar give off oils that irritate the lungs.", ["Bedding: pine or cedar"], ["GP04"])
    if a.get("room_temp") == "Gets hotter":
        f.add("hot_room", "U5", "Room gets too warm", "Tip: move the cage somewhere cooler. Above about 85°F guinea pigs can get heatstroke.", ["Room: gets hotter than 75°F"], ["GP08", "GP09", REV])
    return f.done()


def gaps(a):
    return core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("cage_length", "Cage size (needed to check the space)"), ("weighing", "How often you weigh your guinea pig"),
                                ("company", "Company (needed for the behavior score)"), ("foot_check", "How often you check the feet (needed for the hygiene score)")])
