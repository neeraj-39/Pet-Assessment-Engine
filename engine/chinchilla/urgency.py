"""Urgency signs and findings for chinchillas. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

Logic document: Clinical Review Small Mammals 2 v1.0, section 2. CH14 = Dr. Anil's small mammals list v2 (it covers guinea pigs, not chinchillas), CH15 = Spencera proposal.
"""
from ..dog import urgency as dog
from ..shared import pocket, small  # noqa: F401
from ..shared.pocket import ans

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats chinchillas. Not every emergency clinic does. If none is open, go to the nearest emergency clinic and ask them to phone one.",
    "Use a hard, chew-proof carrier with hay. Keep it cool, dark and quiet. In warm weather, run the air conditioning first.",
    "Don't give any medicine you have at home. Common antibiotics such as amoxicillin and clindamycin can kill chinchillas.",
]
# (id, signs the owner can tick, sign in the report, what to do, tip for the way, sources)
U1 = [
    ("gut_u1", ("Not eating hay or usual food",), "Not eating hay or usual food", "Go to a vet now.", "A gut that slows down can kill. Don't force food into your chinchilla unless a vet tells you to.", ["CH07", "CH08", "CH14"]),
    ("nodrop_u1", ("No droppings, or far fewer than usual",), "No droppings, or far fewer than usual", "Go to a vet now.", "Take the last droppings, or a photo of them.", ["CH01", "CH07", "CH14"]),
    ("heat_u1", ("Overheated: panting, limp, not moving, or hot red ears",), "Overheated: panting, limp, not moving, or hot red ears", "Go to a vet now.", "Move your chinchilla somewhere cool, sponge with tepid, not cold, water, and use a fan. Don't chill it.", ["CH01", "CH08", "CH10", "CH14"]),
    ("bloat_u1", ("Swollen or tight belly (bloat)",), "Swollen or tight belly (bloat)", "Go to a vet now.", "Gas builds up quickly. Don't give food or gas drops first.", ["CH06", "CH08", "CH14"]),
    ("air_u1", ("Breathing fast, hard or with an open mouth",), "Breathing fast, hard or with an open mouth", "Go to a vet now.", "Keep your chinchilla upright and cool.", ["CH01", "CH06", "CH08", "CH14"]),
    ("choke_u1", ("Choking, retching or gagging",), "Choking, retching or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["CH06", "CH14"]),
    ("ring_u1", ("Male: penis swollen or stuck out, or a hair ring and trouble peeing",), "Hair ring or swollen penis", "Go to a vet now.", "Don't pull the hair off yourself.", ["CH06", "CH08", "CH15"]),
    ("pee_u1", ("Not peeing, or straining with little or nothing coming out",), "Not peeing, or straining with little or nothing coming out", "Go to a vet now.", None, ["CH06", "CH14"]),
    ("bite_u1", ("Bitten by any animal, even if you see no wound",), "Bitten by any animal, even if you see no wound", "Go to a vet now.", "Thick fur hides bite wounds.", ["CH08", "CH14"]),
    ("fall_u1", ("Dropped, fell, crushed, a leg caught in wire, or a broken leg",), "Dropped, fell, crushed, a leg caught in wire, or a broken leg", "Go to a vet now.", "Keep it still in a small padded box.", ["CH01", "CH06", "CH14"]),
    ("down_u1", ("Collapsed, can't stand, or dragging the back legs",), "Collapsed, can't stand, or dragging the back legs", "Go to a vet now.", None, ["CH01", "CH14"]),
    ("fit_u1", ("Seizure",), "Seizure", "Go to a vet now.", "Pad the carrier with towels.", ["CH14"]),
    ("bleed_u1", ("Bleeding",), "Bleeding", "Go to a vet now.", "Press gently with a clean cloth.", ["CH14"]),
    ("nosebleed_u1", ("Blood from the nose or mouth",), "Blood from the nose or mouth", "Go to a vet now.", None, ["CH14"]),
    ("toxic_u1", ("Ate something harmful",), "Ate something harmful", "Go to a vet now.", "Take the plant, food or packaging, or a photo of it.", ["CH02", "CH14"]),
    ("smoke_u1", ("Breathed smoke or fumes",), "Breathed smoke or fumes", "Go to a vet now, even if it looks fine.", "Get it into fresh air first.", ["CH14"]),
    ("pink_u1", ("Something pink sticking out of the bottom",), "Something pink sticking out of the bottom", "Go to a vet now.", "Keep the tissue moist, and don't push it back in.", ["CH14"]),
    ("eye_u1", ("Eye suddenly bulging out, or bulging after an injury",), "Eye suddenly bulging out, or bulging after an injury", "Go to a vet now.", "Keep the eye moist.", ["CH14"]),
    ("flystrike_u1", ("Maggots or flies on the skin",), "Maggots or flies on the skin", "Go to a vet now.", None, ["CH14"]),
    ("birth_u1", ("Trouble giving birth, or pregnant and eating less or weak",), "Trouble giving birth, or pregnant and eating less or weak", "Go to a vet now.", None, ["CH14"]),
]
# (id, band, signs the owner can tick, finding in the report, what to do, sources). No signs: raised by another answer, see WHEN
ROWS = [
    ("less", "U2", ("Eating less, or smaller droppings",), "Eating less, or smaller droppings", "See a vet today: this is how a slow gut starts. Go now if your chinchilla stops eating or stops passing droppings.", ["CH01", "CH07", "CH10", "CH14"]),
    ("teeth", "U2", ("Drooling, a wet chin or front feet, pawing at the mouth, or dropping food",), "Drooling, a wet chin or front feet, pawing at the mouth, or dropping food", "See a vet today: these are signs of painful teeth. Go now if your chinchilla stops eating.", ["CH01", "CH06", "CH08", "CH14"]),
    ("jaw", "U2", ("Swollen jaw or face",), "Swollen jaw or face", "See a vet today. It can be a tooth abscess.", ["CH01", "CH14"]),
    ("runs", "U2", ("Diarrhea, or a wet or dirty bottom",), "Diarrhea, or a wet or dirty bottom", "See a vet today. Go now if your chinchilla is weak, cold or not eating.", ["CH01", "CH08", "CH14"]),
    ("eye", "U2", ("Watery, sore or squinting eye, or a slow bulge",), "Watery, sore or squinting eye, or a slow bulge", "See a vet today. Tooth roots or too much dust can cause it.", ["CH01", "CH06", "CH10", "CH14"]),
    ("nose", "U2", ("Runny nose, sneezing or coughing",), "Runny nose, sneezing or coughing", "See a vet today. Go now if breathing looks hard.", ["CH07", "CH08", "CH10", "CH14"]),
    ("quiet", "U2", ("Unusually quiet or hunched",), "Unusually quiet or hunched", "See a vet today. Chinchillas hide illness well.", ["CH01", "CH07", "CH14"]),
    ("limp", "U2", ("Limping",), "Limping", "See a vet today. Leg bones are thin and break easily.", ["CH06", "CH14"]),
    ("feet", "U2", ("Sore feet",), "Sore feet", "See a vet today. Give a solid, dry floor.", ["CH01", "CH02", "CH07", "CH14"]),
    ("tilt", "U2", ("Head tilt, weak or wobbly, or staring spells",), "Head tilt, weak or wobbly, or staring spells", "See a vet today.", ["CH14"]),
    ("hair_ring", "U2", ("Male: ring of fur around the penis, but peeing normally",), "Hair ring", "See a vet today. Don't pull the hair off yourself.", ["CH06", "CH08", "CH15"]),
    ("vulva", "U2", ("Discharge from the vulva", "Swollen lower belly in a female"), "Discharge, or a swollen lower belly", "See a vet today. It can be a womb infection. Go now if she is weak or not eating.", ["CH08", "CH14"]),
    ("strain_pee", "U2", ("Straining to pee, or blood in the pee",), "Straining to pee, or blood in the pee", "See a vet today. Go now if no pee comes out.", ["CH03", "CH07", "CH14"]),
    ("strain_poop", "U2", ("Straining to poop",), "Straining to poop", "See a vet today. Go now if there are no droppings.", ["CH14"]),
    ("black", "U2", ("Black or bloody poop",), "Black or bloody poop", "See a vet today. Take a photo or a fresh sample with you.", ["CH14"]),
    ("wound", "U2", ("Wound",), "Wound", "See a vet today. Go now if it bleeds, or an animal bit your chinchilla.", ["CH08", "CH14"]),
    ("very_thin", "U2", (), "Very thin", "See a vet today.", ["CH01", "CH14"]),
    ("overdue", "U2", ("Pregnant for more than 118 days",), "Pregnant for more than 118 days", "See a vet today. Go now if she strains, bleeds, or is weak or eating less.", ["CH11", "CH14"]),
    ("weight", "U3", ("Losing weight",), "Losing weight", "Book a vet visit soon: tooth trouble is a common cause. See a vet today if it gets worse. Go now if it stops eating.", ["CH01", "CH06", "CH08", "CH14"]),
    ("thirst", "U3", ("Drinking or peeing more",), "Drinking or peeing more", "Book a vet visit soon.", ["CH10", "CH14"]),
    ("lump", "U3", ("A lump",), "A lump", "Book a vet visit soon.", ["CH01", "CH14"]),
    ("skin", "U3", ("Hair loss, or bald and flaky patches",), "Hair loss, or bald and flaky patches", "Book a vet visit soon. It can be ringworm, which spreads to people, or fur chewing.", ["CH01", "CH08", "CH11", "CH14"]),
    ("fights", "U3", (), "Chinchillas that fight", "Separate them today, and see a vet now for any bite.", ["CH08", "CH15"]),
    ("pregnant", "U3", (), "Pregnant, or might be", "Book a vet visit soon to confirm it and plan the birth. Handle her only when you must.", ["CH05", "CH06", "CH14"]),
    ("mites", "U4", ("Ear or fur mites, or itchy ears",), "Ear or fur mites, or itchy ears", "Mention at the next checkup. Don't put anything in the ear first. See a vet today if the head tilts.", ["CH14"]),
    ("overweight", "U4", (), "Overweight", "Mention at the next checkup and ask for a target weight.", ["CH11", "CH14"]),
    ("exam", "U4", (), "Check-up overdue", "Book a yearly check-up, with a tooth check each time.", ["CH07", "CH09", "CH12", "CH14"]),
    ("fur_slip", "U5", ("Patch of fur came out after handling (fur slip)",), "Patch of fur came out after handling (fur slip)", "Tip: this is a normal escape reaction. The fur grows back over months. Never grab the fur.", ["CH05", "CH09", "CH10"]),
    ("room", "U5", (), "Room too warm", "Tip: cool the room to 55-68°F today. Above 80°F can kill, and damp air makes it worse.", ["CH01", "CH06", "CH08"]),
    ("hay", "U5", (), "Little or no hay", "Tip: give unlimited grass hay from today. Teeth and gut depend on it.", ["CH01", "CH03"]),
    ("wheel", "U5", (), "Exercise ball, or wire wheel or floor", "Tip: no exercise ball, and use a solid wheel and a solid resting area.", ["CH02", "CH07"]),
]
FEMALE_ONLY = ("Discharge from the vulva", "Swollen lower belly in a female", "Trouble giving birth, or pregnant and eating less or weak", "Pregnant for more than 118 days")
MALE_ONLY = tuple(n for _, ns, *_ in U1 for n in ns if n.startswith("Male:")) + tuple(n for _, _, ns, *_ in ROWS for n in ns if n.startswith("Male:"))
SIGNS = pocket.signs(U1, ROWS, {"gut_u1": ["not eating", "stopped eating", "won't eat", "hasn't eaten"], "nodrop_u1": ["no poop", "no droppings", "not pooping", "hasn't pooped"], "bloat_u1": ["[bloated]", "[bloat]"], "ring_u1": ["[hair ring]"], "bite_u1": ["dog bit", "cat bit", "bitten by", "attacked by", "cat got", "dog got"],
                                "fall_u1": ["leg caught", "was dropped", "got stepped on", "was stepped on", "fell off", "broken leg"]},
                     ("chocolate", "onion", "garlic", "avocado", "rhubarb", "rat poison", "antifreeze", "pills", "raw potato"),
                     lambda s, a: not (s in FEMALE_ONLY and a.get("sex") == "Male") and not (s in MALE_ONLY and a.get("sex") == "Female"))
WHEN = dict(pocket.WHEN, **{
    "less": lambda a, p: ans(a, "Appetite", "appetite", "Eating less") + ans(a, "Droppings", "droppings", "Fewer or smaller"),
    "runs": lambda a, p: ans(a, "Skin", "skin", "Wet or dirty bottom") + ans(a, "Droppings", "droppings", "Soft"),
    "skin": lambda a, p: ans(a, "Skin", "skin", "Hair loss", "Flaky skin"),
    "mites": lambda a, p: ans(a, "Skin", "skin", "Itching", "Fleas or parasites") + pocket.WHEN["mites"](a, p),
    "room": lambda a, p: ans(a, "Room", "room_temp", "Gets hotter"),
    "hay": lambda a, p: ans(a, "Hay", "hay", "Little or none"),
    "wheel": lambda a, p: ans(a, "Exercise ball", "ball", "Used") + ans(a, "Wheel", "wheel", "Wire or mesh") + ans(a, "Resting area", "floor", "Wire only"),
})


def more_u1(a):
    """No droppings in 12 hours is an emergency, and so is eating less while pregnant."""
    out = [("nodrop_u1", ans(a, "Droppings", "droppings", "None in 12 hours"))]
    if a.get("sex") == "Female" and a.get("breeding_status") == "Pregnant or might be":
        out.append(("birth_u1", ["Pregnant, and eating less"] if a.get("appetite") == "Eating less" or SIGNS_LESS in SIGNS.selected(a) else []))
    return out


SIGNS_LESS = next(ns[0] for i, _, ns, *_ in ROWS if i == "less")


def gaps(a):
    return pocket.core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("droppings", "How the droppings look"), ("weighing", "How often you weigh your chinchilla"), ("room_temp", "Room temperature (heat is dangerous for chinchillas)"),
                                       ("cage_type", "Cage size (needed for the activity score)"), ("company", "Whether your chinchilla lives alone (needed for the behavior score)"), ("spot_clean", "How often you clean (needed for the hygiene score)")])


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    return pocket.findings(a, p, SIGNS, ROWS, WHEN, BANDS, more_u1(a))
