"""Section layout of the chinchilla Health Scorecard: same order as the other animals. TABLES and every "Always" card must be on every chinchilla report.

Tables use only numbers and advice from Clinical Review Small Mammals 2 v1.0, sections 2 to 10.
"""
from ..exotic import pocket
from ..exotic.core import table, weight_text
from . import mapping, rules

OWN = ["CH15"]
TABLES = ["Normal signs, and when to call", "Care calendar", "Daily amounts", "Safe foods vs. foods to never give", "Space and exercise", "Safe vs. unsafe home", "Care routine"]
REQUIRED = pocket.required("chinchilla", rules.RULES, TABLES)
T = lambda title, cols, rows, src, **kw: table(title, cols, rows, src + OWN, **kw)
YES = lambda x: {"Yes": "55-68°F", None: None}.get(x.a.get("room_temp"), x.a.get("room_temp"))


def signs(x):
    return T("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Eats hay through the day and night", "Eating less: see a vet today. Not eating: go now"], ["**Droppings**", "Many, dry and firm", "Smaller or soft: see a vet today. None, or far fewer: go now"], ["**Pee**", "Easy, with no blood", "Straining or blood: see a vet today. None at all: go now"], ["**Breathing**", "Quiet and even", "Fast, hard or open-mouthed: go now"], ["**Ears**", "Cool and pale pink", "Hot and red: cool down and go now"], ["**Chin and front feet**", "Dry", "Wet: see a vet today"]], ["CH01", "CH06", "CH07", "CH08"])


def calendar(x):
    c = x.c
    return T("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Twice a year at this age" if c.senior else "Yearly", "With a tooth check and a droppings test"], ["Weight", "Weekly", "On the same scale"]] + ([] if c.female else [["Hair ring check", "Every 3 months", "Ask your vet to show you how"]]) + [["Vaccines", "Not needed", ""]], ["CH06", "CH07", "CH09", "CH12"])


def amounts(x):
    c, t = x.c, x.s["targets"]
    return T("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Grass hay", "Unlimited", "Timothy, orchard or meadow"], ["Plain pellets", t.get("pellets", "No limit shown"), "No seeds, nuts or dried fruit" if t.get("pellets") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 8 else "a thin pet needs a check first")], ["Dark leafy greens", "A small handful", "Add new ones slowly"], ["Treats", "None for now" if c.heavy else "At most 1 teaspoon", "No raisins, nuts or seeds"], ["Water", "Always there", "Clean the bottle daily"]], ["CH03", "CH07", "CH10"])


def foods(x):
    return T("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Unlimited grass hay", "**Raisins and other dried fruit**"], ["Plain chinchilla pellets", "**Nuts, seeds and grains**"], ["Dark green lettuce", "**Bread, cereal and yogurt drops**"], ["Apple, pear or birch wood to chew", "**Kale, parsley and dandelion greens (too much calcium)**"]], ["CH02", "CH03", "CH07"], note="If your chinchilla eats something harmful, go to a vet now. Don't wait for signs.")


def space(x):
    a, r = x.a, x.r
    return T("Space and exercise", ["What", "Target", f"{x.c.name} now"], [["Cage", "Large, with several levels", a.get("cage_type") or "Not given"], ["Time out of the cage, watched", "At least 1 hour a day", f"{r['out_minutes']:g} minutes" if r.get("out_minutes") is not None else "Not given"], ["Wheel", "Solid, 15 inches or more", a.get("wheel") or "Not given"], ["Room", "55-68°F, never above 80°F", YES(x) or "Not given"]], ["CH01", "CH02", "CH08"])


def home(x):
    return T("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A cool, dry, quiet room", "Sun, heaters and damp air"], ["Solid shelves and a solid wheel", "Wire-only floors and plastic balls"], ["Apple, birch or pear wood", "Cedar, cherry, citrus, plum and redwood"], ["Holding the base of the tail and the body", "Grabbing the fur or scruff"]], ["CH01", "CH02", "CH05", "CH08"], after=pocket.small.shared_space(x.c))


def routine(x):
    return T("Care routine", ["Task", "How often", "How"], [["**Spot clean**", "Daily", "Remove wet bedding and old food."], ["**Whole cage**", "Weekly", "Wash, rinse and dry."], ["**Dust bath**", "2-3 times a week", "10-15 minutes, then take it out."], ["**Water bottle**", "Daily", "Clean it and check the spout."], ["**Feet and chin**", "Weekly", "Look for sore feet and a wet chin."]], ["CH01", "CH03", "CH06"])


RESTING = lambda c: f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""
BUILDERS = {
    "medical": pocket.section("CHM", lambda c: "This section covers what keeps {name} safe: a yearly tooth and droppings check, a weekly weigh-in, and the two fastest dangers: heat and not eating." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""),
        [pocket.history, ("Checked for a hair ring", "hair_ring"), ("Droppings", "droppings"), ("Ears", "ears")], [], [signs, calendar],
        ("eating less, a wet chin, bald patches, or losing weight", ["Check-up: yearly", "Weigh-in: weekly", "Droppings check: daily"], ["Checking droppings", "Keeping a chinchilla cool", "Packing for a vet visit"], ["Hard travel carrier", "Kitchen scale", "Room thermometer with humidity"]), first=("CHM09",)),
    "nutritional": pocket.section("CHN", "This section sets out what {name} should eat in a day. The main point is simple: hay first, always.",
        [("Hay", "hay"), ("Kind of hay", "hay_type"), ("Pellets a day", "pellets"), ("Kind of pellets", "pellet_type"), ("Fresh leafy greens", "greens"), ("Treats", "treats"), ("Water", "water"), ("Appetite", "appetite"), ("Teeth and mouth", "teeth"), ("Weight", lambda x: weight_text(x.a)), ("Body condition", "body_condition")], [amounts], [foods],
        ("eating less hay, smaller droppings, or weight change", ["Hay rack: refill twice a day", "Water bottle: clean daily"], ["Choosing good hay", "Changing pellets slowly"], ["Timothy hay", "Plain chinchilla pellets", "Hay rack"])),
    "activity": pocket.section("CHA", lambda c: "This section is about room to jump, and staying cool." + RESTING(c),
        [("Cage", "cage_type"), ("Resting area", "floor"), ("Wheel", "wheel"), ("Exercise ball", "ball"), ("Minutes out of the cage", lambda x: f"{x.r['out_minutes']:g} a day" if x.r.get("out_minutes") is not None else None), ("Room temperature", YES), ("Vet-ordered rest", lambda x: "Yes" if x.c.rest else None)], [space], [],
        ("limping, less jumping, or panting", ["Time out: every evening", "Room temperature check: daily in summer"], ["Chinchilla-proofing a room", "Setting up shelves"], ["Tall cage with solid shelves", "Solid 15-inch wheel", "Room thermometer with humidity"])),
    "behavioral": pocket.section("CHB", "This section looks at company, hiding, chewing and handling.",
        [("Lives with other chinchillas", "company"), ("Behaviors", "behaviors"), ("Nest box or hiding place", "hiding_place"), ("Safe things to chew", "chews")], [], [home],
        ("fur chewing, fights, or hiding all night", ["Quiet days: every day", "New chew: weekly"], ["Picking up a chinchilla", "Safe wood to chew"], ["Hiding house", "Apple wood sticks", "Wooden shelves"])),
    "hygiene": pocket.section("CHH", "This section covers dust baths, the cage, and {name}'s feet and eyes.",
        [("Dust baths", "dust_bath"), ("Bedding", "bedding"), ("Resting area", "floor"), ("Wet bedding removed", "spot_clean"), ("Whole cage cleaned", "full_clean"), ("Nails", "nails"), ("Skin, fur and lumps", "skin"), ("Eyes", "eyes")], [routine], [],
        ("bald or flaky patches, sore feet, or watery eyes", ["Spot clean: daily", "Dust bath: 2-3 times a week", "Cage clean: weekly"], ["Giving a dust bath", "Checking a chinchilla's feet"], ["Chinchilla dust and dish", "Paper bedding"])),
}
