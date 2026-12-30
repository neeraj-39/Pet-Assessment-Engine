"""Urgency signs and findings for rabbits. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

The signs and levels marked RB14 were decided by Dr. Anil Chougule in his options review (21 November 2026), and those marked RB17 in his review of Small Mammals v1.0 (29 December 2026).
"""
from ..dog import urgency as dog
from ..shared import core, small

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats rabbits. Not every emergency clinic does.",
    "Put {name} in a carrier with a towel and some hay, and keep it dark and quiet.",
    "Don't give any medicine you have at home. Some common antibiotics and flea products can kill a rabbit.",
]
OPT = "RB14"             # Dr. Anil's options review: his signs and levels
REV = "RB17"             # his review of Small Mammals v1.0
GUT, NODROP, AIR, DOWN, FIT, TOXIC, PEE, HEAT = ("Not eating hay or usual food", "Not passing droppings (poop), or passing fewer or smaller droppings than usual", "Breathing fast, hard or noisy, or with an open mouth", "Collapsed or can't stand", "Seizure, shaking uncontrollably, or rolling over and over",
                                                 "Ate something harmful", "Not peeing at all, or trying to pee with little or nothing coming out", "Overheated, breathing rapidly, very weak, or collapsed")
BELLY, LEGS, FLY, FALL, CHOKE, PINK, EYEOUT, TILT, BLEED = ("Belly looks swollen or unusually large", "Dragging the back legs", "Maggots or fly eggs on the skin or fur", "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Choking or gagging", "Something pink sticking out of the bottom",
                                                            "Eye suddenly bulging out, or bulging after an injury", "Holding the head tilted to one side", "Heavy bleeding")
NOSEBLEED, BIRTH = "Blood from the nose or mouth", "Trouble giving birth: straining with no kit, or heavy bleeding"
STRAIN, WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, SNOT, WEAK, REDPEE = ("Straining to pee, but pee comes out", "Weak or wobbly, stumbling or losing balance", "Wound, or light bleeding that has stopped", "Eye that has slowly started to bulge", "Red or squinting eye", "Diarrhea", "Coughing", "Sneezing or runny nose", "Unusually quiet, tired or less active", "Pink, red or bloody pee")
NOPOOP, BLACK, STARE, DROOL, RETCH = "Trying to poop but little or nothing comes out", "Black, tarry or bloody poop", "Staring spells or pawing at the mouth", "Overgrown teeth, drooling, or grinding teeth in pain", "Retching, or dropping chewed food from the mouth"
LESS, HUNCH, VULVA = "Eating a little less", "Sitting hunched", "Blood or discharge from the vulva"
LIMP, THIN, THIRST, PEEMORE, LUMP, ITCHBAD, HEEL, MESSY = "Limping or difficulty walking", "Losing weight", "Drinking more", "Peeing more", "A lump", "Severe itching, or wounds or sores that are spreading", "Sore heels", "Soft droppings stuck to the bottom"
ITCH, MITES = "Itching, scratching or losing fur", "Ear mites or fur mites, or shaking the head and scratching the ears"
EAR_TILT = "Head tilt or balance problems"
FEMALE = (BIRTH, VULVA)

SIGNS = core.Signs(
    [("gut_u1", (GUT,), "Not eating", "Go to a vet now: for rabbits this is an emergency. When the gut stops, a rabbit can die within a day or two.", "Don't force food into {name} unless a vet tells you to: a blocked or bloated gut can burst.", ["RB04", "RB06", "RB07", OPT]),
     ("nodrop_u1", (NODROP,), "No droppings, or fewer than usual", "Go to a vet now: for rabbits this is an emergency. The gut may be slowing down or have stopped.", "Take a few of the last droppings, or a photo of them, with you.", ["RB04", "RB06", OPT, REV]),
     ("air_u1", (AIR,), "Trouble breathing", "Go to a vet now. Rabbits breathe through the nose, so an open mouth means serious trouble.", "Keep {name} upright and don't cover the nose.", ["RB04", OPT]),
     ("down_u1", (DOWN,), "Collapsed or can't stand", "Go to a vet now. A body temperature under 100.4°F is dangerous in a rabbit.", "Wrap {name} in a towel. A warm, not hot, bottle beside {him} helps.", ["RB01", "RB04", OPT]),
     ("fit_u1", (FIT,), "Seizure or rolling", "Go to a vet now.", "Pad the carrier with rolled towels so {name} can't hurt {him}self. Don't restrain {him} tightly or put anything in the mouth. Keep the surroundings quiet.", ["RB04", "RB13", OPT, REV]),
     ("toxic_u1", (TOXIC,), "Ate something harmful", "Go to a vet now. Rabbits can't vomit, so don't wait for signs.", "Take the plant, food or packaging, or a photo of it, with you.", ["RB02", OPT]),
     ("pee_u1", (PEE,), "Can't pee", "Go to a vet now: a pet that can't pee can become dangerously ill within hours.", None, ["RB02", "RB13", OPT]),
     ("strain_pee_u1", (STRAIN,), "Straining to pee", "Go to a vet now. Straining to pee and straining to poop are easy to confuse, and both can mean a blockage.", None, [REV]),
     ("strain_u1", (NOPOOP,), "Straining to poop", "Go to a vet now. The gut may be blocked.", "Don't massage the belly, give laxatives or force-feed {name}.", [REV]),
     ("heat_u1", (HEAT,), "Overheated", "Go to a vet now. Rabbits can't sweat or pant well enough to cool down.", "Move {name} somewhere cool and shaded, and wipe the ears with cool, not icy, water.", ["RB03", "RB05", OPT]),
     ("belly_u1", (BELLY,), "Swollen belly", "Go to a vet now: a swollen or tight belly can be life-threatening. It can mean a blockage.", "Don't give food or gas drops first.", ["RB06", "RB13", OPT]),
     ("spine_u1", (LEGS,), "Dragging the back legs", "Go to a vet now. A kick or a fall can break a rabbit's back.", "Lift {name} on a flat, firm surface, such as a board with a towel. Move {him} as little as you can.", ["RB03", OPT]),
     ("flystrike_u1", (FLY,), "Flystrike", "Go to a vet now, day or night. Maggots move into the flesh, and a rabbit can go into shock within 24 hours.", "Pick off any maggots you can see by hand or with tweezers if it doesn't delay you. Keep {name} dry: wet fur lets more eggs hatch.", ["RB10", OPT]),
     ("fall_u1", (FALL,), "Accident or animal attack", "Go to a vet now, even if your rabbit seems fine: injuries can be hidden.", "Lift {name} with the back legs supported, and keep {him} still.", ["RB03", "RB13", OPT]),
     ("choke_u1", (CHOKE,), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["RB13", OPT]),
     ("pink_u1", (PINK,), "Tissue out of the bottom", "Go to a vet now.", "Keep the tissue clean and moist, and don't push it back in.", [OPT]),
     ("eye_u1", (EYEOUT,), "Eye suddenly bulging", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", [OPT]),
     ("tilt_u1", (TILT,), "Head tilt", "Go to a vet now.", "Pad the carrier with rolled towels so {name} can't roll.", ["RB04", OPT]),
     ("hurt_u1", (BLEED,), "Heavy bleeding", "Go to a vet now. Shock can follow.", "Press gently on the bleeding with a clean cloth. If blood soaks through, add another layer without removing the first.", ["RB13", OPT, REV]),
     ("bleed_u1", (NOSEBLEED,), "Blood from the nose or mouth", "Go to a vet now and call ahead: this can be rabbit hemorrhagic disease (RHDV2), which spreads very easily.", "Keep {name} away from other rabbits, and wash your hands, shoes and clothes.", ["RB11", REV]),
     ("birth_u1", (BIRTH,), "Trouble giving birth", "Go to a vet now. A normal birth is usually over in about 30 minutes.", "Bring any kits along, warm and dry, in a small box.", ["RB09", REV])],
    [WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, SNOT, WEAK, REDPEE, BLACK, STARE, DROOL, RETCH, LESS, HUNCH, VULVA, LIMP, THIN, THIRST, PEEMORE, LUMP, ITCHBAD, HEEL, MESSY, ITCH, MITES],
    [(GUT, ["in stasis", "has stasis", "hasn't eaten since", "hasn't eaten today", "not eaten since", "won't eat anything", "not eating at all", "stopped eating"]), (NODROP, ["no droppings", "no poop", "not pooping", "hasn't pooped"]),
     (AIR, ["can't breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "gasping", "open mouth breathing", "mouth breathing", "not breathing"]),
     (FLY, ["[maggots]", "[maggot]", "[flystrike]", "fly eggs"]), (HEAT, ["heat stroke", "[heatstroke]", "[overheated]"]),
     (LEGS, ["dragging his back legs", "dragging her back legs", "can't move his back legs", "can't move her back legs", "back legs don't work", "[paralyzed]", "broken back"]),
     (DOWN, ["[collapsed]", "gone limp", "went limp", "is limp", "[unconscious]", "[unresponsive]", "can't stand", "not moving"]), (FIT, ["[seizure]", "[seizures]", "keeps rolling", "[convulsions]"]),
     (FALL, ["bitten by a dog", "bitten by a cat", "attacked by", "was dropped", "got stepped on", "was stepped on"]), (BLEED, ["bleeding heavily", "won't stop bleeding"]), (CHOKE, ["is choking", "[choking]", "keeps gagging"]), (TILT, ["head is tilted", "tilting his head", "tilting her head"]),
     (BELLY, ["swollen belly", "bloated belly", "[bloated]", "[bloat]", "tight belly"]),
     (PEE, ["can't pee", "straining to pee", "not peeing"]), (NOPOOP, ["straining to poop"]), (NOSEBLEED, ["bleeding from the nose", "blood from the nose", "nose is bleeding", "[nosebleed]"]), (TOXIC, ["[poison]", "[poisoned]", "rat bait"]),
     (RUNS, ["watery diarrhea", "has diarrhea"]), (BIRTH, ["kit is stuck", "baby is stuck", "can't give birth"])],
    ("chocolate", "lily of the valley", "azalea", "rhubarb", "aloe", "philodendron", "avocado", "rat poison", "antifreeze", "pills", "onions"),
    lambda s, a: s not in FEMALE or a.get("sex") != "Male")
SOON = "Book a vet visit soon. See a vet today if it gets worse, or your rabbit stops eating or drinking."


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked, typed or combined. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    f = core.Findings(SIGNS, a, BANDS)
    age, preg, bc = p.get("age_months", 24), p.get("expecting"), a.get("body_condition")
    f.emergencies()
    if EAR_TILT in (a.get("ears") or []) and not f.pick(TILT):
        f.add("tilt_u1", "U1", "Head tilt", "Go to a vet now.", ["Ears: head tilt or balance problems"], ["RB04", OPT])
    if a.get("droppings") in ("None in 12 hours", "Fewer or smaller") and not f.pick(NODROP):
        f.add("nodrop_u1", "U1", "No droppings, or fewer than usual", "Go to a vet now: for rabbits this is an emergency.", ["Droppings: " + a["droppings"].lower()], ["RB04", OPT, REV])
    if preg == "pregnant" and f.pick(LESS, WEAK):
        f.add("toxemia_u1", "U1", "Pregnant and eating less or weak", "Go to a vet now. Pregnant rabbits that stop eating can get pregnancy toxemia, which kills quickly.", f.pick(LESS, WEAK), ["RB09", REV])
    if preg == "pregnant":
        f.add("pregnant", "U3", "Pregnant, or might be", "Book a vet visit soon to confirm it and plan the birth.", ["Breeding status: pregnant or might be"], ["RB05", "RB13"])
    less = f.pick(LESS) + (["Appetite: eating less"] if a.get("appetite") == "Eating less" else [])
    if less:
        f.add("eating_less", "U2", "Eating less", "See a vet today: this is often how gut stasis starts. If your rabbit stops eating, or passes fewer or smaller droppings, go now.", less, ["RB06", "RB07", REV])
    red = "See a vet today. Some foods color the pee orange, but blood in the pee, or from the womb in an unspayed female, needs a check." if a.get("sex") == "Female" else "See a vet today. Some foods color the pee orange, but blood needs a check."
    f.table([("wobbly", "U2", (WOBBLY,), "Weak or wobbly", "See a vet today. Keep your rabbit in a small, padded space.", ["RB04", OPT]),
             ("bulge", "U2", (BULGE,), "Slowly bulging eye", "See a vet today: a bulging eye needs checking quickly. Go now if it is sudden or follows an injury.", [OPT, "RB13"]),
             ("diarrhea", "U2", (RUNS,), "Diarrhea", "See a vet today: diarrhea can make a small pet very ill within a day. Go now if your rabbit is weak, cold or not eating.", ["RB04", OPT]),
             ("cough", "U2", (COUGH,), "Coughing", "See a vet today: coughing is unusual in rabbits. Go now if breathing looks hard.", [OPT]),
             ("quiet", "U2", (WEAK,), "Unusually quiet or tired", "See a vet today. Go now if your rabbit is very weak, or isn't eating or passing droppings.", ["RB04", OPT]),
             ("red_pee", "U2", (REDPEE,), "Pink, red or bloody pee", red, ["RB04", "RB05", OPT]),
             ("black_poop", "U2", (BLACK,), "Black, tarry or bloody poop", "See a vet today.", [OPT]),
             ("stare", "U2", (STARE,), "Staring spells or pawing at the mouth", "See a vet today.", [OPT]),
             ("retch", "U2", (RETCH,), "Retching or dropping chewed food", "See a vet today. Rabbits can't normally vomit, so food coming back out needs a check.", [OPT]),
             ("pain", "U2", (HUNCH,), "Sitting hunched", "See a vet today. This is a sign of pain.", ["RB04"])])
    m = f.pick(WOUND) + (["Nails: broken or bleeding"] if a.get("nails") == "Broken or bleeding" else [])
    if m:
        f.add("wound", "U2", "Wound, or a broken nail" if len(m) == 1 and m[0].startswith("Nails") else "Wound", "See a vet today. Go now if it bleeds heavily, or an animal bit your rabbit.", m, [OPT] + ([REV] if a.get("nails") == "Broken or bleeding" else []))
    ey = a.get("eyes") or []
    m = f.pick(EYE) + [f"Eyes: {x.lower()}" for x in ey if x in small.SORE_EYES]
    if m:
        f.add("eye", "U2", "Sore eye", "See a vet today. A bad tooth root can also push on the eye.", m, ["RB04", "RB13", OPT])
    te = a.get("teeth") or ""
    drool = f.pick(DROOL) + ([f"Teeth and mouth: {te.lower()}"] if te not in ("", "Normal", "Not sure") else []) + (["Appetite: picky, drops food"] if (a.get("appetite") or "").startswith("Picky") else [])
    if drool:
        f.add("teeth", "U2", "Drooling, dropping food, or overgrown or broken teeth", "See a vet today: this usually means painful teeth, and rabbits with sore teeth stop eating.", drool, ["RB04", "RB06", OPT, REV])
    snot = f.pick(SNOT) + [f"Eyes: {x.lower()}" for x in ey if x in small.RUNNY_EYES]
    if snot:
        f.add("snuffles", "U2", "Runny nose, sneezing or runny eyes", "See a vet today: breathing infections get harder to treat the longer they go. Go now if breathing looks hard.", snot, ["RB04", OPT])
    if f.pick(VULVA):
        f.add("vulva", "U2", "Blood or discharge from the vulva", "See a vet today. In an unspayed female it is a common sign of womb disease, including cancer.", f.pick(VULVA), ["RB05", "RB08"])
    if bc == "Very thin":
        f.add("very_thin", "U2", "Very thin", "See a vet today to check teeth, gut and kidneys.", ["Body condition: very thin"], ["RB04", "RB06", "RB18"])
    f.table([("limp", "U3", (LIMP,), "Limping", SOON, ["RB04", OPT]), ("thirst", "U3", (THIRST,), "Drinking more", SOON, [OPT]), ("pee_more", "U3", (PEEMORE,), "Peeing more", SOON, [OPT]),
             ("itch_bad", "U3", (ITCHBAD,), "Severe itching or spreading sores", "Book a vet visit soon. Never use a dog or cat flea product without asking: fipronil can kill rabbits.", ["RB04", OPT])])
    thin = f.pick(THIN) + (["Body condition: thin"] if bc == "Thin" else [])
    if thin:
        f.add("weight_loss", "U3", "Losing weight or thin", "Book a vet visit soon. Dental disease is a common cause. See a vet today if your rabbit stops eating or drinking.", thin, ["RB04", "RB06", OPT])
    sk = a.get("skin") or []
    for id, b, sign, tag, name, guide, src in (("heels", "U2", HEEL, "Sore or bare heels", "Sore heels", "See a vet today, and add soft, dry bedding now.", ["RB06", REV]),
                                               ("messy", "U2", MESSY, "Wet or dirty bottom", "Wet or dirty bottom", "See a vet today, and clean the area every day. In warm weather it attracts flies.", ["RB10", "RB06", REV]),
                                               ("lump", "U3", LUMP, "A lump", "A lump", "Book a vet visit soon. Lumps in rabbits are often abscesses.", ["RB05", "RB06", OPT])):
        m = f.pick(sign) + ([f"Skin: {tag.lower()}"] if tag in sk and not f.pick(sign) else []) + (["Droppings: soft and stuck"] if id == "messy" and a.get("droppings") == "Soft and stuck to the bottom" else [])
        if m:
            f.add(id, b, name, guide, m, src)
    m = f.pick(MITES) + [f"Ears: {x.lower()}" for x in a.get("ears") or [] if x in ("Bad odor", "Redness or irritation", "Discharge", "Head shaking or scratching")]
    if m:
        f.add("ears", "U4", "Ear mites or fur mites, or itchy ears", "Mention at the next checkup. Book sooner if it's new or spreading. Don't put anything in the ear first.", m, ["RB05", "RB06", OPT])
    m = f.pick(ITCH) + [f"Skin: {x.lower()}" for x in sk if x in ("Hair loss", "Flaky skin", "Itching", "Fleas or parasites")]
    if m:
        f.add("skin", "U4", "Itching or losing fur", "Mention at the next checkup. Book sooner if it's new, spreading, or keeping your rabbit awake. Never use a dog or cat flea product without asking: fipronil can kill rabbits.", m, ["RB04", "RB05", OPT])
    if a.get("vac_rhd") in ("Overdue", "Never given", "Not sure"):
        f.add("vaccine", "U4", "RHDV2 vaccine not confirmed", "Ask your vet to start or update it at the next checkup.", ["RHDV2 vaccine: " + a["vac_rhd"].lower()], ["RB01", "RB11", REV])
    if a.get("sex") == "Female" and a.get("spay_neuter") == "Not Spayed / Neutered" and age >= 12 and not preg:
        f.add("not_spayed", "U4", "Not spayed", "Talk about spaying at the next checkup: womb cancer is common in unspayed females over 3.", ["Spay status: not spayed"], ["RB01", "RB05", REV])
    if bc in ("Overweight", "Obese") and not preg:
        f.add("overweight", "U4", "Overweight", "Mention at the next checkup and ask for a target weight.", ["Body condition: " + bc.lower()], ["RB06", "RB18"])
    if core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12:
        f.add("exam", "U4", "Check-up overdue", "Book a yearly check-up that includes the back teeth.", ["Last check-up: " + a["last_vet_visit"].lower()], ["RB01", "RB06"])
    if a.get("litter_type") in ("Wood shavings", "Clay or clumping litter"):
        f.add("litter", "U5", "Unsafe litter", "Tip: switch to paper or hay. Clay, clumping and wood litters can block the gut if eaten.", ["Litter: " + a["litter_type"].lower()], ["RB03"])
    if "Chews wires or furniture" in (a.get("behaviors") or []):
        f.add("wires", "U5", "Chews wires", "Tip: cover or lift every cord, and offer cardboard, hay and untreated wood.", ["Behavior: chews wires or furniture"], ["RB03"])
    return f.done()


def gaps(a):
    return core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("vac_rhd", "RHDV2 vaccine"), ("last_vet_visit", "Date of the last check-up"), ("spay_neuter", "Spay or neuter status" if a.get("sex") not in ("Female", "Male") else "Spay status" if a["sex"] == "Female" else "Neuter status"),
                                ("droppings", "What the droppings look like"), ("company", "Company (needed for the behavior score)"), ("bottom_check", "How often you check the bottom and feet (needed for the hygiene score)")])
