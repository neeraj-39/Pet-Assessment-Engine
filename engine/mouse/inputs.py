"""Input fields for the Pet Parent App health assessment, Animal type: Mouse. United States. Everything is "Proposed" until a vet has reviewed it.

Logic document: Clinical Review Small Mammals 2 v1.0, section 1. Answer lists start from Dr. Anil's rabbit, guinea pig and hamster lists.
"""
from ..exotic import pocket, small
from ..exotic.core import F, FIX_OPTIONS, fix_label, fix_words, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
STEP_TITLES = pocket.STEP_TITLES
dam_asked = pocket.dam_asked(1)                                             # VALIDATE: months of age from which she can be pregnant
CONDITIONS = ["None", "Lung infection", "Mammary or other lump", "Fight wounds", "Mites or lice", "Fur chewing", "Overgrown teeth", "Ringtail", "Arthritis", "Cataracts or blindness", "Not sure"]
SURGERIES = ["None", "Lump removal", "Abscess removal", "Tooth trimming", "Neuter", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Mouse"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of mouse? (type to search; pick Not sure if you don't know)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=6),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing pups?", "single", ["No", "Pregnant or might be", "Nursing pups"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a kitchen scale in grams if you can)", "number", unit_field="weight_unit", min=0.01, max=3000),


    *pocket.concerns(C, urgency.SIGNS),

    F("foods", 3, D, "What does your mouse eat? (pick all that apply)", "multi", ["Pellets or lab blocks", "Seed mix", "Fresh vegetables", "Fruit", "Sugary or fatty treats", "Other"], True),
    F("food_amount", 3, D, "How much dry food a day?", "single", ["About 3-5 g for each mouse", "More, or the bowl is always full", "Not sure"]),
    F("treats", 3, D, "Treats", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"], True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth", "Not sure"]),
    pocket.body_condition(D),
    F("cage_length", 3, D, "Cage length, in inches (one level only)", "number", min=4, max=200),
    F("cage_width", 3, D, "Cage width, in inches (one level only)", "number", min=4, max=200),
    F("group_size", 3, D, "How many mice live in it?", "number", min=1, max=30),
    F("floor", 3, D, "Floor", "single", ["Solid", "Wire or mesh"]),
    F("wheel", 3, D, "Exercise wheel", "single", ["Smooth and solid", "Wire or mesh", "No wheel"]),
    F("vet_rest", 3, D, "Is your mouse on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees mice", "single", ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]),
    F("weighing", 4, H, "How often do you weigh your mouse?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Wire cage with a solid base", "Tank or bin with a mesh lid", "Plastic cage with tubes", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Garage, shed or porch", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 64 and 79°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "mouse"),
    F("company", 4, H, "Does your mouse live with other mice?", "single", ["Yes, females together", "Yes, males together", "Yes, males and females together", "No, lives alone", "Shares with another kind of animal", "Not sure"]),
    F("behaviors", 4, H, "Does your mouse do any of these? (pick all that apply)", "multi", ["None", "Fights", "Chews fur off itself or another mouse", "Runs in circles", "Barely comes out at night", "Tries to escape"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding", "Aspen", "Pine or cedar", "Corncob", "Other or not sure"]),
    F("nesting", 4, H, "Nesting material", "single", ["Yes", "No"]),
    F("chews", 4, H, "Safe things to chew?", "single", ["Yes", "No"]),
    F("spot_clean", 4, H, "Wet bedding and old food removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole cage cleaned", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]),

    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
