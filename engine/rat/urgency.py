"""Urgency signs and findings for rats. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

Logic document: Clinical Review Small Mammals 2 v1.0, section 2. RT21 = Dr. Anil's small mammals list v2 (it covers hamsters, not rats), RT22 = Spencera proposal.
"""
from ..dog import urgency as dog
from ..shared import pocket, small  # noqa: F401
from ..shared.pocket import ans

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats rats. Not every emergency clinic does. If none is open, go to the nearest emergency clinic and ask them to phone one.",
    "Use a small, chew-proof carrier with a towel, not cardboard. Keep it dark, quiet and airy.",
    "Don't give any medicine you have at home.",
]
# (id, signs the owner can tick, sign in the report, what to do, tip for the way, sources)
U1 = [
    ("air_u1", ("Breathing fast, hard or noisy",), "Breathing fast, hard or noisy", "Go to a vet now.", "Keep the rat upright, handle it as little as you can, and don't cover the nose or the air holes.", ["RT01", "RT03", "RT17", "RT21"]),
    ("down_u1", ("Collapsed or can't stand",), "Collapsed or can't stand", "Go to a vet now.", "Keep it dark and quiet on the way. If it feels cold, keep it warm. If it feels hot, keep it cool.", ["RT21"]),
    ("toxic_u1", ("Ate something harmful",), "Ate something harmful", "Go to a vet now.", "Don't wait for signs. Take the plant, food or packaging, or a photo of it, with you.", ["RT11", "RT21"]),
    ("pee_u1", ("Not peeing at all",), "Not peeing at all", "Go to a vet now: a pet that can't pee can become dangerously ill within hours.", None, ["RT08", "RT21"]),
    ("heat_u1", ("Overheated: panting, limp or stretched out",), "Overheated: panting, limp or stretched out", "Go to a vet now.", "Move the rat somewhere cool and shaded, and offer water.", ["RT07", "RT21"]),
    ("pink_u1", ("Something pink sticking out of the bottom",), "Something pink sticking out of the bottom", "Go to a vet now.", "Keep the tissue clean and moist, and don't push it back in.", ["RT21"]),
    ("eye_u1", ("Eye suddenly bulging out, or bulging after an injury",), "Eye suddenly bulging out, or bulging after an injury", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", ["RT21"]),
    ("choke_u1", ("Choking or gagging",), "Choking or gagging", "Go to a vet now.", "Don't put your fingers or water in the mouth.", ["RT21"]),
    ("fall_u1", ("Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten",), "Dropped, fell, stepped on, caught in a door or cage, or attacked or bitten", "Go to a vet now, even if your rat seems fine: injuries can be hidden.", "Lift it with the whole body supported.", ["RT05", "RT21"]),
    ("bleed_u1", ("Bleeding",), "Bleeding", "Go to a vet now.", "A rat is small and can't lose much blood. Press gently with a clean cloth.", ["RT21"]),
    ("smoke_u1", ("Breathed smoke or fumes",), "Breathed smoke or fumes", "Go to a vet now, even if it looks fine.", "Get it into fresh air first.", ["RT21"]),
    ("nosebleed_u1", ("Blood from the nose or mouth (bright red, not red-brown stains)",), "Blood from the nose or mouth (bright red, not red-brown stains)", "Go to a vet now.", "Red-brown tears around the eyes and nose are not blood.", ["RT01", "RT21"]),
    ("flystrike_u1", ("Maggots or flies on the skin",), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", None, ["RT21"]),
    ("birth_u1", ("Trouble giving birth",), "Trouble giving birth", "Go to a vet now: straining with no pup, heavy bleeding or going limp.", None, ["RT21"]),
    ("fit_u1", ("Seizure, or losing awareness",), "Seizure, or losing awareness", "Go to a vet now.", "Line the carrier with a soft towel.", ["RT04", "RT21"]),
]
# (id, band, signs the owner can tick, finding in the report, what to do, sources). No signs: raised by another answer, see WHEN
ROWS = [
    ("fasting", "U2", ("Not eating",), "Not eating", "See a vet today. Go now if your rat is also weak or cold.", ["RT01", "RT21"]),
    ("nodrop", "U2", ("No droppings",), "No droppings", "See a vet today. Take the last droppings, or a photo of them.", ["RT21"]),
    ("runs", "U2", ("Diarrhea, or a wet or dirty bottom",), "Diarrhea, or a wet or dirty bottom", "See a vet today. Go now if your rat is weak, cold or not drinking.", ["RT04", "RT09", "RT21"]),
    ("belly", "U2", ("Swollen or tight belly",), "Swollen or tight belly", "See a vet today. Don't press on the belly.", ["RT04", "RT21"]),
    ("black", "U2", ("Black, tarry or bloody poop",), "Black, tarry or bloody poop", "See a vet today. Take a photo or a fresh sample with you.", ["RT09", "RT21"]),
    ("wound", "U2", ("Wound",), "Wound", "See a vet today. Go now if it bleeds, or an animal bit it.", ["RT05", "RT21"]),
    ("teeth", "U2", ("Drooling, trouble chewing or overgrown teeth",), "Drooling, trouble chewing or overgrown teeth", "See a vet today. Never clip teeth at home.", ["RT01", "RT21"]),
    ("jaw", "U2", ("Swollen jaw or face",), "Swollen jaw or face", "See a vet today.", ["RT03", "RT21"]),
    ("retch", "U2", ("Retching or dropping chewed food",), "Retching or dropping chewed food", "See a vet today. Go now if it is choking or breathing hard.", ["RT21"]),
    ("eye", "U2", ("Sore, red or squinting eye, or a slow bulge",), "Sore, red or squinting eye, or a slow bulge", "See a vet today.", ["RT01", "RT03", "RT21"]),
    ("tilt", "U2", ("Head tilt",), "Head tilt", "See a vet today. It is most often an inner ear infection, but can be a tumor or stroke.", ["RT01", "RT04", "RT21"]),
    ("legs", "U2", ("Dragging the back legs",), "Dragging the back legs", "See a vet today. Keep it still, with no wheel, until then.", ["RT01", "RT04", "RT16", "RT21"]),
    ("wobbly", "U2", ("Weak or wobbly, or staring spells",), "Weak or wobbly, or staring spells", "See a vet today.", ["RT01", "RT04", "RT21"]),
    ("quiet", "U2", ("Unusually quiet, hunched or grinding teeth",), "Unusually quiet, hunched or grinding teeth", "See a vet today. It can be pain or illness.", ["RT01", "RT21"]),
    ("strain_pee", "U2", ("Straining to pee, or blood in the pee",), "Straining to pee, or blood in the pee", "See a vet today. Go now if no pee comes out.", ["RT08", "RT21"]),
    ("cough", "U2", ("Coughing",), "Coughing", "See a vet today. Go now if breathing looks hard.", ["RT03", "RT21"]),
    ("nose", "U2", ("Sneezing or sniffling that keeps going",), "Sneezing or sniffling that keeps going", "See a vet today. Lung disease is the most common killer of pet rats, and early treatment helps. Go now if breathing looks hard.", ["RT01", "RT03", "RT07", "RT13", "RT22"]),
    ("ringtail", "U2", ("Tight ring or swelling on the tail (ringtail)",), "Tight ring or swelling on the tail (ringtail)", "See a vet today. The part below the ring can be lost.", ["RT05", "RT22"]),
    ("very_thin", "U2", (), "Very thin", "See a vet today.", ["RT01", "RT21"]),
    ("overdue", "U2", ("Pregnant for more than 23 days",), "Pregnant for more than 23 days", "See a vet today. Go now if she strains, bleeds or goes limp.", ["RT06", "RT07", "RT21"]),
    ("less", "U3", ("Eating less",), "Eating less", "Book a vet visit soon. See a vet today if your rat stops eating.", ["RT01", "RT21"]),
    ("weight", "U3", ("Losing weight",), "Losing weight", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["RT01", "RT21"]),
    ("thirst", "U3", ("Drinking or peeing more",), "Drinking or peeing more", "Book a vet visit soon: it can be kidney disease. See a vet today if it gets worse, or your pet stops eating or drinking.", ["RT07", "RT08", "RT21"]),
    ("lump", "U3", ("A lump",), "A lump", "Book a vet visit soon. Mammary lumps are common and mostly benign in rats, so many can be removed. Go sooner if it grows or breaks open.", ["RT04", "RT07", "RT21", "RT22"]),
    ("limp", "U3", ("Limping, or sore feet",), "Limping, or sore feet", "Book a vet visit soon. Take out the wheel until then. See a vet today if it gets worse, or your pet stops eating or drinking.", ["RT01", "RT21"]),
    ("strain_poop", "U3", ("Straining to poop",), "Straining to poop", "Book a vet visit soon. See a vet today if it gets worse, or your pet stops eating or drinking.", ["RT21"]),
    ("red_tears", "U3", ("Red-brown stains around the eyes or nose (red tears)",), "Red-brown stains around the eyes or nose (red tears)", "Book a vet visit soon. It is a normal fluid, not blood, but a lot of it means stress or illness. See a vet today if your rat also sneezes or is tired.", ["RT01", "RT03", "RT22"]),
    ("fights", "U3", (), "Rats that fight", "Separate them today, and book a vet visit soon if you find any bite or scab.", ["RT02", "RT05", "RT21"]),
    ("mites", "U4", ("Ear or fur mites, or itchy ears",), "Ear or fur mites, or itchy ears", "Mention at the next checkup. Book sooner if it is new or spreading. Don't put anything in the ear first. See a vet today if the head tilts.", ["RT01", "RT05", "RT21"]),
    ("skin", "U4", ("Itching or hair loss",), "Itching or hair loss", "Mention at the next checkup. Book sooner if it is new, spreading, or keeping your pet awake.", ["RT01", "RT05", "RT21"]),
    ("overweight", "U4", (), "Overweight", "Mention at the next checkup and ask for a target weight in grams.", ["RT12", "RT13", "RT21"]),
    ("exam", "U4", (), "Check-up overdue", "Book a yearly check-up with a vet who sees rats.", ["RT01", "RT14", "RT15", "RT21"]),
    ("pregnant", "U4", (), "Pregnant, or might be", "Mention at the next checkup. Keep the cage quiet, and give extra nesting material.", ["RT06", "RT21"]),
    ("spay", "U4", (), "Female not spayed, under 6 months", "Mention at the next checkup. Spaying young lowers the risk of mammary tumors.", ["RT07", "RT13", "RT14"]),
    ("bedding", "U5", (), "Wood shavings, cedar or pine", "Tip: change to paper bedding. Wood oils irritate a rat's lungs.", ["RT02", "RT11", "RT13"]),
    ("glass", "U5", (), "Glass tank", "Tip: move to an airy wire cage with a solid floor. Glass traps ammonia from pee, which harms the lungs.", ["RT03", "RT11"]),
    ("wire", "U5", (), "Wire floor or wire wheel", "Tip: change to a solid floor and a smooth wheel.", ["RT02"]),
    ("alone", "U5", (), "Lives alone", "Tip: rats need other rats. Ask your vet how to add a friend safely.", ["RT11", "RT13"]),
]
FEMALE_ONLY = ("Trouble giving birth", "Pregnant for more than 23 days")
SIGNS = pocket.signs(U1, ROWS, {}, ("chocolate", "onion", "garlic", "raw beans", "raw potato", "apple seeds", "avocado", "rat poison", "antifreeze", "pills"), lambda s, a: s not in FEMALE_ONLY or a.get("sex") != "Male")
WHEN = dict(pocket.WHEN, **{
    "spay": lambda a, p: ["Not spayed, under 6 months old"] if a.get("sex") == "Female" and a.get("spay_neuter") == "Not Spayed / Neutered" and p.get("age_months", 12) < 6 and not p.get("expecting") else [],
    "bedding": lambda a, p: ans(a, "Bedding", "bedding", "Aspen or other wood shavings", "Pine or cedar"),
    "glass": lambda a, p: ans(a, "Home", "enclosure", "Glass tank or plastic bin"),
    "wire": lambda a, p: ans(a, "Wheel", "wheel", "Wire or mesh") + ans(a, "Floor", "floor", "Wire or mesh"),
    "alone": lambda a, p: ans(a, "Company", "company", "No, lives alone"),
})


def more_u1(a):
    return []


def gaps(a):
    return pocket.core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("cage_length", "Cage size (needed to check the space)"), ("out_minutes", "Minutes a day out of the cage"), ("weighing", "How often you weigh your rat"),
                                       ("company", "Whether your rat lives alone (needed for the behavior score)"), ("spot_clean", "How often you clean (needed for the hygiene score)")])


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    return pocket.findings(a, p, SIGNS, ROWS, WHEN, BANDS, more_u1(a))
