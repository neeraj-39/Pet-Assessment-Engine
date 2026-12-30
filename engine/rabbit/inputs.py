"""Input fields for the Pet Parent App health assessment, Animal type: Rabbit. United States. Everything is "Proposed" until a vet has reviewed it."""
from ..shared.core import F, FIX_OPTIONS, LAST_DONE, fix_label, fix_words, has, is_, months, older, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from ..shared import small
from . import urgency

BCS_LABELS = {"Very thin": "Very thin: hips, ribs and spine feel very sharp; the rump curves in", "Thin": "Thin: hips, ribs and spine are easy to feel with little cover; the rump is flat", "Ideal": "Ideal: bones are easy to feel but rounded, not sharp; no belly bulge",
              "Overweight": "Overweight: you must press to feel the ribs; the rump is rounded", "Obese": "Obese: ribs can't be felt; the belly sags and the rump bulges out", "Not sure": "Not sure"}


def doe_asked(a):
    """Right after spay status. Any female not known to be spayed, from 4 months. VALIDATE the age."""
    return a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered" and older(4)(a)


P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
CONDITIONS = ["None", "Gut slowdown (stasis)", "Snuffles (breathing infection)", "Uterine or mammary cancer", "Sore hocks", "Weepy eyes", "Ear mites", "Dental disease", "Head tilt or E. cuniculi", "Bladder sludge or stones", "Arthritis", "Skin mites or fleas", "Not sure"]
SURGERIES = ["None", "Spay or neuter", "Abscess removal", "Tooth trimming or extraction", "Lump removal", "Bladder stone removal", "Fracture or spine injury", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Rabbit"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "Breed (type to search; pick Mixed or unknown if you're not sure)", "breed", required=True),
    F("age", 1, P, "Age", "age", required=True, max_years=18),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not sure"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing kits?", "single", ["No", "Pregnant or might be", "Nursing kits"], show_if=doe_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["pounds", "ounces", "grams", "kilograms"], True),
    F("weight_value", 1, P, "Current weight", "number", required=True, unit_field="weight_unit", min=0.1, max=10000),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a),
      help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    F("hay", 3, D, "Hay", "single", ["Always available", "Some, but it runs out", "Little or none"], True),
    F("hay_type", 3, D, "What kind of hay?", "single", ["Grass hay (timothy, orchard, meadow)", "Alfalfa hay", "A mix of both", "Not sure"], show_if=is_("hay", "Always available", "Some, but it runs out")),
    F("pellet_units", 3, D, "How do you measure pellets? (units)", "single", ["None fed", "cups a day", "tablespoons a day", "grams a day", "Bowl always full"], True),
    F("pellet_quantity", 3, D, "How many pellets a day?", "number", unit_field="pellet_units", min=0, max=500, show_if=is_("pellet_units", "cups a day", "tablespoons a day", "grams a day")),
    F("pellet_type", 3, D, "What kind of pellets?", "single", ["Plain, timothy-based", "Plain, alfalfa-based", "Mix with seeds, corn or dried fruit", "Not sure"], show_if=lambda a: a.get("pellet_units") not in (None, "None fed")),
    F("greens", 3, D, "Fresh leafy greens", "single", ["Every day", "A few times a week", "Rarely or never"], True),
    F("treats", 3, D, "Treats", "single", ["None or rare", "A little fruit some days", "Sweet or starchy treats most days"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", small.APPETITE, True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth", "Broken teeth", "Not sure"]),
    F("body_condition", 3, D, "Which description fits best?", "single", list(BCS_LABELS), True, label_fn=lambda a: "Which description fits best?", labels_fn=lambda a: BCS_LABELS, help=small.picture_guide("rabbit", "rabbit")),
    F("housing", 3, D, "Where does your rabbit live most of the day?", "single", ["Free-roam room or rooms", "Large pen", "Cage with time out", "Cage most of the day", "Outdoor hutch"], True),
    F("floor", 3, D, "Floor under the feet", "single", ["Solid with soft cover", "Hard and smooth", "Wire", "Mixed flooring"]),
    F("run_space", 3, D, "Can your rabbit hop, run, stretch out and stand upright whenever it wants?", "single", ["Yes, all day", "Only part of the day", "Rarely or never"], True),
    F("vet_rest", 3, D, "Is your rabbit on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES, only_female=("Uterine or mammary cancer",)),
    F("vac_rhd", 4, H, "RHDV2 vaccine", "single", ["Up to date", "Overdue", "Never given", "Not sure"]),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees rabbits", "single", LAST_DONE),
    F("flea_prevention", 4, H, "Flea and tick prevention", "single", ["Yes", "No", "Not sure"], help="Only use products your vet approves. Fipronil can kill rabbits."),
    F("flea_product", 4, H, "Which flea or tick product, and when was it last given?", "text", show_if=is_("flea_prevention", "Yes"), help="Fipronil can kill rabbits."),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Indoors with supervised time outside", "Outdoors"]),
    F("droppings", 4, H, "Droppings lately", "single", ["Normal", "Fewer or smaller", "None in 12 hours", "Soft and stuck to the bottom"]),
    *small.home(H, "rabbit"),
    F("company", 4, H, "Company", "single", ["Bonded rabbit friend", "Other rabbits, kept apart", "No other rabbit", "Shares with a guinea pig"]),
    F("behaviors", 4, H, "Does your rabbit do any of these? (pick all that apply)", "multi", ["None", "Chews wires or furniture", "Bites, lunges or growls", "Sprays or mounts", "Hides most of the day", "Thumps or panics often", "Pees or poops outside the box"]),
    F("hiding_place", 4, H, "Is there a hiding place with two exits?", "single", ["Yes", "No"]),
    F("litter_type", 4, H, "Litter in the box", "single", ["Paper or hay", "Wood shavings", "Clay or clumping litter", "No litter box"]),
    F("litter_cleaning", 4, H, "Litter box or hutch corner cleaned", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("brushing", 4, H, "Brushing sessions a week", "number", min=0, max=21),
    F("nails", 4, H, "Nails", "single", ["Trimmed in the last 2 months", "Overdue or not sure", "Overgrown", "Broken or bleeding"]),
    F("bottom_check", 4, H, "How often do you check the bottom and feet?", "single", ["Every day", "Weekly", "Rarely or never"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", small.SKIN + ["Sore or bare heels"]),
    F("ears", 4, H, "Ears (pick all that apply)", "multi", ["Healthy / clean", "Mild wax build-up", "Bad odor", "Redness or irritation", "Discharge", "Head shaking or scratching", urgency.EAR_TILT, "Not sure"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", small.EYES),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, space and exercise", 4: "Step 4 of 4: Health background"}
