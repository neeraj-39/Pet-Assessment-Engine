"""Section layout of the gerbil Health Scorecard: same order as the other animals. TABLES and every "Always" card must be on every gerbil report.

Tables use only numbers and advice from Clinical Review Small Mammals 2 v1.0, sections 2 to 10.
"""
from ..exotic import pocket
from ..exotic.core import table, weight_text
from . import mapping, rules

OWN = ["GB17"]
TABLES = ["Normal signs, and when to call", "Care calendar", "Daily amounts", "Safe foods vs. foods to never give", "Space and exercise", "Safe vs. unsafe home", "Care routine"]
REQUIRED = pocket.required("gerbil", rules.RULES, TABLES)
T = lambda title, cols, rows, src, **kw: table(title, cols, rows, src + OWN, **kw)
YES = lambda x: {"Yes": "60-70°F", None: None}.get(x.a.get("room_temp"), x.a.get("room_temp"))


def signs(x):
    return T("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Eats and stores food", "Not eating: see a vet today"], ["**Droppings**", "Small, dark and firm", "Runny, black or bloody, or none at all: see a vet today"], ["**Pee**", "Easy, with no blood", "Straining or blood: see a vet today. None at all: go now"], ["**Breathing**", "Quiet and even", "Fast, hard or noisy: go now"], ["**Tail**", "Fur down to the tip", "Skin missing: see a vet today"], ["**Temperature**", "98-102°F", "Only measure if a vet has shown you how"], ["**Movement**", "Busy digging", "Hunched, wobbly or very quiet: see a vet today"]], ["GB01", "GB02", "GB07"])


def calendar(x):
    c = x.c
    return T("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Twice a year at this age" if c.senior else "Yearly", "With a droppings test"], ["Weight", "Weekly", "In grams, on the same scale"], ["Nose, tail and belly gland", "Weekly look", "Sore, bald or growing means a vet"], ["Vaccines", "Not needed", ""]], ["GB01", "GB08", "GB09", "GB10"])


def amounts(x):
    c, t = x.c, x.s["targets"]
    return T("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Pellets or lab blocks", t.get("food", "No limit shown"), "18-20% protein" if t.get("food") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 3 else "a thin pet needs a check first")], ["Vegetables", "A small piece", "Take out what isn't eaten"], ["Fruit and seeds", "Not for now" if c.heavy else "A tiny piece, a few times a week", "All extras together: at most 10% of the food"], ["Water", "Always there", "About 4 ml a day"]], ["GB03", "GB07", "GB08"])


def foods(x):
    return T("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Gerbil pellets or lab blocks", "**Chocolate, caffeine and alcohol**"], ["Small amounts of washed vegetables", "**Sugary or fatty snacks**"], ["A tiny piece of fruit, now and then", "**Seed-only food**"]], ["GB03", "GB08", "GB09"], note="If your gerbil eats something harmful, go to a vet now. Don't wait for signs.")


def space(x):
    a, r = x.a, x.r
    return T("Space and exercise", ["What", "Target", f"{x.c.name} now"], [["Tank", f"At least {r['tank_need']} gallons", f"{r['tank']:g} gallons" if "tank" in r else "Not given"], ["Wheel", "Solid, one for each gerbil", a.get("wheel") or "Not given"], ["Room", "60-70°F", YES(x) or "Not given"], ["Humidity", "Under 50%", a.get("humidity") or "Not given"]], ["GB01", "GB03", "GB08"])


def home(x):
    return T("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A solid floor and a solid wheel", "Mesh floors and slatted wheels"], ["Deep paper bedding", "Cedar and untreated pine"], ["Dry air, 60-70°F", "Damp rooms and direct sun"], ["Scooping with both hands", "Lifting by the tail"]], ["GB01", "GB03", "GB06"], after=pocket.small.shared_space(x.c))


def routine(x):
    return T("Care routine", ["Task", "How often", "How"], [["**Spot clean**", "Daily", "Remove wet bedding and old food."], ["**Whole tank**", "Every 2 weeks", "Keep a handful of dry bedding."], ["**Water bottle**", "Daily", "Check the spout."], ["**Sand bath**", "Weekly or more", "Chinchilla sand in a dish."], ["**Nose and tail**", "Weekly", "Look for sores."]], ["GB03", "GB08"])


RESTING = lambda c: f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""
BUILDERS = {
    "medical": pocket.section("GBM", lambda c: "This section covers what keeps {name} safe: yearly check-ups, a weekly weigh-in, and the problems gerbils get most: seizures, tail injuries, sore noses and old-age illness." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""),
        [pocket.history, ("Picked up", "pick_up")], [], [signs, calendar],
        ("a sore nose, a head tilt, a lump, or losing weight", ["Check-up: yearly", "Weigh-in: weekly", "Nose and tail check: weekly"], ["Weighing a gerbil", "What to do in a seizure", "Packing for a vet visit"], ["Small travel carrier", "Kitchen scale in grams", "Humidity meter"]), first=("GBM11",)),
    "nutritional": pocket.section("GBN", "This section sets out what {name} should eat in a day: pellets first, and only a taste of anything else.",
        [("Foods", "foods"), ("Dry food a day", "food_amount"), ("Treats", "treats"), ("Water", "water"), ("Appetite", "appetite"), ("Teeth and mouth", "teeth"), ("Weight", lambda x: weight_text(x.a)), ("Body condition", "body_condition")], [amounts], [foods],
        ("a poor appetite, runny droppings, or weight change", ["Dry food: once a day", "Old fresh food out: every day"], ["Changing from seeds to pellets", "Safe vegetables in tiny portions"], ["Gerbil pellets", "Water bottle and brush"])),
    "activity": pocket.section("GBA", lambda c: "This section is about room to run and dig." + RESTING(c),
        [("Tank", lambda x: f"{x.r['tank']:g} gallons" if "tank" in x.r else None), ("Gerbils living in it", "group_size"), ("Wheel", "wheel"), ("Room temperature", YES), ("Vet-ordered rest", lambda x: "Yes" if x.c.rest else None)], [space], [],
        ("less running, limping, or more sleep than usual", ["Wheel check: weekly", "Humidity check: weekly"], ["Choosing a safe wheel", "Setting up a digging tank"], ["Solid wheel", "Large tank with a mesh lid", "Humidity meter"])),
    "behavioral": pocket.section("GBB", "This section looks at company, digging and handling.",
        [("Lives with other gerbils", "company"), ("Alone because of fighting", "alone_why"), ("Behaviors", "behaviors"), ("Nest box or hiding place", "hiding_place"), ("Bedding depth", "burrow"), ("Safe things to chew", "chews")], [], [home],
        ("fights, bar chewing, or biting", ["New cardboard: weekly", "Watch the group: daily"], ["Picking up a gerbil", "Building tunnels"], ["Paper bedding", "Wooden chews", "Nest box"])),
    "hygiene": pocket.section("GBH", "This section covers {name}'s tank, bedding, sand bath and teeth. Dry air and dry bedding matter most.",
        [("Bedding", "bedding"), ("Floor", "floor"), ("Humidity", "humidity"), ("Sand bath", "sand_bath"), ("Wet bedding removed", "spot_clean"), ("Whole cage cleaned", "full_clean"), ("Nails", "nails"), ("Skin, fur and lumps", "skin"), ("Eyes", "eyes")], [routine], [],
        ("a red nose, bald patches, or a greasy coat", ["Spot clean: daily", "Tank clean: every 2 weeks", "Sand bath: weekly"], ["Cleaning a gerbil tank", "Setting up a sand bath"], ["Paper bedding", "Sand dish", "Scent-free soap"])),
}
