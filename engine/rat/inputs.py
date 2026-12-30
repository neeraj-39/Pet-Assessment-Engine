"""Input fields for the Pet Parent App health assessment, Animal type: Rat. United States. Everything is "Proposed" until a vet has reviewed it.

Logic document: Clinical Review Small Mammals 2 v1.0, section 1. Answer lists start from Dr. Anil's rabbit, guinea pig and hamster lists.
"""
from ..shared import pocket, small
from ..shared.core import F, FIX_OPTIONS, fix_label, fix_words, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
STEP_TITLES = pocket.STEP_TITLES
dam_asked = pocket.dam_asked(1)                                             # VALIDATE: months of age from which she can be pregnant
CONDITIONS = ["None", "Lung disease or mycoplasma", "Mammary lump", "Other lumps", "Pituitary tumor", "Kidney disease", "Bladder stones", "Weak back legs", "Ear infection or head tilt", "Foot sores", "Mites or lice", "Overgrown teeth", "Not sure"]
SURGERIES = ["None", "Spay or neuter", "Lump removal", "Abscess removal", "Tooth trimming", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Rat"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of rat? (type to search; pick Not sure if you don't know)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=8),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing pups?", "single", ["No", "Pregnant or might be", "Nursing pups"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a kitchen scale in grams if you can)", "number", unit_field="weight_unit", min=0.01, max=3000),


    *pocket.concerns(C, urgency.SIGNS),

    F("foods", 3, D, "What does your rat eat? (pick all that apply)", "multi", ["Pellets or lab blocks", "Seed mix", "Fresh vegetables", "Fruit", "Table food", "Sugary or fatty treats", "Other"], True),
    F("food_amount", 3, D, "How much dry food a day?", "single", ["Measured, about 15-20 g for an adult", "More, or the bowl is always full", "Not sure"]),
    F("treats", 3, D, "Treats", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"], True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth", "Not sure"]),
    pocket.body_condition(D),
    F("cage_length", 3, D, "Cage length, in inches", "number", min=4, max=200),
    F("cage_width", 3, D, "Cage width, in inches", "number", min=4, max=200),
    F("cage_height", 3, D, "Cage height, in inches", "number", min=4, max=200),
    F("group_size", 3, D, "How many rats live in it?", "number", min=1, max=30),
    F("floor", 3, D, "Floor", "single", ["Solid", "Wire or mesh"]),
    F("wheel", 3, D, "Exercise wheel", "single", ["Smooth, at least 12 inches", "Smooth, but smaller", "Wire or mesh", "No wheel"]),
    F("out_minutes", 3, D, "Minutes a day out of the cage, watched", "number", min=0, max=1440),
    F("vet_rest", 3, D, "Is your rat on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees rats", "single", ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]),
    F("weighing", 4, H, "How often do you weigh your rat?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Wire cage with several levels and solid floors", "Single-level wire cage", "Glass tank or plastic bin", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Garage, shed or porch", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 64 and 79°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "rat"),
    F("company", 4, H, "Does your rat live with other rats?", "single", ["Yes, and they get along", "Yes, and they fight", "No, lives alone", "Shares with another kind of animal", "Not sure"]),
    F("behaviors", 4, H, "Does your rat do any of these? (pick all that apply)", "multi", ["None", "Bites", "Pulls out its own or another rat's fur", "Hides most of the night", "Less active than before", "Chews the bars"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding", "Aspen or other wood shavings", "Pine or cedar", "Corncob", "Other or not sure"]),
    F("chews", 4, H, "Safe things to chew?", "single", ["Yes", "No"]),
    F("spot_clean", 4, H, "Wet bedding and old food removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole cage cleaned", "single", ["Every week", "Every 2 weeks", "Less often"]),
    F("smoke", 4, H, "Does anyone at home smoke, or use sprays near the cage?", "single", ["No", "Yes"]),
    F("ears", 4, H, "Ears (pick all that apply)", "multi", ["Healthy / clean", "Wax or discharge", "Scabs", "Head shaking or scratching", "Head tilt or balance problems", "Not sure"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]),

    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
