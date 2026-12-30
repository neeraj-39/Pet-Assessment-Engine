"""Input fields for the Pet Parent App health assessment, Animal type: Guinea pig. United States. Everything is "Proposed" until a vet has reviewed it."""
from ..exotic.core import F, FIX_OPTIONS, LAST_DONE, fix_label, fix_words, months, older, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from ..exotic import small
from . import urgency

BCS_LABELS = {"Very thin": "Very thin: ribs, hips and spine stand out; the belly is tucked up", "Thin": "Thin: ribs, hips and spine are easy to feel without pressing", "Ideal": "Ideal: hips and spine can be felt but not seen; single ribs can't be felt",
              "Overweight": "Overweight: hips and spine are hard to feel", "Obese": "Obese: hips and spine can't be felt; no clear shape; the belly touches the floor", "Not sure": "Not sure"}


def sow_asked(a):
    """Right after spay status. Any female not known to be spayed, from 1 month: guinea pigs can get pregnant at about 6 weeks."""
    return a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered" and older(1)(a)


P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
CONDITIONS = ["None", "Vitamin C deficiency (scurvy)", "Foot sores (bumblefoot)", "Ringworm", "Lumps or tumors", "Heat stroke", "Eye or nasal discharge", "Dental disease", "Pneumonia or breathing infection", "Bladder stones, sludge or urinary disease", "Skin mites", "Ovarian cysts", "Arthritis", "Not sure"]
SURGERIES = ["None", "Spay or neuter", "Bladder stone removal", "Tooth trimming or extraction", "Lump removal", "Abscess removal", "Ovarian cyst surgery", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Guinea pig"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "Breed (type to search; pick Mixed or unknown if you're not sure)", "breed", required=True),
    F("age", 1, P, "Age", "age", required=True, max_years=14),
    F("sex", 1, P, "Sex", "single", ["Female", "Male"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing pups?", "single", ["No", "Pregnant or might be", "Nursing pups"], show_if=sow_asked),
    F("had_litter", 1, P, "Has she had pups before?", "single", ["Yes", "No", "Not sure"], show_if=lambda a: sow_asked(a) and a.get("breeding_status") == "Pregnant or might be"),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight", "number", required=True, unit_field="weight_unit", min=0.1, max=3000),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a),
      help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    F("hay", 3, D, "Grass hay (such as timothy)", "single", ["Always available", "Some, but it runs out", "Little or none"], True),
    F("alfalfa", 3, D, "Alfalfa hay or alfalfa pellets", "single", ["No", "Yes", "Not sure"]),
    F("vitamin_c", 3, D, "Where does the vitamin C come from? (pick all that apply)", "multi", ["Bell pepper or other vitamin C vegetables every day", "Vitamin C by mouth (tablet or liquid)", "Drops in the water", "Only the pellets", "Nothing special or not sure"], True),
    F("pellet_units", 3, D, "How do you measure pellets? (units)", "single", ["None fed", "tablespoons a day", "cups a day", "Bowl always full"], True),
    F("pellet_quantity", 3, D, "How many pellets a day?", "number", unit_field="pellet_units", min=0, max=32, show_if=lambda a: a.get("pellet_units") in ("tablespoons a day", "cups a day")),
    F("pellet_type", 3, D, "What kind of pellets?", "single", ["Plain guinea pig pellets", "Mix with seeds, nuts or dried fruit", "Rabbit pellets", "Not sure"], show_if=lambda a: a.get("pellet_units") not in (None, "None fed")),
    F("greens", 3, D, "Fresh leafy greens", "single", ["Every day", "A few times a week", "Rarely or never"], True),
    F("treats", 3, D, "Fruit, carrot or shop treats", "single", ["None or rare", "A small piece a few times a week", "Most days"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", small.APPETITE, True),
    F("teeth", 3, D, "Teeth and mouth", "single", small.TEETH),
    F("body_condition", 3, D, "Which description fits best?", "single", list(BCS_LABELS), True, label_fn=lambda a: "Which description fits best?", labels_fn=lambda a: BCS_LABELS, help=small.picture_guide("guinea_pig", "guinea-pig")),
    F("cage_length", 3, D, "Cage floor length, in inches", "number", min=6, max=400),
    F("cage_width", 3, D, "Cage floor width, in inches", "number", min=6, max=400),
    F("pigs", 3, D, "How many guinea pigs live in it?", "number", required=True, min=1, max=20),
    F("floor", 3, D, "Cage floor", "single", ["Solid with soft bedding", "Wire", "Solid with little bedding"]),
    F("floor_time", 3, D, "Supervised time to run outside the cage", "single", ["Every day", "A few times a week", "Rarely or never"], True),
    F("vet_rest", 3, D, "Is your guinea pig on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES, only_female=("Ovarian cysts", "Ovarian cyst surgery")),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees guinea pigs", "single", LAST_DONE),
    F("weighing", 4, H, "How often do you weigh your guinea pig?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("droppings", 4, H, "Droppings lately", "single", small.DROPPINGS),
    F("enclosure", 4, H, "What kind of home?", "single", ["Open pen or panel cage", "Cage with a solid base and wire sides", "Glass tank or closed plastic bin", "Hutch", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Indoors with supervised time outside", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 65 and 75°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "guinea pig"),
    F("company", 4, H, "Company", "single", ["Same-sex pair or group", "Males and females, males neutered", "Males and females, not neutered", "Lives alone", "Shares with a rabbit"]),
    F("behaviors", 4, H, "Does your guinea pig do any of these? (pick all that apply)", "multi", ["None", "Hides most of the day", "Bites or chatters teeth at people", "Fights with cage mates", "Barbers or chews fur", "Chews the bars"]),
    F("hiding_place", 4, H, "Is there a hiding place for each guinea pig?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding or fleece", "Aspen shavings", "Pine or cedar", "Other or not sure"]),
    F("spot_clean", 4, H, "Wet and dirty bedding removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole cage cleaned", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("brushing", 4, H, "Brushing sessions a week", "number", min=0, max=21),
    F("nails", 4, H, "Nails", "single", ["Trimmed in the last 2 months", "Overdue or not sure"]),
    F("foot_check", 4, H, "How often do you check the feet and bottom?", "single", ["Weekly or more", "Monthly", "Rarely or never"]),
    F("skin", 4, H, "Skin, fur, lumps and feet (pick all that apply)", "multi", small.SKIN + ["Red or sore feet", "Rough coat"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", small.EYES),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, space and exercise", 4: "Step 4 of 4: Health background"}
