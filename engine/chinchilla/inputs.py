"""Input fields for the Pet Parent App health assessment, Animal type: Chinchilla. United States. Everything is "Proposed" until a vet has reviewed it.

Logic document: Clinical Review Small Mammals 2 v1.0, section 1. Answer lists start from Dr. Anil's rabbit, guinea pig and hamster lists.
"""
from ..shared import pocket, small
from ..shared.core import F, FIX_OPTIONS, fix_label, fix_words, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
STEP_TITLES = pocket.STEP_TITLES
dam_asked = pocket.dam_asked(2)                                             # VALIDATE: months of age from which she can be pregnant
CONDITIONS = ["None", "Dental disease", "Gut slowdown (stasis)", "Bloat", "Heatstroke", "Hair ring (males)", "Ringworm", "Fur chewing", "Foot sores", "Broken leg", "Eye trouble", "Bladder stones", "Heart murmur", "Not sure"]
SURGERIES = ["None", "Spay or neuter", "Tooth trimming or extraction", "Abscess removal", "Fracture repair or amputation", "Not sure"]
HAIR_RING = "Hair ring (males)"
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Chinchilla"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of chinchilla? (type to search; pick Not sure if you don't know)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=30),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing kits?", "single", ["No", "Pregnant or might be", "Nursing kits"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a kitchen scale in grams if you can)", "number", unit_field="weight_unit", min=0.01, max=3000),


    *pocket.concerns(C, urgency.SIGNS),

    F("hay", 3, D, "Hay", "single", ["Always available", "Some, but it runs out", "Little or none"], True),
    F("hay_type", 3, D, "What kind of hay?", "single", ["Grass hay (timothy, orchard, meadow)", "Alfalfa hay", "A mix of both", "Not sure"]),
    F("pellets", 3, D, "Pellets a day", "single", ["None", "1-2 tablespoons", "More, or the bowl is always full", "Not sure"]),
    F("pellet_type", 3, D, "What kind of pellets?", "single", ["Plain chinchilla pellets", "Rabbit or guinea pig pellets", "Mix with seeds, nuts or dried fruit", "Not sure"]),
    F("greens", 3, D, "Fresh leafy greens", "single", ["Every day", "A few times a week", "Rarely or never"]),
    F("treats", 3, D, "Treats: fruit, nuts, seeds, raisins or yogurt drops", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"], True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth", "Not sure"]),
    pocket.body_condition(D),
    F("cage_type", 3, D, "Cage", "single", ["Large, with several levels", "Large, one level", "Small: can't hop a few steps"]),
    F("floor", 3, D, "Resting area", "single", ["Solid floor or solid shelves", "Wire only"]),
    F("wheel", 3, D, "Exercise wheel", "single", ["Solid, 15 inches or more", "Solid, but smaller", "Wire or mesh", "No wheel"]),
    F("ball", 3, D, "Exercise ball", "single", ["Never used", "Used"]),
    F("out_minutes", 3, D, "Minutes a day out of the cage, watched", "number", min=0, max=1440),
    F("vet_rest", 3, D, "Is your chinchilla on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES, only_male=(HAIR_RING,)),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees chinchillas", "single", ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]),
    F("weighing", 4, H, "How often do you weigh your chinchilla?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Multi-level wire cage", "Single-level cage", "Wooden cage", "Free-roam room", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Garage, shed or porch", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 55 and 68°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "chinchilla"),
    F("company", 4, H, "Does your chinchilla live with other chinchillas?", "single", ["Yes, and they get along", "Yes, and they fight", "No, lives alone", "Shares with a rabbit or another animal", "Not sure"]),
    F("behaviors", 4, H, "Does your chinchilla do any of these? (pick all that apply)", "multi", ["None", "Chews its own or another's fur", "Bites", "Repeats the same movement for hours", "Hides most of the night", "Less active than before"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("dust_bath", 4, H, "Dust baths", "single", ["2-3 times a week or more", "Once a week", "Rarely or never", "Dust stays in the cage all the time"]),
    F("droppings", 4, H, "Droppings lately", "single", ["Normal", "Fewer or smaller", "None in 12 hours", "Soft"]),
    F("chews", 4, H, "Wooden blocks or safe branches to chew?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding", "Kiln-dried pine", "Cedar or fresh pine", "Wood chips", "Other or not sure"]),
    F("spot_clean", 4, H, "Wet bedding and old food removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole cage cleaned", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("hair_ring", 4, H, "Males: checked for a hair ring", "single", ["In the last 3 months", "Longer ago", "Never or not sure"], show_if=lambda a: a.get("sex") != "Female"),
    F("ears", 4, H, "Ears (pick all that apply)", "multi", ["Healthy / clean", "Red or hot", "Wax or discharge", "Head shaking or scratching", "Head tilt or balance problems", "Not sure"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]),

    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
