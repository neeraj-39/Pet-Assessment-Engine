"""Input fields for the Pet Parent App health assessment, Animal type: Fish (home aquarium and pond fish, freshwater and saltwater). United States. Everything is "Proposed" until a vet has reviewed it."""
from ..exotic.core import F, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import mapping, urgency

BCS_LABELS = {"Thin": "Thin: belly sunken in, or the head looks too big for the body", "Ideal": "Normal: belly gently rounded, smooth sides", "Overweight": "Very round: belly bulges when seen from above or the front", "Not sure": "Not sure"}
P, C, D, H = "Fish and tank profile", "Concerns today", "Water, food and space", "Health background"
CONDITIONS = ["None", "Ich (white spot)", "Velvet", "Fin rot or bacterial infection", "Fungus or cotton-like patches", "Dropsy (pinecone scales)", "Swim bladder trouble", "Lymphocystis (wart-like growths)", "Fish tuberculosis (Mycobacterium)", "Koi herpesvirus", "Not sure"]
TANK_AGE = ["Under 6 weeks", "6 weeks to 6 months", "Over 6 months"]


def salt(a):
    return mapping.row(a)["water"] == "Saltwater"


def school(a):
    return mapping.row(a)["school"] == "yes"


FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Fish"], True),
    F("pet_name", 1, P, "Fish's name (or a name for the tank)", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("breed", 1, P, "What kind of fish? (type to search; pick the fish you're worried about, or the main one)", "breed", required=True),
    F("age", 1, P, "Age, or how long you've had it (your best guess is fine)", "age", required=True, max_years=70),
    F("housing", 1, P, "Where does it live?", "single", ["Tank at home", "Bowl or small desktop tank", "Outdoor pond"], True),
    F("tank_gallons", 1, P, "Tank or pond size, in gallons", "number", min=0.1, max=50000),
    F("tank_age", 1, P, "How long has the tank or pond been running?", "single", TANK_AGE, True),
    F("fish_count", 1, P, "How many fish live in it?", "number", min=1, max=500),
    F("fish_inches", 1, P, "All the fish added together, about how many inches? (example: six 1-inch fish = 6)", "number", min=0.5, max=2000),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a), help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    F("temp_f", 3, D, "Water temperature today, in °F", "number", min=32, max=110),
    F("last_test", 3, D, "When did you last test the water?", "single", ["Within a week", "Within a month", "Over a month ago", "Never"], True),
    F("ammonia", 3, D, "Last ammonia reading, in mg/L or ppm", "single", mapping.AMMONIA, show_if=lambda a: a.get("last_test") != "Never"),
    F("nitrite", 3, D, "Last nitrite reading", "single", ["0", "Above 0", "Don't know"], show_if=lambda a: a.get("last_test") != "Never"),
    F("nitrate", 3, D, "Last nitrate reading, in mg/L or ppm", "single", mapping.NITRATE, show_if=lambda a: a.get("last_test") != "Never"),
    F("ph", 3, D, "Last pH reading", "number", min=4, max=10, show_if=lambda a: a.get("last_test") != "Never"),
    F("gravity", 3, D, "Salt level (specific gravity, such as 1.023)", "number", min=1.0, max=1.04, show_if=salt),
    F("foods", 3, D, "What do you feed? (pick all that apply)", "multi", ["Flakes", "Pellets", "Sinking wafers", "Frozen or freeze-dried food", "Live food", "Vegetables or seaweed", "Other"]),
    F("variety", 3, D, "Does the food change through the week?", "single", ["Yes, several kinds", "Always the same food"]),
    F("feeds", 3, D, "How often do you feed?", "single", ["Every few days", "Once a day", "2 or 3 times a day", "4 or more times a day"], True),
    F("leftovers", 3, D, "Do the fish finish the food within 2 minutes?", "single", ["Yes", "Often some left"], True),
    F("food_age", 3, D, "How long has the dry food been open?", "single", ["Under 2 months", "Over 2 months", "Not sure"]),
    F("appetite", 3, D, "Appetite", "single", ["Normal", "Eating less", "Not eating"], True),
    F("body_condition", 3, D, "Look at the fish from the front and from above. Which fits best?", "single", list(BCS_LABELS), True, label_fn=lambda a: "Look at the fish from the front and from above. Which fits best?", labels_fn=lambda a: BCS_LABELS),
    F("vet_rest", 3, D, "Is this fish in a hospital tank or under treatment from a vet?", "single", ["No", "Yes"]),

    F("filter", 4, H, "Filter", "single", ["Yes, running all day and night", "Yes, but switched off at times", mapping.NO_FILTER]),
    F("heater", 4, H, "Heater with a thermostat", "single", ["Yes", "No"]),
    F("change_every", 4, H, "How often do you change part of the water?", "single", ["Every week", "Every 2 weeks", "Every month", "Less often than monthly", "Never, only topped up"]),
    F("change_share", 4, H, "How much do you change each time?", "single", ["Under 10%", "10-25%", "26-50%", "More than half", "All of it"], show_if=lambda a: a.get("change_every") != "Never, only topped up"),
    F("conditioner", 4, H, "Do you treat tap water with a water conditioner (dechlorinator)?", "single", ["Always", "Sometimes", "No", "I don't use tap water"]),
    F("quarantine", 4, H, "Do you keep new fish in a separate tank first?", "single", ["Yes, 30 days or more", "Yes, but under 30 days", "No", "I never add fish"]),
    F("new_fish", 4, H, "Any new fish in the last 30 days?", "single", ["No", "Yes, in a separate tank", "Yes, straight into this tank"]),
    F("deaths", 4, H, "Did any fish die in the last 30 days?", "single", ["No", "One", "Two or more"]),
    F("conditions", 4, H, "Illness in this tank now or in the past (pick all that apply)", "multi", CONDITIONS, options_fn=lambda a: [x for x in CONDITIONS if x != "Koi herpesvirus" or mapping.row(a)["breed"] in ("Koi", "Other or mixed freshwater fish")], allow_other=True),
    F("medications", 4, H, "Medicines or water treatments now (comma-separated)", "textlist"),
    F("otc_antibiotics", 4, H, "Have you used antibiotics from a store or website, without a vet?", "single", ["No", "Yes"]),
    F("condition_notes", 4, H, "Anything else in the past we should know?", "text"),
    F("fish_vet", 4, H, "Do you have a vet who treats fish?", "single", ["Yes", "No"]),
    F("same_kind", 4, H, "How many of this same kind live together?", "number", min=1, max=500, show_if=school),
    F("company", 4, H, "Tank mates", "single", ["Lives alone", "Only its own kind", "Several kinds together"]),
    F("hiding", 4, H, "Plants, caves or rocks to hide in?", "single", ["Yes, plenty", "A few", "No"]),
    F("light", 4, H, "Lights", "single", ["On by day, off at night", "Lights on all day and night", "No tank light"]),
    F("sun", 4, H, "Does direct sun fall on the tank?", "single", ["No", "Yes"], show_if=lambda a: a.get("housing") != "Outdoor pond"),
    F("behaviors", 4, H, "Does your fish do any of these? (pick all that apply)", "multi", ["None", "Chased or nipped by other fish", "Chases other fish", "Swims up and down the glass for hours", "Hides most of the day"]),
    F("zoanthids", 4, H, "Any zoanthid or button polyp corals in the tank?", "single", ["No", "Yes", "Not sure"], show_if=salt),
    F("gloves", 4, H, "Do you wear gloves when you clean the tank?", "single", ["Always", "Sometimes", "Never"]),
    F("household", 4, H, "Anyone at home who needs extra care around animals? (pick all that apply)", "multi", ["None of these", "Children under 5", "Adults over 65", "Someone pregnant", "Someone with a weakened immune system"]),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Fish and tank profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Water, food and space", 4: "Step 4 of 4: Health background"}
