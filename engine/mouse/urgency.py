"""Urgency signs and findings for mice. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

Logic document: Clinical Review Small Mammals 2 v1.0, section 2. MS14 = Dr. Anil's small mammals list v2 (it covers hamsters, not mice), MS15 = Spencera proposal.
"""
from ..dog import urgency as dog
from ..shared import pocket, small  # noqa: F401
from ..shared.pocket import ans

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats mice. Not every emergency clinic does. If none is open, go to the nearest emergency clinic and ask them to phone one.",
    "Use a small closed carrier with some of the nest bedding. Keep it warm, dark and quiet, and handle {name} as little as you can.",
    "Don't give any medicine you have at home. Mice are tiny and easily overdosed.",
]
# (id, signs the owner can tick, sign in the report, what to do, tip for the way, sources)
U1 = [
    ("air_u1", ("Breathing fast, hard or noisy",), "Breathing fast, hard or noisy", "Go to a vet now.", "Keep the mouse upright, handle it as little as you can, and don't cover the nose or the air holes.", ["MS01", "MS02", "MS11", "MS14"]),
    ("down_u1", ("Collapsed or can't stand",), "Collapsed or can't stand", "Go to a vet now.", "Keep it dark and quiet on the way. If it feels cold, keep it warm. If it feels hot, keep it cool.", ["MS14"]),
    ("toxic_u1", ("Ate something harmful",), "Ate something harmful", "Go to a vet now.", "Don't wait for signs. Take the plant, food or packaging, or a photo of it, with you.", ["MS07", "MS14"]),
    ("pee_u1", ("Not peeing at all",), "Not peeing at all", "Go to a vet now: a pet that can't pee can become dangerously ill within hours.", None, ["MS14"]),
    ("heat_u1", ("Overheated: panting, limp or stretched out",), "Overheated: panting, limp or stretched out", "Go to a vet now.", "Move the mouse somewhere cool and shaded, and offer water.", ["MS06", "MS14"]),
    ("pink_u1", ("Something pink sticking out of the bottom",), "Something pink sticking out of the bottom", "Go to a vet now.", "Keep the tissue clean and moist, and don't push it back in.", ["MS14"]),
    ("eye_u1", ("Eye suddenly bulging out, or bulging after an injury",), "Eye suddenly bulging out, or bulging after an injury", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", ["MS14"]),
    ("choke_u1", ("Choking or gagging",), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["MS14"]),
    ("fall_u1", ("Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten",), "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Go to a vet now, even if your mouse seems fine: injuries can be hidden.", "Lift it with the whole body supported.", ["MS01", "MS14"]),
    ("bleed_u1", ("Bleeding",), "Bleeding", "Go to a vet now.", "A mouse is small and can't lose much blood. Press gently with a clean cloth.", ["MS14"]),
    ("smoke_u1", ("Breathed smoke or fumes",), "Breathed smoke or fumes", "Go to a vet now, even if it looks fine.", "Get it into fresh air first.", ["MS14"]),
    ("nosebleed_u1", ("Blood from the nose or mouth (bright red, not red-brown stains)",), "Blood from the nose or mouth (bright red, not red-brown stains)", "Go to a vet now.", "Red-brown fluid around the eyes and nose is not blood, but it means your mouse is sick or stressed.", ["MS08", "MS14"]),
    ("flystrike_u1", ("Maggots or flies on the skin",), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", None, ["MS14"]),
    ("birth_u1", ("Trouble giving birth",), "Trouble giving birth", "Go to a vet now: straining with no pup, heavy bleeding or going limp.", None, ["MS14"]),
    ("blue_u1", ("Bluish gums, feet or tail",), "Bluish gums, feet or tail", "Go to a vet now.", "In older mice it can be a clot in the heart.", ["MS01", "MS15"]),
    ("fit_u1", ("Seizure, or losing awareness",), "Seizure, or losing awareness", "Go to a vet now.", "Line the carrier with soft tissue.", ["MS14"]),
]
# (id, band, signs the owner can tick, finding in the report, what to do, sources). No signs: raised by another answer, see WHEN
ROWS = [
    ("fasting", "U2", ("Not eating",), "Not eating", "See a vet today. Go now if your mouse is also weak or cold.", ["MS02", "MS14"]),
    ("nodrop", "U2", ("No droppings",), "No droppings", "See a vet today. Take the last droppings, or a photo of them.", ["MS14"]),
    ("runs", "U2", ("Diarrhea, or a wet or dirty bottom",), "Diarrhea, or a wet or dirty bottom", "See a vet today. Go now if your mouse is weak, cold or not drinking.", ["MS01", "MS02", "MS14"]),
    ("belly", "U2", ("Swollen or tight belly",), "Swollen or tight belly", "See a vet today. Don't press on the belly.", ["MS14"]),
    ("black", "U2", ("Black, tarry or bloody poop",), "Black, tarry or bloody poop", "See a vet today. Take a photo or a fresh sample with you.", ["MS14"]),
    ("wound", "U2", ("Wound",), "Wound", "See a vet today. Go now if it bleeds, or an animal bit it.", ["MS01", "MS02", "MS14"]),
    ("teeth", "U2", ("Drooling, trouble chewing or overgrown teeth",), "Drooling, trouble chewing or overgrown teeth", "See a vet today. Never clip teeth at home.", ["MS02", "MS14"]),
    ("jaw", "U2", ("Swollen jaw or face",), "Swollen jaw or face", "See a vet today.", ["MS01", "MS14"]),
    ("retch", "U2", ("Retching or dropping chewed food",), "Retching or dropping chewed food", "See a vet today. Go now if it is choking or breathing hard.", ["MS14"]),
    ("eye", "U2", ("Sore, red or squinting eye, or a slow bulge",), "Sore, red or squinting eye, or a slow bulge", "See a vet today.", ["MS01", "MS02", "MS14"]),
    ("tilt", "U2", ("Head tilt",), "Head tilt", "See a vet today. Tilting or circling can mean an ear or nerve problem.", ["MS02", "MS14"]),
    ("legs", "U2", ("Dragging the back legs",), "Dragging the back legs", "See a vet today. Keep it still, with no wheel, until then.", ["MS14"]),
    ("wobbly", "U2", ("Weak or wobbly, or staring spells",), "Weak or wobbly, or staring spells", "See a vet today.", ["MS02", "MS14"]),
    ("quiet", "U2", ("Unusually quiet, hunched or grinding teeth",), "Unusually quiet, hunched or grinding teeth", "See a vet today. It can be pain or illness.", ["MS02", "MS14"]),
    ("strain_pee", "U2", ("Straining to pee, or blood in the pee",), "Straining to pee, or blood in the pee", "See a vet today. Go now if no pee comes out.", ["MS14"]),
    ("cough", "U2", ("Coughing",), "Coughing", "See a vet today. Go now if breathing looks hard.", ["MS14"]),
    ("nose", "U2", ("Sneezing, sniffling or a chattering noise",), "Sneezing, sniffling or a chattering noise", "See a vet today. Lung infections are serious in mice. Go now if breathing looks hard.", ["MS01", "MS02", "MS15"]),
    ("ringtail", "U2", ("Tight ring or swelling on the tail (ringtail)",), "Tight ring or swelling on the tail (ringtail)", "See a vet today. Part of the tail can be lost.", ["MS01", "MS15"]),
    ("very_thin", "U2", (), "Very thin", "See a vet today.", ["MS02", "MS14"]),
    ("overdue", "U2", ("Pregnant for more than 21 days",), "Pregnant for more than 21 days", "See a vet today. Go now if she strains, bleeds or goes limp.", ["MS04", "MS14"]),
    ("less", "U3", ("Eating less",), "Eating less", "Book a vet visit soon. See a vet today if your mouse stops eating.", ["MS02", "MS14"]),
    ("weight", "U3", ("Losing weight",), "Losing weight", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["MS02", "MS14"]),
    ("thirst", "U3", ("Drinking or peeing more",), "Drinking or peeing more", "Book a vet visit soon: it can be kidney disease. See a vet today if it gets worse, or your pet stops eating or drinking.", ["MS10", "MS14"]),
    ("lump", "U3", ("A lump",), "A lump", "Book a vet visit within the week. Lumps in mice are often serious, and early removal works best.", ["MS01", "MS06", "MS10", "MS14"]),
    ("limp", "U3", ("Limping, or sore feet",), "Limping, or sore feet", "Book a vet visit soon. Take out the wheel until then. See a vet today if it gets worse, or your pet stops eating or drinking.", ["MS01", "MS02", "MS14"]),
    ("strain_poop", "U3", ("Straining to poop",), "Straining to poop", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["MS14"]),
    ("fights", "U3", (), "Mice that fight", "Separate them today, and see a vet the same day for any bite wound: they are serious in mice.", ["MS01", "MS03", "MS14"]),
    ("mixed_sexes", "U3", (), "Male and female together", "Separate them today, and book a vet visit soon: she may already be pregnant, and can get pregnant again within a day of giving birth.", ["MS04", "MS14"]),
    ("mites", "U4", ("Ear or fur mites, or itchy ears",), "Ear or fur mites, or itchy ears", "Mention at the next checkup. Book sooner if it is new or spreading. Don't put anything in the ear first. See a vet today if the head tilts.", ["MS01", "MS02", "MS14"]),
    ("skin", "U4", ("Itching or hair loss",), "Itching or hair loss", "Mention at the next checkup. Book sooner if it is new, spreading, or keeping your pet awake.", ["MS01", "MS02", "MS14"]),
    ("overweight", "U4", (), "Overweight", "Mention at the next checkup and ask for a target weight in grams.", ["MS14"]),
    ("exam", "U4", (), "Check-up overdue", "Book a yearly check-up with a vet who sees mice.", ["MS07", "MS08", "MS09", "MS14"]),
    ("pregnant", "U4", (), "Pregnant, or might be", "Mention at the next checkup. Keep the cage quiet, and give extra nesting material.", ["MS04", "MS14"]),
    ("wire", "U5", (), "Wire floor or wire wheel", "Tip: change to a solid floor and a smooth wheel.", ["MS03", "MS07"]),
    ("bedding", "U5", (), "Unsafe bedding", "Tip: change to paper bedding. Cedar and pine irritate the lungs.", ["MS03"]),
    ("water", "U5", (), "Water sometimes runs out", "Tip: check the bottle every day. A mouse can die within hours without water in the heat.", ["MS06"]),
]
FEMALE_ONLY = ("Trouble giving birth", "Pregnant for more than 21 days")
SIGNS = pocket.signs(U1, ROWS, {}, ("chocolate", "onion", "garlic", "raw beans", "raw potato", "apple seeds", "avocado", "rat poison", "antifreeze", "pills"), lambda s, a: s not in FEMALE_ONLY or a.get("sex") != "Male")
WHEN = dict(pocket.WHEN, **{
    "tilt": lambda a, p: ans(a, "Behavior", "behaviors", "Runs in circles"),
    "fights": lambda a, p: ans(a, "Behavior", "behaviors", "Fights"),
    "mixed_sexes": lambda a, p: [] if a.get("spay_neuter") == "Spayed / Neutered" else ans(a, "Company", "company", "Yes, males and females together"),
    "bedding": lambda a, p: ans(a, "Bedding", "bedding", "Pine or cedar"),
    "wire": lambda a, p: ans(a, "Wheel", "wheel", "Wire or mesh") + ans(a, "Floor", "floor", "Wire or mesh"),
    "water": lambda a, p: ans(a, "Water", "water", "Sometimes runs out"),
})


def more_u1(a):
    return []


def gaps(a):
    return pocket.core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("cage_length", "Cage size (needed to check the space)"), ("weighing", "How often you weigh your mouse"),
                                       ("company", "Whether your mouse lives alone (needed for the behavior score)"), ("spot_clean", "How often you clean (needed for the hygiene score)")])


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    return pocket.findings(a, p, SIGNS, ROWS, WHEN, BANDS, more_u1(a))
