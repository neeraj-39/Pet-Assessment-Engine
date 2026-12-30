"""Section layout of the ferret Health Scorecard: same order as the other animals. TABLES and every "Always" card must be on every ferret report.

Tables use only numbers and advice from Clinical Review Small Mammals 2 v1.0, sections 2 to 10.
"""
from ..shared import pocket
from ..shared.core import table, weight_text
from . import mapping, rules

OWN = ["FR22"]
TABLES = ["Normal signs, and when to call", "Care calendar", "Daily amounts", "Safe foods vs. foods to never give", "Space and exercise", "Safe vs. unsafe home", "Care routine"]
REQUIRED = pocket.required("ferret", rules.RULES, TABLES)
T = lambda title, cols, rows, src, **kw: table(title, cols, rows, src + OWN, **kw)
YES = lambda x: {"Yes": "65-75°F", None: None}.get(x.a.get("room_temp"), x.a.get("room_temp"))


def signs(x):
    return T("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Many small meals a day", "Eating less: see a vet today. Nothing for 24 hours: go now"], ["**Poop**", "Soft but formed", "Diarrhea: see a vet today. Black or bloody: go now"], ["**Pee**", "Easy, several times a day", "Straining with little or nothing out: go now"],
        ["**Gums**", "Pink", "Blue, white or very pale: go now"], ["**Temperature**", "100-103°F", "Only measure if a vet has shown you how"], ["**Sleep**", "Up to 18 hours a day", "Weak, wobbly or can't be woken: go now"]], ["FR01", "FR03", "FR04", "FR15"])


def calendar(x):
    often = "Every 6 months at this age" if x.c.months >= mapping.OFTEN_FROM else "Yearly; every 6 months from 3 years"
    return T("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", often, "With teeth and a droppings test"], ["Blood tests, with blood sugar", "Yearly from 3 years", "Ask at the check-up"], ["Rabies vaccine", "Yearly", "Not on the same day as distemper"], ["Distemper vaccine", "Yearly", "Your vet sets the dates"], ["Heartworm prevention", "Monthly, all year", "Indoor ferrets too"]], ["FR02", "FR07", "FR12", "FR13", "FR14", "FR17"])


def amounts(x):
    t = x.s["targets"]
    return T("Daily amounts", ["Food", f"For {x.c.name}", "Note"], [["Dry ferret food", t.get("food", "No limit shown"), "35-40% protein, 15-20% fat. Always available"], ["Treats", "Not for now" if x.c.heavy else "At most 5% of the calories", "Cooked meat or egg"], ["Water", "Always there", "Fresh every day"]], ["FR03", "FR10", "FR14"])


def foods(x):
    return T("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Dry, meat-based ferret food", "**Fruit, sweets and sugary treats**"], ["A little cooked meat", "**Milk, cheese and other dairy**"], ["A little cooked egg", "**Raw meat or whole prey**"], ["Fresh water", "**Any human medicine**"]], ["FR03", "FR14", "FR15"], note="If your ferret eats something harmful, go to a vet now. ASPCA Poison Control: 888-426-4435. Pet Poison Helpline: 855-764-7661 (fees may apply).")


def space(x):
    r = x.r
    return T("Space and exercise", ["What", "Target", f"{x.c.name} now"], [["Time out of the cage, watched", "At least 2 hours a day", f"{r['out_hours']:g} hours" if r.get("out_hours") is not None else "Not given"], ["Cage", "At least 3 x 3 x 2 feet", " x ".join(f"{v:g}" for v in r["cage"]) + " inches" if "cage" in r else "Not given"], ["Room", "65-75°F", YES(x) or "Not given"]], ["FR03", "FR04", "FR17"])


def home(x):
    return T("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["Holes sealed", "Gaps wider than 1 inch"], ["Hard, safe toys and tunnels", "Rubber, foam, erasers and rubber bands"], ["A cool room, out of the sun", "Rooms above 80°F"], ["A checked, closed play room", "Recliners, appliances, box springs and open water"]], ["FR03", "FR05", "FR17"], after=pocket.small.shared_space(x.c))


def routine(x):
    return T("Care routine", ["Task", "How often", "How"], [["**Litter box**", "Daily", "Paper or pelleted litter, never clumping."], ["**Bedding**", "Weekly", "Wash and dry it."], ["**Nails**", "Every 1-2 weeks", "Small trims."], ["**Ears**", "Weekly look, monthly clean", "As your vet advises."], ["**Brushing**", "Spring and fall", "Take out loose hair before it is swallowed."]], ["FR02", "FR03", "FR07"])


BUILDERS = {
    "medical": pocket.section("FRM", lambda c: "This section covers what keeps {name} safe: two yearly vaccines, regular check-ups, and the problems ferrets get most: low blood sugar, adrenal disease and swallowed objects." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""),
        [pocket.history, ("Rabies vaccine", "vac_rabies"), ("Distemper vaccine", "vac_distemper"), ("Heartworm prevention", "heartworm"), ("In heat", "in_heat")], [], [signs, calendar],
        ("weak back legs, hair loss on the tail, a lump, or less energy", ["Rabies and distemper: yearly", "Check-up: yearly, or every 6 months from 3 years", "Heartworm prevention: monthly"], ["Spotting low blood sugar early", "Checking a ferret's gums", "Packing for a vet visit"], ["Closed travel carrier", "Kitchen scale", "Pet first-aid kit"]), first=("FRM09", "FRM08")),
    "nutritional": pocket.section("FRN", "This section sets out what {name} should eat. The main point is simple: meat-based dry food, always there, and no sugar.",
        [("Foods", "foods"), ("Food always available", "food_always"), ("Treats", "treats"), ("Water", "water"), ("Appetite", "appetite"), ("Teeth and mouth", "teeth"), ("Weight", lambda x: weight_text(x.a)), ("Body condition", "body_condition")], [amounts], [foods],
        ("a picky appetite, soft poop, or weight change", ["Food bowl check: twice a day", "Fresh water: daily"], ["Reading a ferret food label", "Changing food slowly"], ["Dry ferret food", "Heavy ceramic bowl", "Water bottle and brush"])),
    "activity": pocket.section("FRA", lambda c: "This section is about play and space. Ferrets need hours out of the cage every day." + (f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""),
        [("Hours out of the cage", lambda x: f"{x.r['out_hours']:g} a day" if x.r.get("out_hours") is not None else None), ("Cage", lambda x: " x ".join(f"{v:g}" for v in x.r["cage"]) + " inches" if "cage" in x.r else None), ("Room temperature", YES), ("Vet-ordered rest", lambda x: "Yes" if x.c.rest else None)], [space], [],
        ("less play, wobbly legs, or panting", ["Play time: every day", "Room temperature check: daily in summer"], ["Setting up a ferret play room", "Games ferrets love"], ["Multi-level wire cage", "Play tunnel", "Room thermometer"])),
    "behavioral": pocket.section("FRB", "This section looks at how safe and settled {name} is: the play area, company, biting and sleep.",
        [("Lives with other ferrets", "company"), ("Behaviors", "behaviors"), ("Hammock or sleeping place", "hiding_place"), ("Ferret-proof play area", "proofed")], [], [home],
        ("hard biting, hiding, or fights", ["Ferret-proofing check: before every play session", "Toy swap: weekly"], ["Ferret-proofing a room", "Stopping play bites", "Introducing two ferrets"], ["Hammock or sleep sack", "Door and gap blockers", "Hard, safe toys"])),
    "hygiene": pocket.section("FRH", "This section covers {name}'s litter box, bedding, ears, nails and teeth.",
        [("Cage floor", "floor"), ("Litter", "litter"), ("Bedding washed", "bedding_washed"), ("Litter box cleaned", "litter_clean"), ("Ears", "ears"), ("Nails", "nails"), ("Skin, fur and lumps", "skin"), ("Eyes", "eyes")], [routine], [],
        ("dark ear wax, itching, or bad breath", ["Litter box: daily", "Bedding: weekly", "Nails: every 1-2 weeks"], ["Trimming ferret nails", "Cleaning ferret ears"], ["Paper litter", "Pet toothpaste", "Small nail clipper"])),
}
