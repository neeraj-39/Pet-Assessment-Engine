"""Urgency signs and findings for hamsters. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

The signs and levels come from Dr. Anil Chougule's options review of 21 November 2026 (HS11). HS14 is his review of Small Mammals v1.0 (29 December 2026).
"""
from ..dog import urgency as dog
from ..shared import core, small

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
OPT = "HS11"
REV = "HS14"             # his review of Small Mammals v1.0
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats hamsters. Not every emergency clinic does.",
    "Put {name} in a small, closed carrier or box with some of the nest bedding, away from heat, cold and noise.",
    "Don't give any medicine you have at home. Hamsters are easily overdosed, and some antibiotics can kill them.",
]
AIR, DOWN, FIT, TOXIC, PEE, HEAT, PINK, EYEOUT = ("Breathing fast, hard or noisy", "Collapsed or can't stand", "Seizure, shaking uncontrollably, or losing awareness", "Ate something harmful", "Not peeing at all", "Overheated: panting, limp or stretched out", "Something pink sticking out of the bottom",
                                                  "Eye bulging out")
CHOKE, FALL, BLEED, SMOKE, FLY, NODROP = ("Choking or gagging", "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Bleeding", "Breathed smoke or nonstick pan fumes", "Maggots or flies on the skin", "No droppings")
STRAIN, FASTING, WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, WEAK, REDPEE = ("Straining to pee, but pee comes out", "Not eating", "Weak or wobbly, stumbling or losing balance", "Wound that isn't bleeding", "Eye that has slowly started to bulge", "Red or squinting eye", "Diarrhea (wet tail)", "Repeated coughing", "Unusually quiet, tired or less active",
                                                                         "Blood in the pee")
HUNCH, JAW, WETFUR, RETCH, BLACK, BELLY, LEGS = ("Hunched posture or teeth grinding", "Swelling around the jaw or face", "Wet or matted fur around the mouth or bottom", "Retching, or dropping chewed food from the mouth", "Black, tarry or bloody poop", "Belly suddenly swollen, tight or painful", "Dragging the back legs")
BELLYSLOW, TILT, BIRTH = "Belly that has slowly become unusually large", "Head tilt", "Trouble giving birth: straining with no pup, or heavy bleeding"
LESS, NOSE, LIMP, THIN, THIRST, PEEMORE, LUMP, NOPOOP, ITCH = "Eating less than usual", "Sneezing or runny nose", "Limping or difficulty walking", "Losing weight", "Drinking more", "Peeing more", "A lump", "Trying to poop but little or nothing comes out", "Itching or hair loss"

SIGNS = core.Signs(
    [("air_u1", (AIR,), "Trouble breathing", "Go to a vet now, or an emergency clinic.", "Keep {name} upright, and don't cover the nose or the air holes.", ["HS03", OPT]),
     ("down_u1", (DOWN,), "Collapsed or can't stand", "Go to a vet now, or an emergency clinic.", "If the room was cold, warm {him} slowly in your hands or a towel on the way. A very cold hamster can look lifeless.", [OPT, "HS06", "HS12"]),
     ("fit_u1", (FIT,), "Seizure", "Go to a vet now, or an emergency clinic.", "Line the carrier with a soft towel so {name} can't get hurt.", [OPT, "HS12"]),
     ("toxic_u1", (TOXIC,), "Ate something harmful", "Go to a vet now. Hamsters can't vomit, so don't wait for signs.", "Take the plant, food or packaging, or a photo of it, with you.", [OPT, "HS12"]),
     ("pee_u1", (PEE,), "Not peeing", "Go to a vet now: a pet that can't pee at all can become dangerously ill within hours.", None, [OPT]),
     ("heat_u1", (HEAT,), "Overheated", "Go to a vet now.", "Move {name} somewhere cool and shaded, out of the sun.", [OPT]),
     ("pink_u1", (PINK,), "Tissue out of the bottom", "Go to a vet now. In hamsters this often follows diarrhea.", "Keep the tissue clean and moist, and don't push it back in.", ["HS03", OPT]),
     ("eye_u1", (EYEOUT,), "Eye bulging out", "Go to a vet now. Quick care gives the best chance of saving the eye.", "Keep the eye moist. Don't try to push it back.", ["HS03", OPT]),
     ("choke_u1", (CHOKE,), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth, and don't try to empty the cheek pouches.", [OPT, "HS12"]),
     ("fall_u1", (FALL,), "Accident or animal attack", "Go to a vet now, even if your hamster seems fine: injuries can be hidden.", "Lift {name} with the whole body supported, and keep {him} still.", ["HS01", OPT]),
     ("bleed_u1", (BLEED,), "Bleeding", "Go to a vet now. Hamsters are tiny and can't lose much blood.", "Press gently on the bleeding with a clean cloth.", [OPT, "HS12"]),
     ("smoke_u1", (SMOKE,), "Breathed smoke or fumes", "Go to a vet now, even if your hamster looks fine.", "Get {name} into fresh air first.", [OPT, REV]),
     ("flystrike_u1", (FLY,), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", None, [OPT, REV]),
     ("nodrop_u1", (NODROP,), "No droppings", "Go to a vet now. The gut may be blocked.", "Take the last droppings, or a photo of them, with you.", ["HS03", OPT, REV]),
     ("belly_u1", (BELLY,), "Swollen, tight or painful belly", "Go to a vet now: a belly that suddenly swells, or feels tight or painful, can't wait.", "Don't massage the belly or give laxatives.", [REV]),
     ("birth_u1", (BIRTH,), "Trouble giving birth", "Go to a vet now.", "Keep {name} warm, dark and quiet on the way.", [REV, "HS12"])],
    [STRAIN, FASTING, WOBBLY, WOUND, BULGE, EYE, RUNS, COUGH, WEAK, REDPEE, HUNCH, JAW, WETFUR, RETCH, BLACK, BELLYSLOW, LEGS, TILT, NOPOOP, LESS, NOSE, LIMP, THIN, THIRST, PEEMORE, LUMP, ITCH],
    [(AIR, ["can't breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "gasping", "not breathing"]), (DOWN, ["[collapsed]", "gone limp", "went limp", "is limp", "[unconscious]", "[unresponsive]", "can't stand", "not moving", "won't wake up"]),
     (FIT, ["[seizure]", "[seizures]", "[convulsions]"]), (TOXIC, ["[poison]", "[poisoned]", "rat bait"]), (PEE, ["can't pee", "not peeing"]), (HEAT, ["heat stroke", "[heatstroke]", "[overheated]"]), (PINK, ["[prolapse]", "pink sticking out", "pink thing sticking out"]),
     (EYEOUT, ["eye popped out", "eye came out", "eye is bulging", "eye is out"]), (CHOKE, ["is choking", "[choking]", "keeps gagging"]), (FALL, ["bitten by a dog", "bitten by a cat", "attacked by", "was dropped", "got stepped on", "was stepped on", "fell off", "cat got"]),
     (BLEED, ["bleeding heavily", "won't stop bleeding", "is bleeding"]), (SMOKE, ["breathed smoke", "smoke in the room", "teflon fumes"]), (FLY, ["[maggots]", "[maggot]"]), (NODROP, ["no droppings", "no poop", "not pooping", "hasn't pooped"]),
     (BELLY, ["belly is bloated", "bloated belly", "[bloated]", "tight belly"]), (BIRTH, ["pup is stuck", "baby is stuck", "can't give birth"]),
     (RUNS, ["wet tail", "has diarrhea", "watery diarrhea"]), (FASTING, ["hasn't eaten today", "not eating at all", "stopped eating", "won't eat anything", "hasn't eaten since"])],
    ("chocolate", "onion", "garlic", "almond", "raw beans", "raw potato", "apple seeds", "avocado", "rat poison", "antifreeze", "pills"),
    lambda s, a: s != BIRTH or a.get("sex") != "Male")
SOON = "Book a vet visit soon. See a vet today if it gets worse, or your hamster stops eating or drinking."


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    f = core.Findings(SIGNS, a, BANDS)
    bc, preg = a.get("body_condition"), p.get("expecting")
    ey, sk = a.get("eyes") or [], a.get("skin") or []
    f.emergencies()
    f.table([("diarrhea", "U2", (RUNS,), "Diarrhea (wet tail)", "See a vet today: wet tail can kill a hamster in as little as 24 hours. Go now if your hamster is weak, cold or not drinking.", ["HS03", "HS04", OPT]),
             ("not_eating", "U2", (FASTING,), "Not eating", "See a vet today: not eating is serious for this pet.", ["HS02", OPT]),
             ("wobbly", "U2", (WOBBLY,), "Weak or wobbly", "See a vet today.", [OPT]),
             ("quiet", "U2", (WEAK,), "Unusually quiet or tired", "See a vet today. Hamsters sleep by day, so check again in the evening, but don't wait until tomorrow.", ["HS02", OPT]),
             ("hunch", "U2", (HUNCH,), "Hunched, or grinding teeth", "See a vet today. It can mean belly pain, tooth pain or another illness.", ["HS02", OPT]),
             ("jaw", "U2", (JAW,), "Swelling around the jaw or face", "See a vet today. It can be a tooth abscess, a mouth infection or a blocked cheek pouch. A full cheek pouch can look the same, so if you aren't sure, let a vet check.", ["HS06", "HS09", OPT]),
             ("strain_pee", "U2", (STRAIN,), "Straining to pee", "See a vet today. If no pee comes out at all, go to a vet now.", [OPT]),
             ("red_pee", "U2", (REDPEE,), "Blood in the pee", "See a vet today.", [OPT]),
             ("bulge", "U2", (BULGE,), "Slowly bulging eye", "See a vet today. Go now if it gets worse, or your hamster is in distress.", [OPT]),
             ("cough", "U2", (COUGH,), "Repeated coughing", "See a vet today. Go now if breathing looks hard.", ["HS03", OPT]),
             ("retch", "U2", (RETCH,), "Retching or dropping chewed food", "See a vet today. Hamsters can't normally vomit, so food coming back out needs a check.", [OPT]),
             ("black_poop", "U2", (BLACK,), "Black, tarry or bloody poop", "See a vet today.", [OPT]),
             ("belly", "U2", (BELLYSLOW,), "Belly slowly getting larger", "See a vet today. If the belly is suddenly swollen, tight or painful, go to a vet now. Don't massage the belly or give laxatives.", [OPT, REV]),
             ("head_tilt", "U2", (TILT,), "Head tilt", "See a vet today.", [REV]),
             ("strain_poop", "U2", (NOPOOP,), "Straining to poop", "See a vet today. If no droppings come out at all, go to a vet now.", [OPT, REV]),
             ("legs", "U2", (LEGS,), "Dragging the back legs", "See a vet today. Keep your hamster still, with no wheel, until then.", [OPT, REV])])
    m = f.pick(EYE) + [f"Eyes: {x.lower()}" for x in ey if x in small.SORE_EYES + small.RUNNY_EYES]
    if m:
        f.add("eye", "U2", "Sore or runny eye", "See a vet today.", m, ["HS02", "HS03", OPT, REV])
    m = f.pick(WOUND) + (["Nails: broken or bleeding"] if a.get("nails") == "Broken or bleeding" else [])
    if m:
        f.add("wound", "U2", "Wound, or a broken nail" if len(m) == 1 and m[0].startswith("Nails") else "Wound", "See a vet today. Go now if it bleeds, or an animal bit your hamster. Bite wounds often turn into abscesses.", m, ["HS03", OPT] + ([REV] if a.get("nails") == "Broken or bleeding" else []))
    te = a.get("teeth") or ""
    m = f.pick(WETFUR) + ([f"Teeth and mouth: {te.lower()}"] if te not in ("", "Normal", "Not sure") else []) + (["Appetite: picky, drops food"] if (a.get("appetite") or "").startswith("Picky") else []) + (["Skin: wet or dirty bottom"] if "Wet or dirty bottom" in sk else [])
    if m:
        f.add("wet_fur", "U2", "Drooling, or a wet or dirty bottom", "See a vet today. Wet fur around the mouth can be drooling from sore teeth. A wet bottom can mean diarrhea or a bladder problem.", m, ["HS02", OPT])
    if bc == "Very thin":
        f.add("very_thin", "U2", "Very thin", "See a vet today.", ["Body condition: very thin"], ["HS02", "HS12", "HS20"])
    less = f.pick(LESS) + (["Appetite: eating less"] if a.get("appetite") == "Eating less" else [])
    if less:
        f.add("eating_less", "U2", "Eating less", "See a vet today. Eating less can be an early sign of illness.", less, ["HS02", REV])
    f.table([("nose", "U3", (NOSE,), "Sneezing or runny nose", SOON, ["HS02", OPT]), ("limp", "U3", (LIMP,), "Limping", SOON + " Take out the wheel until then.", ["HS03", OPT, "HS12"]),
             ("thirst", "U3", (THIRST,), "Drinking more", "Book a vet visit soon: in older hamsters it can be kidney disease. See a vet today if it gets worse, or your hamster stops eating or drinking.", ["HS03", OPT]), ("pee_more", "U3", (PEEMORE,), "Peeing more", "Book a vet visit soon: a wetter cage can be the first sign of kidney disease. See a vet today if it gets worse, or your hamster stops eating or drinking.", ["HS03", OPT])])
    thin = f.pick(THIN) + (["Body condition: thin"] if bc == "Thin" else [])
    if thin:
        f.add("weight_loss", "U3", "Losing weight or thin", SOON, thin, ["HS02", OPT])
    m = f.pick(LUMP) + (["Skin: a lump"] if "A lump" in sk else [])
    if m:
        f.add("lump", "U3", "A lump", "Book a vet visit soon. Check first that it isn't a full cheek pouch or a scent gland, which is a dark spot on each hip, or on the belly in dwarf hamsters.", m, ["HS03", "HS05", OPT])
    if a.get("company") == "Yes, and they fight":
        f.add("fights", "U3", "Hamsters that fight", "Move them into separate homes today, for good, and book a vet visit soon if you find any bite or scab.", ["Company: they fight"], ["HS01", "HS03", "HS12"])
    if preg == "pregnant":
        f.add("pregnant", "U3", "Pregnant, or might be", "Book a vet visit soon to confirm it and plan the birth. Keep the cage quiet, and give extra nesting material.", ["Breeding status: pregnant or might be"], ["HS08", REV])
    m = f.pick(ITCH) + [f"Skin: {x.lower()}" for x in sk if x in ("Hair loss", "Flaky skin", "Itching", "Fleas or parasites")]
    if m:
        f.add("skin", "U3", "Itching or hair loss", "Book a vet visit soon: mites and ringworm are common causes, and ringworm spreads to people, so wash your hands.", m, ["HS03", OPT, REV])
    if bc in ("Overweight", "Obese") and not preg:
        f.add("overweight", "U4", "Overweight", "Mention at the next checkup and ask for a target weight in grams.", ["Body condition: " + bc.lower()], ["HS05", "HS12", "HS20"])
    if core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12:
        f.add("exam", "U4", "Check-up overdue", "Book a yearly check-up with a vet who sees hamsters.", ["Last check-up: " + a["last_vet_visit"].lower()], ["HS05", "HS07"])
    b = a.get("bedding")
    if b in ("Pine or cedar", "Corncob", "Fluffy cotton-type nesting"):
        f.add("bedding", "U5", "Unsafe bedding", "Tip: change to paper bedding. " + {"Pine or cedar": "Cedar and pine can be poisonous to hamsters.", "Corncob": "Corncob bedding isn't recommended for hamsters.", "Fluffy cotton-type nesting": "Cotton fluff can wrap around toes, and can block the gut or the cheek pouches."}[b], ["Bedding: " + b.lower()], ["HS01", "HS04", "HS13"])
    if a.get("wheel") == "Wire or mesh" or a.get("floor") == "Wire":
        f.add("wire", "U5", "Wire wheel or floor", "Tip: change to a solid wheel and a solid floor. Legs get caught in wire and break.", [x for x, y in (("Wheel: wire or mesh", a.get("wheel") == "Wire or mesh"), ("Floor: wire", a.get("floor") == "Wire")) if y], ["HS01", "HS03"])
    if a.get("room_temp") in ("Gets hotter", "Gets colder"):
        f.add("room", "U5", "Room too warm or too cold", "Tip: a room a little outside 65-79°F isn't automatically unsafe, but a steady room in that range is best. Keep the cage out of the sun and away from drafts and vents.", ["Room: " + a["room_temp"].lower()], ["HS01", REV])
    return f.done()


def gaps(a):
    return core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("cage_length", "Cage size (needed to check the space)"), ("weighing", "How often you weigh your hamster"),
                                ("company", "Whether your hamster lives alone (needed for the behavior score)"), ("spot_clean", "How often you clean (needed for the hygiene score)")])
