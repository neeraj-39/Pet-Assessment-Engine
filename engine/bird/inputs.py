"""Input fields for the Pet Parent App health assessment, Animal type: Bird (cage birds: parrots, finches, canaries, doves). United States. Reviewed by Dr. Anil Chougule on 30 December 2026 (v1.1)."""
from ..exotic.core import F, LAST_DONE, months, older, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import mapping, urgency

BCS_LABELS = {"Very thin": "Very thin: breastbone is sharp like a knife", "Thin": "Thin: breastbone stands out", "Ideal": "Ideal: breastbone felt easily, with rounded muscle each side",
              "Overweight": "Overweight: breastbone is hard to feel", "Obese": "Obese: breastbone sits in a groove; fat rolls or yellow fat under the skin", "Not sure": "Not sure"}


def hen_asked(a):
    """Right after sex. Any bird not known to be male, from 4 months. VALIDATE the age."""
    return a.get("sex") in ("Female", "Not known") and older(4)(a)


def group(a):
    return mapping.row(a)["group"]


P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
ALLERGIES = ["None", "Medication reaction", "Bedding or dust reaction", "Not sure"]
SURGERIES = ["None", "Fracture repair", "Egg-binding surgery", "Surgery for tissue out of the vent", "Lump removal", "Wing or leg amputation", "Swallowed object removal", "Wing injury", "Not sure"]
CONDITIONS = ["None", "Feather plucking", "Scaly face or leg mites", "Beak and feather disease", "Vitamin A deficiency", "Breathing infection", "Liver disease or fatty liver", "Psittacosis (parrot fever)", "Egg binding or repeated egg laying", "Bumblefoot", "Arthritis", "Seizures", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Bird"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of bird? (type to search; pick Mixed or unknown if you're not sure)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=90),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True, help="Many birds look the same. A vet can find out with a simple DNA test."),
    F("breeding_status", 1, P, "Is your bird laying eggs, sitting on eggs or feeding chicks?", "single", ["No", "Laying eggs now", "Sitting on eggs", "Feeding chicks"], show_if=hen_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a gram scale if you can)", "number", unit_field="weight_unit", min=0.1, max=2500),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a),
      help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    F("foods", 3, D, "What does your bird eat? (pick all that apply)", "multi", ["Seeds", "Pellets", "Fresh vegetables", "Fruit", "Table food", "Nectar or formula", "Insects", "Egg or other animal protein", "Other"]),
    F("pellet_share", 3, D, "How much of the daily food is pellets?", "single", ["Most of it", "About half", "Little or none"], True, show_if=lambda a: group(a) != "Nectar parrot"),
    F("nectar", 3, D, "Do you feed a nectar diet made for lories?", "single", ["Yes", "No"], True, show_if=lambda a: group(a) == "Nectar parrot"),
    F("veg", 3, D, "Fresh vegetables or leafy greens", "single", ["Every day", "A few times a week", "Rarely or never"], True),
    F("people_food", 3, D, "People food", "single", ["None", "Small healthy bites", "Salty, sugary or fatty food"]),
    F("calcium", 3, D, "Cuttlebone or mineral block in the cage?", "single", ["Yes", "No"]),
    F("water", 3, D, "Fresh water", "single", ["Changed every day", "Less than daily"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky", "Not eating at all"], True),
    F("body_condition", 3, D, "Feel the breastbone. Which description fits best?", "single", list(BCS_LABELS), True, label_fn=lambda a: "Feel the breastbone. Which description fits best?", labels_fn=lambda a: BCS_LABELS),
    F("wing_room", 3, D, "Can your bird stretch and flap both wings inside the cage?", "single", ["Yes, with room to spare", "Only just", "No"], True),
    F("out_hours", 3, D, "Hours a day out of the cage, supervised", "number", required=True, min=0, max=24, show_if=lambda a: group(a) != "Finch or canary"),
    F("wings", 3, D, "Wings", "single", ["Full flight", "Trimmed by a professional", "Trimmed at home"]),
    F("vet_rest", 3, D, "Is your bird on vet-ordered rest?", "single", ["No", "Yes"]),

    F("nonstick", 4, H, "Nonstick (PTFE) pans, air fryer, oven liners or space heater used at home?", "single", ["Yes", "No", "Not sure"]),
    F("cage_place", 4, H, "Where is the cage?", "single", ["Family room", "Quiet room", "Kitchen or next to it", "Outdoors or porch"]),
    F("smoke", 4, H, "Smoking, candles, sprays or strong cleaners near the bird?", "single", ["No", "Yes"]),
    F("conditions", 4, H, "Conditions now or in the past (pick all that apply)", "multi", CONDITIONS, options_fn=lambda a: [x for x in CONDITIONS if not (x.startswith("Egg") and a.get("sex") == "Male")], allow_other=True),
    F("surgeries", 4, H, "Past injuries or surgeries (pick all that apply)", "multi", SURGERIES, options_fn=lambda a: [x for x in SURGERIES if not (x.startswith("Egg") and a.get("sex") == "Male")], allow_other=True),
    F("allergies", 4, H, "Allergies or bad reactions (pick all that apply)", "multi", ALLERGIES, allow_other=True),
    F("allergy_confirmed", 4, H, "Did a vet confirm the allergy?", "single", ["Yes", "Some of them", "No, only suspected"], show_if=lambda a: any(x not in ("None", "Not sure") for x in (a.get("allergies") or []))),
    F("lays_eggs", 4, H, "Does your bird lay eggs?", "single", ["Yes", "No", "Not sure"], show_if=hen_asked),
    F("medications", 4, H, "Medicines now (comma-separated)", "textlist"),
    F("supplements", 4, H, "Supplements (comma-separated)", "textlist"),
    F("condition_notes", 4, H, "Anything else in the past we should know?", "text"),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees birds", "single", LAST_DONE),
    F("weighing", 4, H, "How often do you weigh your bird?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("weight_change", 4, H, "Weight over the last month", "single", ["Steady", "Down by about 10% or more", "Up", "Not known"]),
    F("new_bird", 4, H, "Any new bird at home in the last 30 days?", "single", ["No", "Yes, in a separate room", "Yes, sharing a room"]),
    F("chip", 4, H, "Microchip or leg band?", "single", ["Yes", "No"]),
    F("company", 4, H, "Company", "single", ["Lives with a bird friend", "No other bird, people home most of the day", "No other bird, and often home alone"]),
    F("other_pets", 4, H, "Other animals at home (pick all that apply)", "multi", ["No other animals", "Dogs", "Cats", "Birds", "Small mammals", "Reptiles or amphibians", "Farm animals"]),
    F("pet_contact", 4, H, "Do they share space with your bird?", "single", ["Direct contact", "Kept apart"], show_if=lambda a: any(x != "No other animals" for x in (a.get("other_pets") or []))),
    F("wildlife", 4, H, "Contact with wildlife (wild birds, rodents, insects)", "single", ["Often", "Sometimes", "Rarely or never"]),
    F("household", 4, H, "Anyone at home who needs extra care around animals? (pick all that apply)", "multi", ["None of these", "Children under 5", "Adults over 65", "Someone pregnant", "Someone with a weakened immune system"]),
    F("behaviors", 4, H, "Does your bird do any of these? (pick all that apply)", "multi", ["None", "Plucks or chews feathers", "Screams for long periods", "Bites", "Paces, or repeats the same movement", "Afraid of people or hands", "Nesting, or feeding a toy or mirror"]),
    F("toys", 4, H, "Toys to chew and search for food", "single", ["Several, swapped every week or two", "The same few toys", "None"]),
    F("sleep_hours", 4, H, "Hours of dark, quiet sleep at night", "number", min=0, max=24),
    F("liner", 4, H, "Cage liner changed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("liner_type", 4, H, "What is on the cage bottom?", "single", ["Newspaper or plain paper", "Corncob, wood chips or sand", "Other"]),
    F("dishes", 4, H, "Food and water dishes washed", "single", ["Every day", "Less than daily"]),
    F("scrub", 4, H, "Whole cage scrubbed", "single", ["Monthly or more", "Less than monthly"]),
    F("bath", 4, H, "Bath or misting offered", "single", ["Most days", "Weekly", "Rarely or never"]),
    F("perches", 4, H, "Perches", "single", ["Several widths, some natural wood", "All the same smooth rod", "Sandpaper-covered"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("beak", 4, H, "Beak", "single", ["Smooth and even", "Overgrown, flaky or crooked"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Normal", "Discharge", "Red or swollen", "Cloudy or squinting", urgency.EYE_SLOW, urgency.EYE_HURT]),
    F("feathers", 4, H, "Feathers and feet", "multi", ["Healthy", urgency.FLUFFED, "Plucked or chewed", "Bald patches", "Stress lines or odd colors", "Sore feet", "New lump"]),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, space and exercise", 4: "Step 4 of 4: Health background"}
