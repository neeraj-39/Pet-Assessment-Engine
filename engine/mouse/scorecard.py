"""Section layout of the mouse Health Scorecard: same order as the other animals. TABLES and every "Always" card must be on every mouse report.

Tables use only numbers and advice from Clinical Review Small Mammals 2 v1.0, sections 2 to 10.
"""
from ..exotic import pocket
from ..exotic.core import table, weight_text
from . import mapping, rules

OWN = ["MS15"]
TABLES = ["Normal signs, and when to call", "Care calendar", "Daily amounts", "Safe foods vs. foods to never give", "Space and exercise", "Safe vs. unsafe home", "Care routine"]
REQUIRED = pocket.required("mouse", rules.RULES, TABLES)
T = lambda title, cols, rows, src, **kw: table(title, cols, rows, src + OWN, **kw)
YES = lambda x: {"Yes": "64-79°F", None: None}.get(x.a.get("room_temp"), x.a.get("room_temp"))


def signs(x):
    return T("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Eats every evening", "Not eating: see a vet today"], ["**Droppings**", "Small, dark and firm", "Runny, black or bloody, or none at all: see a vet today"], ["**Pee**", "Easy, with no blood", "Straining or blood: see a vet today. None at all: go now"], ["**Breathing**", "Silent", "Sneezing or chattering: see a vet today. Fast or hard: go now"], ["**Feet and tail**", "Pink", "Bluish: go now"], ["**Temperature**", "98-101°F", "Only measure if a vet has shown you how"], ["**Movement**", "Busy at night", "Hunched, circling or very quiet: see a vet today"]], ["MS01", "MS02", "MS05"])


def calendar(x):
    c = x.c
    return T("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Twice a year at this age" if c.senior else "Yearly", "More often if your vet advises"], ["Weight", "Weekly", "In grams, on the same scale"], ["Lump check", "Weekly", "Any lump: a vet within the week"], ["Vaccines", "Not needed", ""]], ["MS01", "MS07", "MS08", "MS09"])


def amounts(x):
    c, t = x.c, x.s["targets"]
    return T("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Pellets or lab blocks", t.get("food", "No limit shown"), "Weigh it once on a gram scale" if t.get("food") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 3 else "a thin pet needs a check first")], ["Vegetables", "A small piece", "Take out what isn't eaten"], ["Fruit and seeds", "Not for now" if c.heavy else "A tiny piece, a few times a week", "All extras together: at most 10% of the food"], ["Water", "Always there", "About 3-5 ml a day. Check the bottle daily"]], ["MS03", "MS06", "MS07"])


def foods(x):
    return T("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Mouse pellets or lab blocks", "**Chocolate, caffeine and alcohol**"], ["Tiny amounts of vegetables", "**Garlic, onion and citrus**"], ["A sliver of fruit, with no seeds", "**Raw beans, potato and rhubarb**"], ["A few plain seeds as a treat", "**Fruit seeds, and sugary or fatty snacks**"]], ["MS03", "MS07"], note="If your mouse eats something harmful, go to a vet now. Don't wait for signs.")


def space(x):
    a, r = x.a, x.r
    return T("Space and exercise", ["What", "Target", f"{x.c.name} now"], [["Cage floor", f"At least {r['floor_need']} sq in", f"{r['cage_sqin']} sq in" if "cage_sqin" in r else "Not given"], ["Bars or mesh", "A quarter inch or less", "Check yours"], ["Wheel", "Smooth and solid", a.get("wheel") or "Not given"], ["Room", "64-79°F", YES(x) or "Not given"]], ["MS01", "MS03", "MS06", "MS07"])


def home(x):
    return T("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A solid floor and a solid wheel", "Wire floors and wire wheels"], ["Paper bedding", "Cedar and pine"], ["A steady, dry room", "Drafts, damp and dust"], ["A full water bottle, checked daily", "An empty or blocked bottle"]], ["MS02", "MS03", "MS06"], after=pocket.small.shared_space(x.c))


def routine(x):
    return T("Care routine", ["Task", "How often", "How"], [["**Water bottle**", "Daily", "Check the level and the spout."], ["**Spot clean**", "Daily", "Remove wet bedding and old food."], ["**Bedding**", "Twice a week", "Fresh paper bedding."], ["**Whole cage**", "Weekly", "Scent-free soap, rinse, dry."], ["**Tail and skin**", "Weekly", "Look for rings, scabs and bites."]], ["MS01", "MS03", "MS06"])


RESTING = lambda c: f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""
BUILDERS = {
    "medical": pocket.section("MSM", lambda c: "This section covers what keeps {name} safe. Mice hide illness and get sick fast, so a quick daily look matters: breathing, lumps and bites." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""),
        [pocket.history], [], [signs, calendar],
        ("sneezing, a lump, a bite, or losing weight", ["Check-up: yearly", "Weigh-in: weekly", "Quick look: every evening"], ["Weighing a mouse", "Spotting a sick mouse early", "Packing for a vet visit"], ["Small travel carrier", "Gram scale"]), first=("MSM07",)),
    "nutritional": pocket.section("MSN", "This section sets out what {name} should eat in a day: pellets first, tiny extras, and water that never runs out.",
        [("Foods", "foods"), ("Dry food a day", "food_amount"), ("Treats", "treats"), ("Water", "water"), ("Appetite", "appetite"), ("Teeth and mouth", "teeth"), ("Weight", lambda x: weight_text(x.a)), ("Body condition", "body_condition")], [amounts], [foods],
        ("a poor appetite, runny droppings, or weight change", ["Water bottle check: daily", "Old fresh food out: every day"], ["Changing from seeds to pellets", "Tiny healthy treats"], ["Mouse pellets", "Two small water bottles"])),
    "activity": pocket.section("MSA", lambda c: "This section is about room to run." + RESTING(c),
        [("Cage floor", lambda x: f"{x.a['cage_length']:g} x {x.a['cage_width']:g} inches ({x.r['cage_sqin']} sq in)" if "cage_sqin" in x.r else None), ("Mice living in it", "group_size"), ("Wheel", "wheel"), ("Room temperature", YES), ("Vet-ordered rest", lambda x: "Yes" if x.c.rest else None)], [space], [],
        ("less running, limping, or fast breathing", ["Wheel check: weekly", "Room temperature check: daily in summer and winter"], ["Choosing a safe wheel", "Setting up a mouse cage"], ["Solid wheel", "Large cage or bin with a mesh lid", "Room thermometer"])),
    "behavioral": pocket.section("MSB", "This section looks at company, nests and handling.",
        [("Lives with other mice", "company"), ("Behaviors", "behaviors"), ("Nest box or hiding place", "hiding_place"), ("Nesting material", "nesting"), ("Safe things to chew", "chews")], [], [home],
        ("fights, bald patches, or hiding at night", ["Watch the group: daily", "New tube or box: weekly"], ["Moving a mouse with a tube", "Making a nest box"], ["Nest box", "Paper nesting material", "Wooden chews"])),
    "hygiene": pocket.section("MSH", "This section covers {name}'s cage, bedding, skin and tail.",
        [("Bedding", "bedding"), ("Floor", "floor"), ("Wet bedding removed", "spot_clean"), ("Whole cage cleaned", "full_clean"), ("Nails", "nails"), ("Skin, fur and lumps", "skin"), ("Eyes", "eyes")], [routine], [],
        ("scabs, itching, or a sore tail", ["Spot clean: daily", "Bedding: twice a week", "Cage clean: weekly"], ["Cleaning a mouse cage", "A one-minute mouse health check"], ["Paper bedding", "Scent-free soap"])),
}
