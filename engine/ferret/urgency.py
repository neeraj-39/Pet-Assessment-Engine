"""Urgency signs and findings for ferrets. DRAFT until a vet signs it off. Bands and page wording are shared with dogs and cats.

Logic document: Clinical Review Small Mammals 2 v1.0, section 2. FR21 = Dr. Anil's small mammals list v2 (it covers rabbits, guinea pigs and hamsters), FR22 = Spencera proposal.
"""
from ..dog import urgency as dog
from ..shared import pocket, small  # noqa: F401
from ..shared.pocket import ans

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats ferrets. Not every emergency clinic does. If none is open, go to the nearest emergency clinic and ask them to phone one.",
    "Use a small closed carrier with a towel. Keep it cool, dark and quiet.",
    "Don't give any medicine you have at home. Acetaminophen is poisonous to ferrets.",
]
# (id, signs the owner can tick, sign in the report, what to do, tip for the way, sources)
U1 = [
    ("air_u1", ("Breathing hard, fast or with an open mouth",), "Breathing hard, fast or with an open mouth", "Go to a vet now.", "Keep your ferret upright and calm.", ["FR01"]),
    ("gums_u1", ("Blue, white or very pale gums",), "Blue, white or very pale gums", "Go to a vet now.", "Gums should be pink.", ["FR01", "FR18"]),
    ("down_u1", ("Collapsed, or won't wake up",), "Collapsed, or won't wake up", "Go to a vet now.", "This can be low blood sugar. If your ferret is awake and can swallow, offer a little honey or corn syrup first. Young ferrets sleep very deeply: warm, with pink gums and slow, even breathing, is normal sleep.", ["FR01", "FR03", "FR06", "FR15"]),
    ("fit_u1", ("Seizure",), "Seizure", "Go to a vet now.", "Put nothing in the mouth. Keep your ferret away from edges and hard objects. Shivering for a moment on waking is normal.", ["FR01", "FR03", "FR06"]),
    ("legs_u1", ("Dragging the back legs, staggering, or weak and wobbly",), "Dragging the back legs, staggering, or weak and wobbly", "Go to a vet now.", "Low blood sugar, heart disease or an injury can cause this. A quick bottom wipe on the floor after pooping is normal.", ["FR01", "FR03", "FR06", "FR15"]),
    ("pee_u1", ("Straining to pee, with little or nothing coming out",), "Straining to pee, with little or nothing coming out", "Go to a vet now.", "In males this is often a blockage linked to adrenal disease.", ["FR01", "FR06", "FR16"]),
    ("redpee_u1", ("Blood in the pee, or pain when peeing", "Bleeding from the vulva"), "Blood in the pee, pain when peeing or bleeding", "Go to a vet now.", None, ["FR01"]),
    ("object_u1", ("Swallowed rubber, foam or another object, or a sudden stop in eating and pooping",), "Swallowed rubber, foam or another object, or a sudden stop in eating and pooping", "Go to a vet now.", "A blocked gut may need surgery within hours. Ferrets rarely vomit with a blockage, so don't wait for it.", ["FR01", "FR05", "FR13", "FR15"]),
    ("starve_u1", ("Nothing eaten or drunk for 24 hours",), "Nothing eaten or drunk for 24 hours", "Go to a vet now.", None, ["FR01"]),
    ("black_u1", ("Black, tarry or bloody poop, or diarrhea that won't stop",), "Black, tarry or bloody poop, or diarrhea that won't stop", "Go to a vet now.", "Take a photo or a sample.", ["FR01"]),
    ("toxic_u1", ("Ate something harmful, or any human medicine",), "Ate something harmful, or any human medicine", "Go to a vet now.", "Take the package or a photo of it. ASPCA Poison Control: 888-426-4435. Pet Poison Helpline: 855-764-7661 (fees may apply).", ["FR05", "FR15", "FR21"]),
    ("heat_u1", ("Overheated: open-mouth breathing, limp, very hot",), "Overheated: open-mouth breathing, limp, very hot", "Go to a vet now.", "Cool the feet with cool, wet towels or use a fan. Stop if your ferret shivers.", ["FR18", "FR21"]),
    ("bleed_u1", ("Heavy bleeding",), "Heavy bleeding", "Go to a vet now.", "Press gently with a clean cloth.", ["FR01"]),
    ("fall_u1", ("Bitten, fell, crushed, a broken bone, or a sudden, severe limp",), "Bitten, fell, crushed, a broken bone, or a sudden, severe limp", "Go to a vet now, even if your ferret seems fine: injuries can be hidden.", None, ["FR01", "FR05"]),
    ("burn_u1", ("Burned, or frostbitten",), "Burned, or frostbitten", "Go to a vet now.", None, ["FR01"]),
    ("nosebleed_u1", ("Blood from the nose or mouth",), "Blood from the nose or mouth", "Go to a vet now and call ahead.", "Keep your ferret calm and upright.", ["FR01", "FR21"]),
    ("eye_u1", ("Eye suddenly bulging out, or bulging after an injury",), "Eye suddenly bulging out, or bulging after an injury", "Go to a vet now.", "Keep the eye moist. Don't try to push it back.", ["FR21"]),
    ("smoke_u1", ("Breathed smoke or fumes",), "Breathed smoke or fumes", "Go to a vet now, even if it looks fine.", "Get it into fresh air first.", ["FR21"]),
    ("flystrike_u1", ("Maggots or flies on the skin",), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", None, ["FR21"]),
    ("choke_u1", ("Choking",), "Choking", "Go to a vet now.", "Don't put your fingers in the mouth.", ["FR01"]),
    ("pink_u1", ("Something pink sticking out of the bottom",), "Something pink sticking out of the bottom", "Go to a vet now.", "Keep the tissue moist, and don't push it back in.", ["FR01"]),
    ("vaccine_u1", ("Swollen face, hives, vomiting or collapse after a vaccine",), "Swollen face, hives, vomiting or collapse after a vaccine", "Go back to the vet now.", "Reactions can come hours later, up to 72 hours.", ["FR02", "FR14"]),
    ("birth_u1", ("Trouble giving birth, or pregnant and weak",), "Trouble giving birth, or pregnant and weak", "Go to a vet now.", None, ["FR21", "FR22"]),
]
# (id, band, signs the owner can tick, finding in the report, what to do, sources). No signs: raised by another answer, see WHEN
ROWS = [
    ("teeth", "U2", ("Drooling or pawing at the mouth",), "Drooling or pawing at the mouth", "See a vet today. It can be low blood sugar, a swallowed object or tooth pain. Go now if your ferret is also weak.", ["FR01", "FR06", "FR11", "FR15"]),
    ("less", "U2", ("Eating less",), "Eating less", "See a vet today. Go now if your ferret eats nothing for 24 hours, or stops pooping.", ["FR01", "FR14"]),
    ("runs", "U2", ("Vomiting or diarrhea",), "Vomiting or diarrhea", "See a vet today. Green, slimy diarrhea often follows contact with a new ferret. Go now if there is blood or your ferret is weak.", ["FR01", "FR07", "FR14"]),
    ("quiet", "U2", ("More tired than usual",), "More tired than usual", "See a vet today. Ferrets sleep up to 18 hours a day, so compare with what is normal for yours.", ["FR01", "FR03", "FR18"]),
    ("long_heat", "U2", (), "Unspayed female in heat (swollen vulva) for 2 weeks or more", "See a vet today. Staying in heat can cause deadly anemia. Go now if her gums are pale.", ["FR09", "FR10", "FR17", "FR18", "FR22"]),
    ("distemper", "U2", ("Thick eye or nose discharge, fever, or a rash on the chin",), "Thick eye or nose discharge, fever, or a rash on the chin", "See a vet today, and call ahead. It can be distemper, which spreads to other ferrets.", ["FR07", "FR18"]),
    ("cough", "U2", ("Coughing or sneezing that keeps going",), "Coughing or sneezing that keeps going", "See a vet today. Ferrets catch flu from people.", ["FR01", "FR07", "FR12"]),
    ("eye", "U2", ("Cloudy, sore or squinting eye",), "Cloudy, sore or squinting eye", "See a vet today.", ["FR01"]),
    ("strain_poop", "U2", ("Straining to poop, with little coming out",), "Straining to poop, with little coming out", "See a vet today. Go now if nothing comes out.", ["FR01", "FR22"]),
    ("belly", "U2", ("Swollen belly",), "Swollen belly", "See a vet today. Heart disease and heartworm can cause it.", ["FR11", "FR18", "FR21"]),
    ("tilt", "U2", ("Head tilt",), "Head tilt", "See a vet today. Go now if your ferret staggers or can't stand.", ["FR01", "FR21"]),
    ("jaw", "U2", ("Swollen jaw or face",), "Swollen jaw or face", "See a vet today. Go now if it follows a vaccine.", ["FR21"]),
    ("wound", "U2", ("Small wound",), "Small wound", "See a vet today. Go now for a bite, a deep wound or heavy bleeding.", ["FR01", "FR21"]),
    ("vulva", "U2", ("Discharge from the vulva",), "Discharge, or a swollen lower belly", "See a vet today.", ["FR01"]),
    ("limp", "U2", ("Limping",), "Limping", "See a vet today if it lasts more than 24 hours. Go now if it is sudden and severe.", ["FR01", "FR21"]),
    ("overdue", "U2", ("Pregnant for more than 43 days",), "Pregnant for more than 43 days", "See a vet today. Go now if she strains, bleeds or is weak.", ["FR13", "FR15", "FR21"]),
    ("thirst", "U3", ("Drinking or peeing more",), "Drinking or peeing more", "Book a vet visit soon: it can be kidney disease. See a vet today if your ferret eats less.", ["FR11", "FR21"]),
    ("adrenal", "U3", ("Hair loss on the tail, rump or back", "Swollen vulva in a spayed female"), "Signs of adrenal disease", "Book a vet visit soon: these can be signs of adrenal disease. Any straining to pee means go now.", ["FR06", "FR16", "FR18", "FR22"]),
    ("lump", "U3", ("A lump",), "A lump", "Book a vet visit soon. Skin lumps are common in ferrets, and some are cancer.", ["FR01", "FR08", "FR21"]),
    ("weight", "U3", ("Losing weight or thin",), "Losing weight or thin", "Book a vet visit soon. See a vet today if the loss is sudden.", ["FR01", "FR07", "FR21"]),
    ("itch", "U3", ("Itching or dark, smelly ear wax",), "Itching or dark, smelly ear wax", "Book a vet visit soon. Ear mites are the most common parasite in ferrets.", ["FR01", "FR02", "FR07", "FR22"]),
    ("vaccines", "U3", (), "Vaccines overdue or never given", "Book a vet visit soon for rabies and distemper. Ask for them on separate days.", ["FR02", "FR07", "FR14"]),
    ("pregnant", "U3", (), "Pregnant, or might be", "Book a vet visit soon to confirm it and plan the birth.", ["FR15", "FR21"]),
    ("exam", "U4", (), "Check-up overdue", "Book a yearly check-up, or every 6 months from 3 years of age.", ["FR02", "FR13", "FR17", "FR20"]),
    ("overweight", "U4", (), "Overweight", "Mention at the next checkup and ask for a target weight.", ["FR21"]),
    ("heartworm", "U4", (), "No heartworm prevention", "Mention at the next checkup. Even indoor ferrets can get heartworm, and one worm can kill.", ["FR07", "FR16", "FR18"]),
    ("proof", "U5", (), "Unsafe play area", "Tip: put away rubber, foam and erasers, and seal holes larger than 1 inch.", ["FR05"]),
    ("room", "U5", (), "Room too warm", "Tip: keep the room at 65-75°F and out of direct sun. Above 80°F is risky.", ["FR03", "FR10", "FR17"]),
]
FEMALE_ONLY = ("Bleeding from the vulva", "Swollen vulva in a spayed female", "Discharge from the vulva", "Trouble giving birth, or pregnant and weak", "Pregnant for more than 43 days")
OBJECTS = ["ate foam", "ate an eraser", "ate rubber", "ate a rubber", "ate a toy", "[swallowed]"]
SIGNS = pocket.signs(U1, ROWS, {"pee_u1": ["can't pee", "not peeing"], "object_u1": OBJECTS, "toxic_u1": ["[poison]", "[poisoned]", "rat bait", "gave tylenol", "gave ibuprofen"], "black_u1": ["black poop", "tarry poop", "bloody poop"], "starve_u1": ["hasn't eaten since yesterday", "nothing for 24 hours"],
                                "less": ["stopped eating", "won't eat", "not eating"]},
                     ("chocolate", "onion", "garlic", "grapes", "raisins", "xylitol", "tylenol", "acetaminophen", "ibuprofen", "advil", "aspirin", "rat poison", "antifreeze", "pills", "pill", "medicine"),
                     lambda s, a: s not in FEMALE_ONLY or (a.get("sex") != "Male" and not (s.startswith(("Pregnant", "Trouble giving")) and a.get("spay_neuter") == "Spayed / Neutered")))
LATE = ("Overdue", "Never given")
WHEN = dict(pocket.WHEN, **{
    "teeth": lambda a, p: ans(a, "Teeth and mouth", "teeth", "Drooling", "Pawing at the mouth", "Eating slowly or dropping food") + (["Appetite: picky, drops food"] if (a.get("appetite") or "").startswith("Picky") else []),
    "long_heat": lambda a, p: ans(a, "In heat", "in_heat", "Yes, 2 weeks or more"),
    "adrenal": lambda a, p: ans(a, "Skin", "skin", "Hair loss"),
    "itch": lambda a, p: ans(a, "Skin", "skin", "Itching", "Flaky skin", "Fleas or parasites") + ans(a, "Ears", "ears", "Dark or crumbly wax", "Bad odor", "Redness", "Head shaking or scratching"),
    "vaccines": lambda a, p: ans(a, "Rabies vaccine", "vac_rabies", *LATE) + ans(a, "Distemper vaccine", "vac_distemper", *LATE),
    "heartworm": lambda a, p: ans(a, "Heartworm prevention", "heartworm", "Some months", "No"),
    "proof": lambda a, p: ans(a, "Play area ferret-proof", "proofed", "Partly", "No"),
    "room": lambda a, p: ans(a, "Room", "room_temp", "Gets hotter"),
})


def more_u1(a):
    return []


def gaps(a):
    return pocket.core.common_gaps(a, [("body_condition", "Body condition (needed for the nutrition score)"), ("last_vet_visit", "Date of the last check-up"), ("vac_rabies", "Rabies vaccine"), ("vac_distemper", "Distemper vaccine"), ("heartworm", "Heartworm prevention"),
                                       ("out_hours", "Hours a day out of the cage (needed for the activity score)"), ("company", "Whether your ferret lives alone (needed for the behavior score)"), ("litter_clean", "How often you clean the litter box (needed for the hygiene score)")])


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked or typed. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    return pocket.findings(a, p, SIGNS, ROWS, WHEN, BANDS, more_u1(a))
