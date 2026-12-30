"""Section layout of the rat Health Scorecard: same order as the other animals. TABLES and every "Always" card must be on every rat report.

Tables use only numbers and advice from Clinical Review Small Mammals 2 v1.0, sections 2 to 10.
"""
from ..shared import pocket
from ..shared.core import table, weight_text
from . import mapping, rules

OWN = ["RT22"]
TABLES = ["Normal signs, and when to call", "Care calendar", "Daily amounts", "Safe foods vs. foods to never give", "Space and exercise", "Safe vs. unsafe home", "Care routine"]
REQUIRED = pocket.required("rat", rules.RULES, TABLES)
T = lambda title, cols, rows, src, **kw: table(title, cols, rows, src + OWN, **kw)
YES = lambda x: {"Yes": "64-79°F", None: None}.get(x.a.get("room_temp"), x.a.get("room_temp"))


def signs(x):
    return T("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Eats every evening", "Not eating: see a vet today"], ["**Droppings**", "Small, dark and firm", "Runny, black or bloody, or none at all: see a vet today"], ["**Pee**", "Easy, with no blood", "Straining or blood: see a vet today. None at all: go now"], ["**Breathing**", "Silent", "Sneezing that keeps going: see a vet today. Fast, hard or noisy: go now"], ["**Eyes and nose**", "Clean, or a trace of red-brown", "A lot of red-brown: book a visit"], ["**Movement**", "Curious and busy at night", "Hunched, wobbly or very quiet: see a vet today"]], ["RT01", "RT03"])


def calendar(x):
    c = x.c
    return T("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Twice a year at this age" if c.senior else "Yearly", "With a droppings test"], ["Weight", "Weekly", "In grams, on the same scale"], ["Lump check", "Weekly", "Feel the chest, belly and armpits"], ["Vaccines", "Not needed", ""]], ["RT01", "RT04", "RT12", "RT14", "RT15"])


def amounts(x):
    c, t = x.c, x.s["targets"]
    return T("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Pellets or lab blocks", t.get("food", "No limit shown"), "Weigh it once on a kitchen scale" if t.get("food") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 3 else "a thin pet needs a check first")], ["Vegetables", "A small piece", "Take out what isn't eaten"], ["Fruit and seeds", "Not for now" if c.heavy else "A tiny piece, a few times a week", "All extras together: at most 10% of the food"], ["Water", "Always there", "About 22-33 ml a day"]], ["RT02", "RT11", "RT20"])


def foods(x):
    return T("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Rat pellets or lab blocks", "**Chocolate, caffeine and alcohol**"], ["Small amounts of vegetables", "**Garlic, onion and citrus**"], ["A little fruit, with no seeds", "**Raw beans, potato and rhubarb**"], ["A few plain seeds as a treat", "**Fruit seeds, and sugary or fatty snacks**"]], ["RT02", "RT11"], note="If your rat eats something harmful, go to a vet now. Don't wait for signs.")


def space(x):
    a, r = x.a, x.r
    return T("Space and exercise", ["What", "Target", f"{x.c.name} now"], [["Cage floor", f"At least {r['floor_need']} sq in, and 24 inches high", f"{r['cage_sqin']} sq in" + (f", {a['cage_height']:g} inches high" if a.get("cage_height") else "") if "cage_sqin" in r else "Not given"], ["Time out of the cage, watched", "At least 30 minutes a day", f"{r['out_minutes']:g} minutes" if r.get("out_minutes") is not None else "Not given"], ["Wheel", "Smooth, 12-14 inches or more", a.get("wheel") or "Not given"], ["Room", "64-79°F", YES(x) or "Not given"]], ["RT02", "RT07", "RT11", "RT12"])


def home(x):
    return T("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["An airy wire cage with a solid floor", "Glass tanks and plastic bins"], ["Paper bedding", "Cedar, pine and other wood shavings"], ["At least one rat friend", "Living alone"], ["Clean, smoke-free air", "Smoke, sprays and strong scents"]], ["RT02", "RT03", "RT11", "RT13"], after=pocket.small.shared_space(x.c))


def routine(x):
    return T("Care routine", ["Task", "How often", "How"], [["**Spot clean**", "Daily", "Remove wet bedding and old food."], ["**Bedding**", "Twice a week", "Fresh paper bedding."], ["**Whole cage**", "Weekly", "Scent-free soap, rinse, dry."], ["**Water bottle**", "Daily", "Check the spout."], ["**Tail, feet and skin**", "Weekly", "Look for rings, sores and scabs."]], ["RT02", "RT05", "RT11"])


RESTING = lambda c: f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""
BUILDERS = {
    "medical": pocket.section("RTM", lambda c: "This section covers what keeps {name} safe: yearly check-ups, a weekly weigh-in, and the two biggest risks for rats: lung disease and lumps." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""),
        [pocket.history, ("Smoke or sprays near the cage", "smoke")], [], [signs, calendar],
        ("sneezing, a new lump, red-brown stains, or losing weight", ["Check-up: yearly", "Weigh-in: weekly", "Lump check: weekly"], ["Listening to a rat's breathing", "Checking for lumps", "Packing for a vet visit"], ["Chew-proof travel carrier", "Kitchen scale in grams"]), first=("RTM08",)),
    "nutritional": pocket.section("RTN", "This section sets out what {name} should eat in a day: pellets first, and only a taste of anything else.",
        [("Foods", "foods"), ("Dry food a day", "food_amount"), ("Treats", "treats"), ("Water", "water"), ("Appetite", "appetite"), ("Teeth and mouth", "teeth"), ("Weight", lambda x: weight_text(x.a)), ("Body condition", "body_condition")], [amounts], [foods],
        ("a poor appetite, runny droppings, or weight change", ["Dry food: once a day, in the evening", "Old fresh food out: every day"], ["Changing from seeds to pellets", "Healthy rat treats"], ["Rat pellets", "Water bottle and brush"])),
    "activity": pocket.section("RTA", lambda c: "This section is about room to climb and time to explore." + RESTING(c),
        [("Cage", lambda x: f"{x.a['cage_length']:g} x {x.a['cage_width']:g} inches" + (f", {x.a['cage_height']:g} high" if x.a.get("cage_height") else "") if "cage_sqin" in x.r else None), ("Rats living in it", "group_size"), ("Minutes out of the cage", lambda x: f"{x.r['out_minutes']:g} a day" if x.r.get("out_minutes") is not None else None), ("Wheel", "wheel"), ("Room temperature", YES), ("Vet-ordered rest", lambda x: "Yes" if x.c.rest else None)], [space], [],
        ("less climbing, weak back legs, or fast breathing", ["Time out: every day", "Rope and hammock check: weekly"], ["Rat-proofing a room", "Teaching a rat to come"], ["Tall wire cage", "Climbing ropes", "Smooth 12-inch wheel"])),
    "behavioral": pocket.section("RTB", "This section looks at company, handling and play. Rats need other rats.",
        [("Lives with other rats", "company"), ("Behaviors", "behaviors"), ("Nest box or hiding place", "hiding_place"), ("Safe things to chew", "chews")], [], [home],
        ("fights, fur loss, hiding, or biting", ["Playtime: daily", "New puzzle or box: weekly"], ["Introducing two rats", "Easy rat tricks"], ["Hammock", "Wooden chews", "Puzzle feeder"])),
    "hygiene": pocket.section("RTH", "This section covers {name}'s cage, bedding, skin and tail. Clean air is the main goal.",
        [("Bedding", "bedding"), ("Floor", "floor"), ("Kind of home", "enclosure"), ("Ears", "ears"), ("Wet bedding removed", "spot_clean"), ("Whole cage cleaned", "full_clean"), ("Nails", "nails"), ("Skin, fur and lumps", "skin"), ("Eyes", "eyes")], [routine], [],
        ("scabs, itching, a sore tail, or a strong cage smell", ["Spot clean: daily", "Bedding: twice a week", "Cage clean: weekly"], ["Cleaning a rat cage", "A one-minute rat health check"], ["Paper bedding", "Scent-free soap"])),
}
