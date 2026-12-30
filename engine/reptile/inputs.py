"""Input fields for the Pet Parent App health assessment, Animal type: Reptile. United States. Everything is "Proposed" until a vet has reviewed it.

The owner first picks the group (snake, lizard, or turtle or tortoise), then the kind from a list of popular US pets. Every later question,
and every option list, follows that group: a snake is never asked about calcium powder or its shell, a turtle never about shedding.
"""
from ..exotic.core import F, LAST_DONE, options, visible  # noqa: F401 (options, visible: used by the shared intake)
from . import mapping, urgency

P, C, D, H = "Pet profile", "Concerns today", "Food, home and heat", "Health background"


def fam(a):
    return mapping.family(a)


def grp(a):
    return mapping.group(a)


def kind(a):
    return mapping.row(a)["breed"]


def is_(*fams):
    return lambda a: fam(a) in fams


def water_turtle(a):
    return grp(a) == "Aquatic turtle"


def land_turtle(a):
    return grp(a) in ("Tortoise", "Box turtle")


def measured(a):
    return a.get("thermometer") not in (None, "I don't measure")


def bulb(a):
    return a.get("uvb") == "UVB tube or bulb"


def by(table):
    """Options or labels chosen by group: snake, lizard, water turtle or land turtle."""
    return lambda a: table["water" if water_turtle(a) else "land" if land_turtle(a) else fam(a)]


BCS = {
    "snake": {"Thin": "Thin: you can see the backbone and ribs; the body looks pointed on top", "Ideal": "Just right: smooth, rounded body; you can feel the backbone but not see it", "Overweight": "Chubby: skin shows between the scales, or it bulges at the sides", "Not sure": "Not sure"},
    "lizard": {"Thin": "Thin: you can see the hip bones and backbone; skinny tail; belly looks sunken", "Ideal": "Just right: smooth, rounded body; plump, firm tail base", "Overweight": "Chubby: fat rolls behind the front legs, belly touches the ground, very fat tail", "Not sure": "Not sure"},
    "turtle": {"Thin": "Thin: skinny neck and legs, loose skin, feels light for its size", "Ideal": "Just right: full, firm legs and neck; it can pull in all the way", "Overweight": "Chubby: fat bulges out around the legs, so it can't pull in all the way", "Not sure": "Not sure"}}
FOODS = {
    "snake": ["Frozen-thawed mice", "Frozen-thawed rats", "Live mice or rats", "Chicks or quail", "Earthworms", "Fish"],
    "lizard": ["Live insects", "Leafy greens and vegetables", "Fruit", "Pellets", "Powdered gecko diet", "Frozen-thawed mice"],
    "water": ["Turtle pellets", "Leafy greens", "Water plants", "Feeder fish", "Insects or worms", "Fruit"],
    "land": ["Leafy greens and weeds", "Grass or hay", "Other vegetables", "Fruit", "Tortoise pellets", "Insects or worms"]}
PLANTS = ("Leafy greens and vegetables", "Leafy greens", "Water plants", "Leafy greens and weeds", "Grass or hay", "Other vegetables")
INSECTS = ["Crickets", "Dubia or other roaches", "Black soldier fly larvae", "Mealworms or superworms", "Hornworms or silkworms", "Waxworms", "Wild-caught bugs"]
CALCIUM = {"lizard": ["Every or most feedings", "Once or twice a week", "Rarely or never", "Not sure"], "water": ["Calcium powder on food", "Cuttlebone to nibble", "Both", "Neither", "Not sure"],
           "land": ["Calcium powder on food", "Cuttlebone to nibble", "Both", "Neither", "Not sure"]}
WATER = {"snake": ["Clean bowl daily, big enough to soak in", "Clean bowl daily, too small to soak in", "Changed less than daily", "No water bowl"],
         "lizard": ["Clean bowl every day", "Less than daily", "No water bowl"],
         "chameleon": ["Misting or a dripper several times a day", "Misted once a day or less", "Water bowl only"],
         "land": ["Shallow dish to soak in, cleaned daily", "Dish too small to soak in", "Regular soaks, no dish", "No water dish"]}
APPETITE = {"snake": ["Eats every meal offered", "Skips some meals", "Refusing food"], "other": ["Normal", "Eating less", "Refusing food"]}
LENGTH = {"lizard": "About how long is it from nose to tail tip, in inches? (a guess is fine)", "turtle": "How long is its top shell, front to back, in inches? (a guess is fine)"}
HEAT = {"snake": ["Lamp or ceramic heater on a thermostat", "Heat mat with a thermostat", "Heat mat with no thermostat", "Heat rock", "No heat source"],
        "lizard": ["Basking lamp on a thermostat or timer", "Ceramic heater on a thermostat", "Heat mat with a thermostat", "Heat mat with no thermostat", "Heat rock", "No heat source"],
        "land": ["Basking lamp on a thermostat or timer", "Ceramic heater on a thermostat", "Heat mat with a thermostat", "Heat mat with no thermostat", "Heat rock", "No heat source"],
        "water": ["Basking lamp over the dock, on a timer", "Basking lamp over the dock, always on", "No basking lamp"]}
HIDES = {"snake": ["One on the warm side and one on the cool side", "Only one", "None"], "lizard": ["One on the warm side and one on the cool side", "Only one", "None"],
         "land": ["One on the warm side and one on the cool side", "Only one", "None"], "water": ["A cave, plants or decor to hide in", "None"]}
CLIMB = {"snake": "Does it have branches or decor to climb on?", "lizard": "Does it have branches, rocks or ledges to climb on?", "land": "Does it have deep bedding, logs or rocks to dig or push under?"}
BEHAVIORS = {
    "snake": ["None", "Strikes or bites", "Hisses or balls up when handled", "Pushes on the lid or glass", "Hides all the time", "Soaks in the water bowl all the time", "Yawns or holds its mouth open often"],
    "lizard": ["None", "Rubs its nose or runs at the glass", "Hides all the time", "Bites or whips its tail", "Stays dark or puffs up often", "Digs and seems restless", "Eats its bedding"],
    "water": ["None", "Bites", "Scratches or paces at the glass", "Hides all the time", "Basks all day and won't go in the water", "Eats bedding or gravel"],
    "land": ["None", "Bites", "Scratches or paces at the walls", "Hides all the time", "Digs and seems restless", "Eats bedding or gravel"]}
SUBSTRATE = {
    "snake": ["Aspen shavings", "Cypress mulch or coco fiber", "Paper or reptile carpet", "Bioactive soil mix", "Sand", "Pine or cedar shavings"],
    "lizard": ["Paper, tile or reptile carpet", "Soil or a soil-sand mix", "Coco fiber, bark or cypress", "Bioactive soil mix", "Sand", "Calcium sand, walnut shell or corncob"],
    "land": ["Soil or topsoil mix", "Coco fiber or cypress mulch", "Grass hay", "Aspen", "Sand", "Pine or cedar shavings", "Walnut shell or corncob"],
    "water": ["Bare floor", "Large rocks, too big to swallow", "Small gravel", "Sand"]}
SHED = {"snake": ["Came off in one piece", "Came off in pieces, but all of it", "Some skin stuck (eye caps or tail tip)", "Not sure"], "lizard": ["All came off easily", "Some skin stuck (toes or tail tip)", "Not sure"]}
SHELL = ["Smooth and hard", "Bumpy, pyramid-shaped plates", "Soft spots", "Pits, white patches or a bad smell"]
CONDITIONS = {
    "snake": ["None", "Breathing infection", "Mouth rot", "Mites", "Stuck shed or eye caps", "Scale rot or blisters", "Bringing up meals", "Inclusion body disease", "Parasites", "Burns", "Egg binding", "Not sure"],
    "lizard": ["None", "Metabolic bone disease", "Breathing infection", "Mouth rot", "Parasites", "Swallowed bedding (impaction)", "Stuck shed", "Tail loss", "Egg binding", "Burns", "Not sure"],
    "turtle": ["None", "Shell rot", "Soft shell (bone disease)", "Eye or ear infection", "Vitamin A deficiency", "Breathing infection", "Parasites", "Egg binding", "Prolapse", "Pyramiding", "Not sure"]}
SURGERIES = {"snake": ["None", "Egg removal", "Prolapse repair", "Abscess removal", "Wound repair", "Not sure"], "lizard": ["None", "Egg removal", "Prolapse repair", "Abscess removal", "Tail or toe loss", "Fracture repair", "Not sure"],
             "turtle": ["None", "Egg removal", "Prolapse repair", "Abscess removal (often ears)", "Shell repair", "Not sure"]}


def no_male(opts, a):
    return [x for x in opts if not (x in ("Egg binding", "Egg removal") and a.get("sex") == "Male")]


def water_opts(a):
    return WATER["chameleon"] if "chameleon" in kind(a).lower() else WATER["land"] if land_turtle(a) else WATER[fam(a)]


def has_plants(a):
    return mapping.row(a)["diet"] in ("Omnivore", "Herbivore") and fam(a) != "snake"


def other_kind(a):
    return kind(a).startswith("Other")


FIELDS = [
    F("species", 1, P, "Animal type", "single", ["Reptile"], True),
    F("pet_name", 1, P, "Pet name", "text", required=True),
    F("owner_name", 1, P, "Owner name", "text"),
    F("reptile_group", 1, P, "What type of reptile?", "single", list(mapping.GROUPS), True),
    F("breed", 1, P, "Which kind?", "single", mapping.kinds(None), True, options_fn=lambda a: mapping.kinds(a.get("reptile_group")),
      label_fn=lambda a: {"Snake": "Which snake?", "Lizard": "Which lizard?"}.get(a.get("reptile_group"), "Which turtle or tortoise?"), labels_fn=lambda a: {}),
    F("breed_other", 1, P, "What kind is it? (type the name)", "text", show_if=other_kind),
    F("age", 1, P, "Age (your best guess is fine)", "age", required=True, max_years=100),
    F("sex", 1, P, "Sex", "single", ["Female", "Male", "Not known"], True, help="In many reptiles only a vet can tell."),
    F("eggs", 1, P, "Is she carrying eggs, or has she laid eggs in the last month?", "single", ["No", "Carrying eggs, or digging to lay", "Laid eggs in the last month", "Not sure"], show_if=lambda a: a.get("sex") != "Male",
      help="Many female reptiles lay eggs without a male."),
    F("length_ft", 1, P, "About how long is it from nose to tail tip, in feet? (a guess is fine, such as 4.5)", "number", min=0.3, max=25, show_if=is_("snake")),
    F("length_in", 1, P, "Length, in inches", "number", min=0.5, max=80, show_if=is_("lizard", "turtle"), label_fn=lambda a: LENGTH.get(fam(a), "Length, in inches"), labels_fn=lambda a: {}),
    F("weight_unit", 1, P, "What unit is the weight in?", "single", ["grams", "ounces", "pounds", "kilograms"]),
    F("weight_value", 1, P, "Current weight (a kitchen scale in grams works well)", "number", unit_field="weight_unit", min=0.1, max=250000, show_if=lambda a: bool(a.get("weight_unit"))),

    F("concerns", 2, C, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + urgency.SIGNS.all, True, options_fn=lambda a: ["None"] + urgency.SIGNS.for_(a), help="Signs marked as an emergency stop the assessment so you can get help first."),
    F("concerns_other", 2, C, "Anything else worrying you? (type it, optional)", "text"),

    # food: each group has its own list
    F("foods", 3, D, "What do you feed? (pick all that apply)", "multi", FOODS["lizard"], options_fn=by(FOODS), allow_other=True),
    F("insects", 3, D, "Which insects? (pick all that apply)", "multi", INSECTS, allow_other=True, show_if=lambda a: "Live insects" in (a.get("foods") or []) or "Insects or worms" in (a.get("foods") or [])),
    F("live_prey", 3, D, "When you give a live mouse or rat, do you stay and watch until it's eaten?", "single", ["I watch until it is eaten", "Left in the enclosure"], True, labels={"I watch until it is eaten": "Yes, I watch until it's eaten", "Left in the enclosure": "No, I leave it in the enclosure"}, show_if=lambda a: "Live mice or rats" in (a.get("foods") or [])),
    F("prey_size", 3, D, "How big is each mouse or rat compared with the widest part of your snake's body?", "single", ["About the same or a little smaller", "Clearly bigger", "Not sure"], show_if=is_("snake")),
    F("feed_every", 3, D, "How often do you feed it?", "single", ["Every few days", "About once a week", "Every 2 weeks", "Every 3-4 weeks or less often"], show_if=is_("snake"), allow_other=True),
    F("feed_where", 3, D, "Where do you feed it?", "single", ["In a separate tub", "In its enclosure, on paper or a dish", "In its enclosure, on loose bedding"], show_if=is_("snake")),
    F("greens", 3, D, "How often does it get fresh greens or vegetables?", "single", ["Every day", "A few times a week", "Rarely or never"], True, show_if=has_plants, allow_other=True),
    F("gutload", 3, D, "Do you gut-load the insects? (feed them veggies or insect food for a day before giving them to your pet)", "single", ["Yes", "Sometimes", "No", "Not sure what this means"], show_if=lambda a: "Live insects" in (a.get("foods") or [])),
    F("calcium", 3, D, "How does it get calcium?", "single", CALCIUM["lizard"], show_if=is_("lizard", "turtle"), options_fn=by(dict(CALCIUM, snake=[])), allow_other=True,
      label_fn=lambda a: "How often do you dust its food with calcium powder?" if fam(a) == "lizard" else "How does it get calcium?", labels_fn=lambda a: {}),
    F("multivitamin", 3, D, "How often do you add a reptile vitamin powder to its food?", "single", ["Once or twice a week", "Rarely or never", "Not sure"], show_if=is_("lizard", "turtle"), allow_other=True),
    F("water", 3, D, "How does it get drinking water?", "single", WATER["lizard"], True, show_if=lambda a: not water_turtle(a), options_fn=water_opts, allow_other=True),
    F("appetite", 3, D, "How is its appetite?", "single", APPETITE["other"], True, options_fn=lambda a: APPETITE["snake" if fam(a) == "snake" else "other"]),
    F("refusing_for", 3, D, "For how long has it refused food?", "single", ["Under 2 weeks", "2-4 weeks", "Over a month"], True, allow_other=True, show_if=lambda a: a.get("appetite") == "Refusing food"),
    F("weight_change", 3, D, "Has its weight changed in the last month?", "single", ["Steady", "Losing weight", "Gaining weight", "Not known"]),
    F("body_condition", 3, D, "Which description fits best?", "single", list(BCS["lizard"]), True, options_fn=lambda a: list(BCS[fam(a)]), label_fn=lambda a: "Look at it from above and from the side. Which fits best?", labels_fn=lambda a: BCS[fam(a)]),
    F("brumation", 3, D, "Is it in its winter rest (brumation) right now? (sleeping most of the time and not eating in the cool months)", "single", ["No", "Yes, and a vet checked it first", "Yes, without a vet check"]),

    # home: each group has its own enclosure question
    F("enclosure", 3, D, "How long is its enclosure, measured inside from left to right?", "single", list(mapping.ENCLOSURE) + ["Not sure"], True, show_if=is_("snake", "lizard"), help="A tape measure helps. Most tanks are labeled in gallons; the sizes below give both."),
    F("height_in", 3, D, "How tall is the enclosure inside, in inches? (a guess is fine)", "number", min=4, max=200, show_if=lambda a: mapping.row(a)["arboreal"] == "yes"),
    F("land_enclosure", 3, D, "How big is the floor of its enclosure or pen?", "single", list(mapping.LAND) + ["Not sure"], True, show_if=land_turtle, help="Length x width. A tape measure helps."),
    F("water_gal", 3, D, "About how many gallons of water are in the tank? (a guess is fine: a 40-gallon tank filled most of the way holds about 30)", "number", required=True, min=1, max=20000, show_if=water_turtle),
    F("basking_dock", 3, D, "Is there a dry spot (a dock or rock) where it can climb all the way out of the water?", "single", ["Yes", "No"], True, show_if=water_turtle),
    F("water_heater", 3, D, "Is there a heater in the water?", "single", ["Yes, with a thermostat", "Yes, but no thermostat", "No", "Not sure"], show_if=water_turtle),
    F("thermometer", 3, D, "How do you check the temperature inside the enclosure?", "single", ["Digital thermometer or temperature gun", "Stick-on strip or dial", "I don't measure"], True),
    F("warm_f", 3, D, "What does it read at the warmest spot, under the heat lamp, in °F?", "number", min=40, max=160, show_if=measured),
    F("cool_f", 3, D, "And at the coolest end, in °F?", "number", min=40, max=130, show_if=lambda a: measured(a) and not water_turtle(a)),
    F("water_f", 3, D, "What is the water temperature, in °F?", "number", min=40, max=110, show_if=lambda a: measured(a) and water_turtle(a)),
    F("humidity", 3, D, "What does the humidity gauge read, in %? (skip if you don't have one)", "number", min=0, max=100, show_if=lambda a: not water_turtle(a)),
    F("heat", 3, D, "What keeps it warm?", "single", HEAT["lizard"], True, options_fn=by(HEAT), allow_other=True),
    F("heat_guard", 3, D, "Can your reptile touch the bulb or heater?", "single", ["No, it's out of reach or guarded", "Yes"], show_if=lambda a: not water_turtle(a) and a.get("heat") not in (None, "No heat source")),
    F("uvb", 3, D, "Does it have a UVB light?", "single", ["UVB tube or bulb", "No UVB light", "Lives outdoors in direct sun", "Not sure"], True, help="A UVB light is a special reptile bulb or tube marked UVB. A plain heat bulb is not UVB.",
      label_fn=lambda a: "Does it have a UVB light? (optional for snakes, but recommended)" if fam(a) == "snake" else "Does it have a UVB light?", labels_fn=lambda a: {}),
    F("uvb_age", 3, D, "When did you last replace the UVB bulb?", "single", ["Under 6 months", "6-12 months", "Over a year", "Not sure"], show_if=bulb, allow_other=True),
    F("uvb_glass", 3, D, "Is there glass or plastic between the UVB bulb and your reptile?", "single", ["No, only mesh or nothing", "Yes"], show_if=bulb),
    F("vet_rest", 3, D, "Is it being treated by a vet right now, or kept in a hospital tank?", "single", ["No", "Yes"]),

    F("last_vet_visit", 4, H, "When did it last see a vet who treats reptiles?", "single", LAST_DONE, allow_other=True),
    F("fecal", 4, H, "When did a vet last test its poop for worms or parasites?", "single", ["In the last year", "Over a year ago", "Never or not sure"], allow_other=True),
    F("origin", 4, H, "Where did you get it?", "single", ["Bred in captivity (breeder, store or rescue)", "Caught in the wild", "Not sure"]),
    F("new_reptile", 4, H, "Any new reptile at home in the last 3 months?", "single", ["No", "Yes, kept in another room", "Yes, in the same room or enclosure"]),
    F("weighing", 4, H, "How often do you weigh it?", "single", ["Monthly or more", "Rarely or never"], allow_other=True),
    F("conditions", 4, H, "Conditions now or in the past (pick all that apply)", "multi", CONDITIONS["lizard"], options_fn=lambda a: no_male(CONDITIONS[fam(a)], a), allow_other=True),
    F("surgeries", 4, H, "Past injuries or surgeries (pick all that apply)", "multi", SURGERIES["lizard"], options_fn=lambda a: no_male(SURGERIES[fam(a)], a), allow_other=True),
    F("medications", 4, H, "Is it on any medicines now? (type them, separated by commas)", "textlist"),
    F("condition_notes", 4, H, "Anything else in the past we should know?", "text"),
    F("housing_with", 4, H, "Does it live alone?", "single", ["Lives alone", "With others of its kind", "With another kind of reptile"]),
    F("males_together", 4, H, "Are two or more of them male?", "single", ["No", "Yes", "Not sure"], show_if=lambda a: a.get("housing_with") == "With others of its kind"),
    F("hides", 4, H, "How many places does it have to hide?", "single", HIDES["lizard"], options_fn=by(HIDES)),
    F("humid_hide", 4, H, "Does it have a damp hide (a box with moist moss inside) to help it shed?", "single", ["Yes", "No"], show_if=is_("snake", "lizard")),
    F("climb", 4, H, "Does it have places to climb?", "single", ["Plenty", "A few", "None"], show_if=lambda a: not water_turtle(a), label_fn=by(dict(CLIMB, water="")), labels_fn=lambda a: {}),
    F("light", 4, H, "Are the lights turned off at night?", "single", ["Yes, on in the day and off at night", "No, they stay on day and night", "Day lights go off, but a night or heat bulb stays on"], allow_other=True),
    F("behaviors", 4, H, "Does it do any of these? (pick all that apply)", "multi", BEHAVIORS["lizard"], options_fn=by(BEHAVIORS), allow_other=True),
    F("substrate", 4, H, "What's on the floor of the enclosure?", "single", SUBSTRATE["lizard"], options_fn=by(SUBSTRATE), allow_other=True),
    F("spot_clean", 4, H, "How often do you clean out poop and leftover food?", "single", ["Daily", "Every few days", "Weekly or less"], allow_other=True),
    F("deep_clean", 4, H, "How often do you replace all of the bedding?", "single", ["Monthly or more", "Less often than monthly"], allow_other=True, show_if=lambda a: not water_turtle(a)),
    F("filter", 4, H, "Does the tank have a water filter?", "single", ["Yes", "No"], show_if=water_turtle),
    F("water_change", 4, H, "How often do you change some of the water?", "single", ["Every week", "Every 2 weeks", "Less often"], show_if=water_turtle, allow_other=True),
    F("shed", 4, H, "How did its last shed go?", "single", SHED["lizard"], show_if=is_("snake", "lizard"), options_fn=lambda a: SHED.get(fam(a), SHED["lizard"])),
    F("shell", 4, H, "How does its shell look?", "single", SHELL, show_if=is_("turtle")),
    F("beak", 4, H, "How do its beak and nails look?", "single", ["Look normal", "Overgrown"], show_if=is_("turtle")),
    F("handwash", 4, H, "Do you wash your hands with soap after touching it or its things?", "single", ["Always", "Sometimes", "Rarely"]),
    F("cleaned_where", 4, H, "Where do you wash its bowls and decorations?", "single", ["Laundry sink, tub or outdoors", "Kitchen sink"]),
    F("household", 4, H, "Anyone at home who needs extra care around animals? (pick all that apply)", "multi", ["None of these", "Children under 5", "Adults over 65", "Someone pregnant", "Someone with a weakened immune system"]),
    F("vet_name", 4, H, "Your vet or clinic", "text"),
]
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Food, home and heat", 4: "Step 4 of 4: Health background"}
