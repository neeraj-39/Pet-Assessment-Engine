"""Urgency signs and findings for gerbils. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

Logic document: Clinical Review Small Mammals 2 v1.0, section 2. GB16 = Dr. Anil's small mammals list v2 (it covers hamsters, not gerbils), GB17 = Spencera proposal.
"""
from ..dog import urgency as dog
from ..shared import pocket, small  # noqa: F401
from ..shared.pocket import ans

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats gerbils. Not every emergency clinic does. If none is open, go to the nearest emergency clinic and ask them to phone one.",
    "Use a small closed carrier with some of the nest bedding, away from heat, cold and noise. Never carry a gerbil by the tail.",
    "Don't give any medicine you have at home. Some antibiotics can kill gerbils.",
]
# (id, signs the owner can tick, sign in the report, what to do, tip for the way, sources)
U1 = [
    ("air_u1", ("Breathing fast, hard or noisy",), "Breathing fast, hard or noisy", "Go to a vet now.", "Keep the gerbil upright, handle it as little as you can, and don't cover the nose or the air holes.", ["GB02", "GB16"]),
    ("down_u1", ("Collapsed or can't stand",), "Collapsed or can't stand", "Go to a vet now.", "Keep it dark and quiet on the way. If it feels cold, keep it warm. If it feels hot, keep it cool.", ["GB16"]),
    ("toxic_u1", ("Ate something harmful",), "Ate something harmful", "Go to a vet now.", "Don't wait for signs. Take the plant, food or packaging, or a photo of it, with you.", ["GB01", "GB08", "GB16"]),
    ("pee_u1", ("Not peeing at all",), "Not peeing at all", "Go to a vet now: a pet that can't pee can become dangerously ill within hours.", None, ["GB16"]),
    ("heat_u1", ("Overheated: panting, limp or stretched out",), "Overheated: panting, limp or stretched out", "Go to a vet now.", "Move the gerbil somewhere cool and shaded, and offer water.", ["GB16"]),
    ("pink_u1", ("Something pink sticking out of the bottom",), "Something pink sticking out of the bottom", "Go to a vet now.", "Keep the tissue clean and moist, and don't push it back in.", ["GB16"]),
    ("eye_u1", ("Eye suddenly bulging out, or bulging after an injury",), "Eye suddenly bulging out, or bulging after an injury", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", ["GB01", "GB16"]),
    ("choke_u1", ("Choking or gagging",), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["GB16"]),
    ("fall_u1", ("Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten",), "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Go to a vet now, even if your gerbil seems fine: injuries can be hidden.", "Lift it with the whole body supported.", ["GB01", "GB16"]),
    ("bleed_u1", ("Bleeding",), "Bleeding", "Go to a vet now.", "A gerbil is small and can't lose much blood. Press gently with a clean cloth.", ["GB16"]),
    ("smoke_u1", ("Breathed smoke or fumes",), "Breathed smoke or fumes", "Go to a vet now, even if it looks fine.", "Get it into fresh air first.", ["GB16"]),
    ("nosebleed_u1", ("Blood from the nose or mouth (bright red, not red-brown stains)",), "Blood from the nose or mouth (bright red, not red-brown stains)", "Go to a vet now.", "A red-brown stain around the nose is not blood.", ["GB01", "GB16"]),
    ("flystrike_u1", ("Maggots or flies on the skin",), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", None, ["GB16"]),
    ("birth_u1", ("Trouble giving birth",), "Trouble giving birth", "Go to a vet now: straining with no pup, heavy bleeding or going limp.", None, ["GB16"]),
    ("fit_u1", ("Seizure that lasts more than 5 minutes, or comes back the same day",), "Seizure that lasts more than 5 minutes, or comes back the same day", "Go to a vet now.", "Keep it dark and quiet, and don't hold your gerbil down.", ["GB01", "GB16", "GB17"]),
]
# (id, band, signs the owner can tick, finding in the report, what to do, sources). No signs: raised by another answer, see WHEN
ROWS = [
    ("fasting", "U2", ("Not eating",), "Not eating", "See a vet today. Go now if your gerbil is also weak or cold.", ["GB02", "GB16"]),
    ("nodrop", "U2", ("No droppings",), "No droppings", "See a vet today. Take the last droppings, or a photo of them.", ["GB16"]),
    ("runs", "U2", ("Diarrhea, or a wet or dirty bottom",), "Diarrhea, or a wet or dirty bottom", "See a vet today. Go now if your gerbil is weak, cold or not drinking.", ["GB01", "GB02", "GB16"]),
    ("belly", "U2", ("Swollen or tight belly",), "Swollen or tight belly", "See a vet today. Don't press on the belly.", ["GB01", "GB11", "GB16"]),
    ("black", "U2", ("Black, tarry or bloody poop",), "Black, tarry or bloody poop", "See a vet today. Take a photo or a fresh sample with you.", ["GB16"]),
    ("wound", "U2", ("Wound",), "Wound", "See a vet today. Go now if it bleeds, or an animal bit it.", ["GB08", "GB16"]),
    ("teeth", "U2", ("Drooling, trouble chewing or overgrown teeth",), "Drooling, trouble chewing or overgrown teeth", "See a vet today. Never clip teeth at home.", ["GB02", "GB08", "GB16"]),
    ("jaw", "U2", ("Swollen jaw or face",), "Swollen jaw or face", "See a vet today.", ["GB16"]),
    ("short_fit", "U2", ("Short seizure (fit) that stops in a few minutes, with full recovery",), "Short seizure (fit) that stops in a few minutes, with full recovery", "See a vet today for a first seizure. Keep the cage dark and quiet, and don't handle your gerbil. Go now if it lasts longer than 5 minutes, or comes back the same day.", ["GB01", "GB07", "GB08", "GB17"]),
    ("tail", "U2", ("Skin missing from the tail (tail slip)",), "Skin missing from the tail (tail slip)", "See a vet today. Don't pull or bandage the tail.", ["GB01", "GB08", "GB17"]),
    ("retch", "U2", ("Retching or dropping chewed food",), "Retching or dropping chewed food", "See a vet today. Go now if it is choking or breathing hard.", ["GB16"]),
    ("eye", "U2", ("Sore, red or squinting eye, or a slow bulge",), "Sore, red or squinting eye, or a slow bulge", "See a vet today.", ["GB01", "GB02", "GB16"]),
    ("tilt", "U2", ("Head tilt",), "Head tilt", "See a vet today. In gerbils over 2 years it is often a growth in the inner ear.", ["GB01", "GB07", "GB16"]),
    ("legs", "U2", ("Dragging the back legs",), "Dragging the back legs", "See a vet today. Keep it still, with no wheel, until then.", ["GB11", "GB16"]),
    ("wobbly", "U2", ("Weak or wobbly, or staring spells",), "Weak or wobbly, or staring spells", "See a vet today.", ["GB11", "GB16"]),
    ("quiet", "U2", ("Unusually quiet, hunched or grinding teeth",), "Unusually quiet, hunched or grinding teeth", "See a vet today. It can be pain or illness.", ["GB02", "GB16"]),
    ("strain_pee", "U2", ("Straining to pee, or blood in the pee",), "Straining to pee, or blood in the pee", "See a vet today. Go now if no pee comes out.", ["GB16"]),
    ("cough", "U2", ("Coughing",), "Coughing", "See a vet today. Go now if breathing looks hard.", ["GB16"]),
    ("very_thin", "U2", (), "Very thin", "See a vet today.", ["GB02", "GB16"]),
    ("overdue", "U2", ("Pregnant for more than 26 days, and not nursing a litter",), "Pregnant for more than 26 days, and not nursing a litter", "See a vet today. Go now if she strains, bleeds or goes limp. Pregnancy can last longer while she nurses.", ["GB04", "GB07", "GB16"]),
    ("less", "U3", ("Eating less",), "Eating less", "Book a vet visit soon. See a vet today if your gerbil stops eating.", ["GB02", "GB16"]),
    ("weight", "U3", ("Losing weight",), "Losing weight", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["GB02", "GB16"]),
    ("thirst", "U3", ("Drinking or peeing more",), "Drinking or peeing more", "Book a vet visit soon: it can be kidney disease. See a vet today if it gets worse, or your pet stops eating or drinking.", ["GB01", "GB11", "GB16"]),
    ("lump", "U3", ("A lump",), "A lump", "Book a vet visit soon. A smooth, oval, orange-tan patch on the belly is the normal scent gland, but a sore or growing one needs a vet.", ["GB01", "GB05", "GB11", "GB16"]),
    ("limp", "U3", ("Limping, or sore feet",), "Limping, or sore feet", "Book a vet visit soon. Take out the wheel until then. See a vet today if it gets worse, or your pet stops eating or drinking.", ["GB01", "GB16"]),
    ("strain_poop", "U3", ("Straining to poop",), "Straining to poop", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["GB16"]),
    ("nose", "U3", ("Sneezing or runny nose",), "Sneezing or runny nose", "Book a vet visit soon. See a vet today if it gets worse, or your gerbil stops eating or drinking.", ["GB02", "GB16"]),
    ("sore_nose", "U3", ("Sore, red or bald nose or face",), "Sore, red or bald nose or face", "Book a vet visit soon. Damp air, stress, or rubbing on bars or metal feeders can cause it.", ["GB01", "GB07", "GB17"]),
    ("fights", "U3", (), "Gerbils that fight", "Separate them today, and book a vet visit soon if you find any bite or scab.", ["GB01", "GB03", "GB16"]),
    ("mites", "U4", ("Ear or fur mites, or itchy ears",), "Ear or fur mites, or itchy ears", "Mention at the next checkup. Book sooner if it is new or spreading. Don't put anything in the ear first. See a vet today if the head tilts.", ["GB01", "GB08", "GB16"]),
    ("skin", "U4", ("Itching or hair loss",), "Itching or hair loss", "Mention at the next checkup. Book sooner if it is new, spreading, or keeping your pet awake.", ["GB01", "GB08", "GB16"]),
    ("overweight", "U4", (), "Overweight", "Mention at the next checkup and ask for a target weight in grams.", ["GB09", "GB16"]),
    ("exam", "U4", (), "Check-up overdue", "Book a yearly check-up with a vet who sees gerbils.", ["GB08", "GB09", "GB10", "GB16"]),
    ("pregnant", "U4", (), "Pregnant, or might be", "Mention at the next checkup. Keep the cage quiet, and give extra nesting material.", ["GB04", "GB16"]),
    ("wire", "U5", (), "Wire wheel or mesh floor", "Tip: change to a solid wheel and floor. Feet and tails get caught in wire.", ["GB01", "GB03"]),
    ("bedding", "U5", (), "Unsafe bedding", "Tip: change to paper bedding. No cedar or untreated pine.", ["GB03", "GB08"]),
    ("room", "U5", (), "Air too damp, or room too hot or cold", "Tip: keep the room at 60-70°F and under 50% humidity. A cheap humidity meter helps.", ["GB01", "GB03", "GB07"]),
]
FEMALE_ONLY = ("Trouble giving birth", "Pregnant for more than 26 days, and not nursing a litter")
SIGNS = pocket.signs(U1, ROWS, {}, ("chocolate", "onion", "garlic", "raw beans", "raw potato", "apple seeds", "avocado", "rat poison", "antifreeze", "pills"), lambda s, a: s not in FEMALE_ONLY or a.get("sex") != "Male")
WHEN = dict(pocket.WHEN, **{
    "wire": lambda a, p: ans(a, "Wheel", "wheel", "Slatted, wire or mesh") + ans(a, "Floor", "floor", "Wire or mesh"),
    "bedding": lambda a, p: ans(a, "Bedding", "bedding", "Pine or cedar"),
    "room": lambda a, p: ans(a, "Humidity", "humidity", "50% or more") + ans(a, "Room", "room_temp", "Gets hotter", "Gets colder"),
})


def more_u1(a):
    return []


def gaps(a):
    return pocket.core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("tank_gallons", "Tank size (needed to check the space)"), ("humidity", "Humidity in the room"), ("weighing", "How often you weigh your gerbil"),
                                       ("company", "Whether your gerbil lives alone (needed for the behavior score)"), ("spot_clean", "How often you clean (needed for the hygiene score)")])


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    return pocket.findings(a, p, SIGNS, ROWS, WHEN, BANDS, more_u1(a))
