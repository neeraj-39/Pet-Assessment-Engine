"""Input fields for the Pet Parent App health assessment, Animal type: Hamster. United States. Everything is "Proposed" until a vet has reviewed it.

The answer lists for food, teeth, eyes, skin and company come from Dr. Anil's options review (21 November 2026) and his review of Small Mammals v1.0 (29 December 2026).
"""
from ..shared import small
from ..shared.core import F, FIX_OPTIONS, LAST_DONE, fix_label, fix_words, months, older, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

BCS_LABELS = {"Very thin": "Very thin: spine and hip bones stick out", "Thin": "Thin: spine bumps are easy to feel under a thin cover", "Ideal": "Ideal: spine is easy to feel, and hip bones with light pressure",
              "Overweight": "Overweight: you must press to feel the spine and hips", "Obese": "Obese: hip bones can't be felt; the belly drags or bulges at the sides", "Not sure": "Not sure"}


def dam_asked(a):
    """Right after spay status. Any female not known to be spayed, from 1 month: hamsters can breed before 8 weeks of age."""
    return a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered" and older(1)(a)


P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
CONDITIONS = ["None", "Overgrown teeth", "Dental disease", "Cheek pouch impaction", "Sore nose", "Respiratory disease", "Lumps or tumors", "Mites", "Hair loss", "Foot sores", "Diabetes", "Kidney disease", "Not sure"]
SPAY, NEUTER = "Spaying or reproductive tract surgery", "Neutering"
SURGERIES = ["None", "Lump or tumor removal", "Abscess surgery or drainage", "Dental surgery or tooth extraction", "Cheek pouch surgery", "Eye surgery or eye removal", "Limb surgery or amputation", SPAY, NEUTER, "Abdominal surgery", "Not sure"]
ASK = ("name, dose, how often, how long, and whether a vet prescribed it", "product name, amount and reason for use")
FOODS = ["Lab blocks or pellets", "Species-specific complete food", "Seed mix", "Fresh vegetables", "Fruit", "Nuts or sunflower seeds", "Sugary treats", "Other"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Hamster"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of hamster? (type to search; pick Not sure if you don't know)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=5),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing pups?", "single", ["No", "Pregnant or might be", "Nursing pups"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a kitchen scale in grams if you can)", "number", unit_field="weight_unit", min=0.01, max=400),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a),
      help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    F("foods", 3, D, "What does your hamster eat? (pick all that apply)", "multi", FOODS, True),
    F("food_amount", 3, D, "How much dry food a day?", "single", ["About 1 teaspoon or less", "About 1 tablespoon", "More, or the bowl is always full", "Not sure"]),
    F("food_grams", 3, D, "If you weigh it: grams of dry food a day", "number", min=0, max=100),
    F("treats", 3, D, "Treats: fruit, nuts, seeds or shop snacks", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", small.APPETITE, True),
    F("teeth", 3, D, "Teeth and mouth", "single", small.TEETH),
    F("body_condition", 3, D, "Which description fits best?", "single", list(BCS_LABELS), True, label_fn=lambda a: "Which description fits best?", labels_fn=lambda a: BCS_LABELS, help=small.picture_guide("hamster", "hamster")),
    F("cage_length", 3, D, "Cage floor length, in inches (one level only)", "number", min=4, max=120),
    F("cage_width", 3, D, "Cage floor width, in inches (one level only)", "number", min=4, max=120),
    F("floor", 3, D, "Cage floor", "single", ["Solid", "Wire"]),
    F("wheel", 3, D, "Exercise wheel", "single", ["Solid, and big enough to run with a straight back", "Solid, but small", "Wire or mesh", "No wheel"], True),
    F("ball", 3, D, "Exercise ball", "single", ["Never used", "15 minutes or less, watched", "Longer, or not watched"]),
    F("vet_rest", 3, D, "Is your hamster on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES, only_female=(SPAY,), only_male=(NEUTER,), ask=ASK),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees hamsters", "single", LAST_DONE),
    F("weighing", 4, H, "How often do you weigh your hamster?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Wire-sided cage with a solid base", "Tank or bin with a mesh lid", "Plastic cage with tubes", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Garage, shed or porch", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 65 and 79°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "hamster"),
    F("company", 4, H, "Does your hamster live with other hamsters?", "single", ["No, lives alone", "Yes, and they don't fight", "Yes, and they fight", "Shares with another kind of animal", "Not sure"]),
    F("behaviors", 4, H, "Does your hamster do any of these? (pick all that apply)", "multi", ["None", "Bites or lunges", "Chews the cage bars", "Tries to escape", "Barely comes out at night"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("burrow", 4, H, "Bedding depth", "single", ["Several inches, enough to dig tunnels", "A thin layer"]),
    F("chews", 4, H, "Wooden blocks or other safe things to chew?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding", "Aspen shavings", "Pine or cedar", "Corncob", "Fluffy cotton-type nesting", "Other or not sure"]),
    F("spot_clean", 4, H, "Wet bedding and old fresh food removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole cage cleaned", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure", "Broken or bleeding"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", small.SKIN),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", small.EYES),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, space and exercise", 4: "Step 4 of 4: Health background"}
