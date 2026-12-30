"""Input fields for the Pet Parent App health assessment, Animal type: Ferret. United States. Everything is "Proposed" until a vet has reviewed it.

Logic document: Clinical Review Small Mammals 2 v1.0, section 1. Answer lists start from Dr. Anil's rabbit, guinea pig and hamster lists.
"""
from ..exotic import pocket, small
from ..exotic.core import F, FIX_OPTIONS, fix_label, fix_words, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
STEP_TITLES = pocket.STEP_TITLES
dam_asked = pocket.dam_asked(4)                                             # VALIDATE: months of age from which she can be pregnant
CONDITIONS = ["None", "Low blood sugar (insulinoma)", "Adrenal disease", "Lymphoma", "Skin lumps", "Heart disease", "Heartworm", "Kidney disease", "Bladder stones", "Enlarged spleen", "Gut blockage or hairballs", "Dental disease", "Ear mites", "Not sure"]
SURGERIES = ["None", "Spay or neuter", "Swallowed object removed", "Adrenal surgery", "Insulinoma surgery", "Lump removal", "Dental work", "Not sure"]
ALLERGIES = ["None", "Vaccine reaction", "Medication reaction", "Bedding or dust reaction", "Not sure"]
BCS_LABELS = {"Very thin": "Very thin: ribs, spine and hip bones stick out", "Thin": "Thin: ribs are easy to feel, with little cover", "Ideal": "Ideal: ribs can be felt under a thin cover",
              "Overweight": "Overweight: you must press to feel the ribs", "Obese": "Obese: ribs can't be felt; the belly bulges at the sides", "Not sure": "Not sure"}
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Ferret"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("coat", 1, P, "Coat color (optional)", "text"),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=15),
    F("sex", 1, P, "Sex", "single", ["Female", "Male"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing kits?", "single", ["No", "Pregnant or might be", "Nursing kits"], show_if=dam_asked),
    F("in_heat", 1, P, "Is she in heat (swollen vulva)?", "single", ["No", "Yes, under 2 weeks", "Yes, 2 weeks or more", "Not sure"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight", "number", unit_field="weight_unit", min=0.01, max=3000),


    *pocket.concerns(C, urgency.SIGNS),

    F("foods", 3, D, "What does your ferret eat? (pick all that apply)", "multi", ["Dry ferret food", "Dry cat or kitten food", "Dog food", "Raw or whole prey", "Canned food", "Fruit, sweets or dairy", "Other"], True),
    F("food_always", 3, D, "Is food always available?", "single", ["Yes", "No, set meals"]),
    F("treats", 3, D, "Treats", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"], True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling", "Pawing at the mouth", "Eating slowly or dropping food", "Broken teeth", "Bad breath", "Not sure"]),
    pocket.body_condition(D, BCS_LABELS),
    F("cage_length", 3, D, "Cage length, in inches", "number", min=4, max=200),
    F("cage_width", 3, D, "Cage width, in inches", "number", min=4, max=200),
    F("cage_height", 3, D, "Cage height, in inches", "number", min=4, max=200),
    F("out_hours", 3, D, "Hours a day out of the cage, watched", "number", min=0, max=24),
    F("vet_rest", 3, D, "Is your ferret on vet-ordered rest?", "single", ["No", "Yes"]),

    *[dict(f, options=ALLERGIES) if f["id"] == "allergies" else f for f in small.history(H, CONDITIONS, SURGERIES)],
    F("vac_rabies", 4, H, "Rabies vaccine", "single", ["Up to date", "Overdue", "Never given", "Not sure"]),
    F("vac_distemper", 4, H, "Canine distemper vaccine", "single", ["Up to date", "Overdue", "Never given", "Not sure"]),
    F("heartworm", 4, H, "Monthly heartworm prevention", "single", ["Yes, all year", "Some months", "No", "Not sure"]),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees ferrets", "single", ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]),
    F("weighing", 4, H, "How often do you weigh your ferret?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Wire cage with several levels", "Single-level cage", "Free-roam room", "Outdoor hutch", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Indoors with watched time outside", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 65 and 75°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "ferret"),
    F("company", 4, H, "Does your ferret live with other ferrets?", "single", ["Yes, and they get along", "Yes, and they fight", "No, lives alone", "Not sure"]),
    F("behaviors", 4, H, "Does your ferret do any of these? (pick all that apply)", "multi", ["None", "Bites hard", "Chews or swallows rubber, foam or fabric", "Hides most of the day", "Sleeps much more than before", "Tries to escape"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("proofed", 4, H, "Is the play area ferret-proof (holes sealed, foam and rubber put away)?", "single", ["Yes", "Partly", "No"]),
    F("floor", 4, H, "Cage floor", "single", ["Solid or padded", "Bare wire"]),
    F("litter", 4, H, "Litter", "single", ["Paper or pelleted", "Clumping or clay", "Wood chips", "No litter box"]),
    F("bedding_washed", 4, H, "Bedding washed", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("litter_clean", 4, H, "Litter box cleaned", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("ears", 4, H, "Ears (pick all that apply)", "multi", ["Healthy / clean", "Dark or crumbly wax", "Bad odor", "Redness", "Head shaking or scratching", "Not sure"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]),

    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
