"""Input fields for the Pet Parent App health assessment, Animal type: Gerbil. United States. Everything is "Proposed" until a vet has reviewed it.

Logic document: Clinical Review Small Mammals 2 v1.0, section 1. Answer lists start from Dr. Anil's rabbit, guinea pig and hamster lists.
"""
from ..exotic import pocket, small
from ..exotic.core import F, FIX_OPTIONS, fix_label, fix_words, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import urgency

P, C, D, H = "Pet profile", "Concerns today", "Feeding, space and exercise", "Health background"
STEP_TITLES = pocket.STEP_TITLES
dam_asked = pocket.dam_asked(2)                                             # VALIDATE: months of age from which she can be pregnant
CONDITIONS = ["None", "Seizures", "Tail injury", "Sore nose", "Scent gland lump", "Other lumps", "Kidney disease", "Ear growth or head tilt", "Cystic ovaries", "Overgrown teeth", "Mites", "Not sure"]
SURGERIES = ["None", "Tail surgery", "Lump removal", "Tooth trimming", "Not sure"]
FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Gerbil"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of gerbil? (type to search; pick Not sure if you don't know)", "breed", required=True),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=9),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True),
    F("spay_neuter", 1, P, "Spay / Neuter status", "single", FIX_OPTIONS, label_fn=fix_label, labels_fn=fix_words, show_if=lambda a: a.get("sex") in ("Female", "Male")),
    F("breeding_status", 1, P, "Is she pregnant (or might be), or nursing pups?", "single", ["No", "Pregnant or might be", "Nursing pups"], show_if=dam_asked),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"], True),
    F("weight_value", 1, P, "Current weight (use a kitchen scale in grams if you can)", "number", unit_field="weight_unit", min=0.01, max=3000),


    *pocket.concerns(C, urgency.SIGNS),

    F("foods", 3, D, "What does your gerbil eat? (pick all that apply)", "multi", ["Pellets or lab blocks", "Seed and pellet mix", "Seeds only", "Fresh vegetables", "Fruit", "Sugary treats", "Other"], True),
    F("food_amount", 3, D, "How much dry food a day?", "single", ["About 5-8 g for each gerbil", "More, or the bowl is always full", "Not sure"]),
    F("treats", 3, D, "Treats: fruit, seeds or shop snacks", "single", ["None or rare", "A little, a few times a week", "Every day"]),
    F("water", 3, D, "Fresh water", "single", ["Always available", "Sometimes runs out"], True),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"], True),
    F("teeth", 3, D, "Teeth and mouth", "single", ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth", "Not sure"]),
    pocket.body_condition(D),
    F("tank_gallons", 3, D, "Tank or cage size, in gallons (length x width x height in inches, divided by 231)", "number", min=1, max=1000),
    F("group_size", 3, D, "How many gerbils live in it?", "number", min=1, max=30),
    F("floor", 3, D, "Floor", "single", ["Solid", "Wire or mesh"]),
    F("wheel", 3, D, "Exercise wheel", "single", ["Solid", "Slatted, wire or mesh", "No wheel"]),
    F("vet_rest", 3, D, "Is your gerbil on vet-ordered rest?", "single", ["No", "Yes"]),

    *small.history(H, CONDITIONS, SURGERIES),
    F("last_vet_visit", 4, H, "Last check-up with a vet who sees gerbils", "single", ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]),
    F("weighing", 4, H, "How often do you weigh your gerbil?", "single", ["Weekly", "Monthly", "Rarely or never"]),
    F("enclosure", 4, H, "What kind of home?", "single", ["Tank with a mesh lid", "Tank with an upper cage", "Wire cage", "Plastic cage with tubes", "Other"]),
    F("living", 4, H, "Indoors or outdoors?", "single", ["Indoors only", "Garage, shed or porch", "Outdoors"]),
    F("room_temp", 4, H, "Does the room stay between 60 and 70°F?", "single", ["Yes", "Gets hotter", "Gets colder", "Not sure"]),
    *small.home(H, "gerbil"),
    F("company", 4, H, "Does your gerbil live with other gerbils?", "single", ["Yes, and they get along", "Yes, and they fight", "No, lives alone", "Shares with another kind of animal", "Not sure"]),
    F("alone_why", 4, H, "Does your gerbil live alone because it fights?", "single", ["Yes", "No"], show_if=lambda a: a.get("company") == "No, lives alone"),
    F("behaviors", 4, H, "Does your gerbil do any of these? (pick all that apply)", "multi", ["None", "Bites", "Chews the bars", "Digs in one corner for hours", "Tries to escape", "Less active than before"]),
    F("hiding_place", 4, H, "Is there a nest box or hiding place?", "single", ["Yes", "No"]),
    F("humidity", 4, H, "Humidity in the room", "single", ["Under 50%", "50% or more", "Not sure"]),
    F("burrow", 4, H, "Bedding depth", "single", ["About a third of the tank or more", "A thin layer"]),
    F("chews", 4, H, "Safe wood or cardboard to chew?", "single", ["Yes", "No"]),
    F("bedding", 4, H, "Bedding", "single", ["Paper bedding", "Aspen", "Pine or cedar", "Corncob", "Other or not sure"]),
    F("sand_bath", 4, H, "Sand bath", "single", ["Every week or more", "Sometimes", "Never"]),
    F("spot_clean", 4, H, "Wet bedding and old food removed", "single", ["Every day", "A few times a week", "Weekly or less"]),
    F("full_clean", 4, H, "Whole tank cleaned", "single", ["Every 1-3 weeks", "Less often"]),
    F("pick_up", 4, H, "How do you pick your gerbil up?", "single", ["Scoop with both hands", "By the tail", "Not handled"]),
    F("nails", 4, H, "Nails", "single", ["Fine", "Overgrown or not sure"]),
    F("skin", 4, H, "Skin, fur and lumps (pick all that apply)", "multi", ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]),
    F("eyes", 4, H, "Eyes (pick all that apply)", "multi", ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]),

    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
