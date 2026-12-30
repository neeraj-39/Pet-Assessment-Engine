"""Section layout of the hamster Health Scorecard: same order as the rabbit and guinea pig reports. REQUIRED sections must be on every hamster report."""
from ..shared import small
from ..shared.core import card, close, pairs, table, told, weight_text, _list

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your hamster?"],
    "medical": ["Check-ups, and no vaccines", "Weigh every week", "Wet tail and diarrhea", "Teeth and cheek pouches", "Normal things that look worrying", "Medicines that can harm", "Keep your family safe", "Normal signs, and when to call", "Care calendar"],
    "nutritional": ["Daily amounts", "Main food", "Fresh food and treats", "Water", "The food stash", "Safe foods vs. foods to never give"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "No exercise balls, and time outside the cage", "Heat, cold and torpor", "Adjust activity for condition and age"],
    "behavioral": ["One hamster, one home", "Awake at night, asleep by day", "Handling and bites", "Digging, nests and chewing", "Reading your hamster", "Safe vs. unsafe home"],
    "hygiene": ["Care routine", "Cage cleaning", "Bedding and floor", "Skin, coat and sand baths", "Bottom, feet and nails", "Eyes, ears and nose"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["HS12"]


def medical(x):
    c, a = x.c, x.a
    b = [told([("Last check-up", a.get("last_vet_visit")), ("Weighed", a.get("weighing")), (c.fix.capitalize() + " status", c.fix_text), ("Breeding status", None if a.get("breeding_status") == "No" else a.get("breeding_status")), *small.told_history(a, _list), ("Kind of home", a.get("enclosure")), ("Where", a.get("living")), *small.told_home(a, _list)])]
    b += pairs(x.these("SM09", "SM01", "SM02", "SM03", "SM04", "SM05", "SM06", "SM07", "SM11", "SM08", "SM12"))
    b.append(table("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Eats and stores food in the evening", "Not eating, or eating less: see a vet today"], ["**Droppings**", "Small, dark, dry and firm", "Runny, bloody or black: see a vet today. No droppings at all is an emergency"], ["**Temperature**", "About 97-102°F", "Only measure if a vet has shown you how"],
        ["**Breathing**", "Quiet and even", "Fast, noisy or clicking is an emergency"], ["**Pee**", "Pale to creamy", "Blood or straining: see a vet today. No pee at all is an emergency"], ["**Movement**", "Busy at night", "Hunched, wobbly or very quiet in the evening: see a vet today"]], ["HS02", "HS03", "HS06", "HS11"] + OWN))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Yearly" + (", or twice a year at this age" if c.senior else ""), "With teeth, cheek pouches and a droppings test"], ["Weight", "Weekly", "In grams, on the same scale"], ["Teeth and bottom check", "Weekly; the bottom daily", "In the evening"], ["Wheel and cage check", "Weekly", "Look for sharp edges and gaps"], ["Vaccines", "Not needed", ""]], ["HS02", "HS05", "HS07"] + OWN))
    b += pairs(x.rest("SM"))
    b += close("a wet bottom, a new lump, sneezing, or losing weight", ["Check-up: yearly", "Weigh-in: weekly", "Bottom check: every evening"], ["Weighing a hamster", "Spotting wet tail early", "Packing for a vet visit"], ["Small travel carrier", "Kitchen scale in grams", "Soft towel"])
    return f"This section covers what keeps {c.name} safe: yearly check-ups, a weekly weigh-in, and the gut, tooth and age-related problems that hit hamsters hardest." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""), b


def nutritional(x):
    c, a, t = x.c, x.a, x.s["targets"]
    b = [told([("Foods", _list(a.get("foods"))), ("Dry food a day", a.get("food_amount")), ("Dry food, weighed", f"{a['food_grams']:g} g a day" if a.get("food_grams") not in (None, "") else None), ("Treats", a.get("treats")), ("Water", a.get("water")), ("Appetite", a.get("appetite")), ("Teeth and mouth", a.get("teeth")), ("Weight", weight_text(a)), ("Body condition", a.get("body_condition"))])]
    why = "she needs more now" if c.expecting else "still growing" if c.months < 3 else "a thin hamster needs a check first"
    b.append(table("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Pellets, lab blocks or complete food", t["food"] if t.get("food") else "No limit shown", "15-20% protein" if t.get("food") else "Ask your vet: " + why], ["Fresh vegetables", "A piece the size of an ear", "Take out what isn't eaten {{red}}"], ["Fruit, nuts and seeds", "Not for now" if c.heavy else "A tiny piece, a few times a week", "All treats together: at most 10% of the food"], ["Water", "Always there", "Fresh every day"]], ["HS01", "HS05", "HS07", "HS14"] + OWN))
    b += pairs(x.these("SN07", "SN05", "SN02", "SN04", "SN01", "SN03", "SN06", "SN08"))
    b.append(table("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Hamster pellets, lab blocks, complete hamster food", "**Chocolate, and anything sugary or salty**"], ["Cucumber, broccoli, romaine, bell pepper", "**Onion and garlic**"], ["A sliver of apple with no seeds, now and then", "**Apple seeds and almonds**"], ["A few plain seeds as a treat", "**Raw beans and raw potato**"], ["Plain, unsprayed hay to nibble and nest in", "**Citrus, red meat and sticky foods that block the cheek pouches**"]], ["HS07"] + OWN, note="If your hamster eats something poisonous, go to a vet now. Hamsters can't vomit. {{red}}"))
    b += pairs(x.rest("SN"))
    b += close("a picky appetite, runny droppings, weight change, or " + ("food for her and the pups" if c.expecting else "changing from seeds"), ["Dry food: once a day, in the evening", "Old fresh food out: every day", "Stash check: weekly"], ["Reading a hamster food label", "Feeding a mother hamster" if c.expecting else "Changing from seeds to pellets", "Safe vegetables in tiny portions"], ["Pelleted hamster food", "Water bottle and brush", "Small ceramic bowl"])
    return f"This section sets out what {c.name} should eat in a day. The main point is simple: a complete food first, and only a taste of anything else.", b


def activity(x):
    c, a, r, t = x.c, x.a, x.r, x.s["targets"]
    b = [told([("Cage floor", f"{a['cage_length']:g} x {a['cage_width']:g} inches ({r['cage_sqin']} sq in)" if "cage_sqin" in r else None), ("Floor", a.get("floor")), ("Wheel", a.get("wheel")), ("Exercise ball", a.get("ball")), ("Room temperature", {"Yes": "65-79°F", None: None}.get(a.get("room_temp"), a.get("room_temp"))), ("Vet-ordered rest", "Yes" if a.get("vet_rest") == "Yes" else None)])]
    how = dict(x.rule("SA01") or x.rule("SA02") or x.rule("SA03"), title="How much")
    ideas = ["Food scattered in the bedding, not only in a bowl.", "Cardboard tubes and boxes to climb through.", "A digging corner filled with extra-deep paper bedding.", "A sand dish to roll in."]
    day = ["**Morning:** a quick look, fresh water, then leave your hamster to sleep", "**Evening:** the day's food, a bottom check, and a few calm minutes together", "**Night:** wheel, digging and exploring", "*Hamsters do most of their running after dark.*"]
    if c.expecting or c.rest:
        ideas = ["One level, with the nest in a quiet corner.", "Food and water close to the nest.", "Plenty of plain tissue to nest in."]
        day = ["**Morning:** fresh water and a quick look, without touching the nest", "**Evening:** food, and a check that yesterday's food was eaten", "**Night:** peace and quiet", "*Call your vet if food is left untouched.*"]
    elif c.senior:
        ideas = ["Everything on one level.", "Food scattered close to the nest.", "Soft, deep bedding and a low-sided sand dish."]
    b += pairs([how, card("Practical ways to do it", bullets=ideas, note="Ideas, not rules. {{red}}", src=OWN), card("Sample day", day, src=OWN)] + x.these("SA04", "SA05"))
    b.append(table("Adjust activity for condition and age", ["Condition or stage", "Do", "Avoid"], [["**Overweight**", "More floor, a good wheel, scattered food", "Seeds and a full bowl"], ["**Older hamsters**", "One level, extra warmth, food close by", "Ramps, high shelves and cold rooms"], ["**Limping or an injury**", "A small, flat space until the vet has checked it", "The wheel, tubes and shelves"], ["**Under 3 months**", "Short, gentle handling in the evening", "Balls, crowds and food changes"]] + ([[f"**{c.expecting_text.capitalize()}**", "Quiet, one-level space", "Handling, balls and trips"]] if c.expecting else []), ["HS01", "HS03"] + OWN))
    b += pairs(x.rest("SA"))
    b += close("running less, limping, or sleeping more than usual", ["Wheel check: weekly", "Toy swap: weekly", "Room temperature check: daily in summer and winter"], ["Choosing the right wheel", "Building a big bin cage", "Setting up a safe play pen"], [f"Solid {t['wheel_in']}-inch or larger wheel", "Large cage or bin", "Room thermometer"])
    return f"This section is about space to run and dig. Hamsters cover a lot of ground at night." + (f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Lives with other hamsters", a.get("company")), ("Behaviors", _list(a.get("behaviors"))), ("Nest box or hiding place", a.get("hiding_place")), ("Bedding depth", a.get("burrow")), ("Safe things to chew", a.get("chews"))])]
    b += pairs(x.these("SB01", "SB07", "SB02", "SB03", "SB04", "SB05", "SB06"))
    b.append(table("Reading your hamster", ["You see or hear", "It often means", "What to do"], [["Stretching, yawning, grooming", "Relaxed", "A good time to say hello"], ["Standing up, ears forward", "Curious or alert", "Stay still and speak softly"], ["Freezing, or ears flat back", "Scared", "Move away and try again later"], ["Teeth chattering or hissing", "Back off", "Don't pick up"], ["Rubbing hips or belly along things", "Marking home", "Nothing: it's normal"], ["Hunched, scruffy, quiet at night", "Illness or pain", "See a vet today"]], OWN + ["HS02"], note="Body language guide by Spencera, apart from the illness signs. {{red}}"))
    b.append(table("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A solid floor and a solid wheel", "Wire floors and wire wheels"], ["Deep paper bedding", "Cotton fluff, cedar and pine"], ["A quiet room with a steady temperature", "Sunny windows, vents and cold garages"], ["Doors closed with a clip", "Loose lids and wide bar gaps"], ["Other pets kept out of the room", "Dogs, cats and ferrets near the cage"]], ["HS01", "HS02", "HS07"] + OWN, after=small.shared_space(c)))
    b += pairs(x.rest("SB"))
    b += close("sudden biting, hiding, bar chewing, or fights", ["Evening hello: daily", "Toy and hide swap: weekly"], ["Picking up a hamster", "Taming in ten evenings", "Making a burrow box"], ["Nest box", "Wooden chews", "Paper bedding"])
    return f"This section looks at how settled {c.name} is: company, sleep, handling, digging and chewing. A hamster that hides at night may be ill.", b


def hygiene(x):
    c, a = x.c, x.a
    b = [told([("Bedding", a.get("bedding")), ("Wet bedding removed", a.get("spot_clean")), ("Whole cage cleaned", a.get("full_clean")), ("Nails", a.get("nails")), ("Skin, fur and lumps", _list(a.get("skin"))), ("Eyes", _list(a.get("eyes")))])]
    b.append(table("Care routine", ["Task", "How often", "How"], [["**Spot clean**", "Daily", "Remove wet bedding and old fresh food."], ["**Whole cage**", "Weekly", "Scent-free soap, rinse, dry, new bedding, plus a handful of the old dry nest."], ["**Bowl and bottle**", "Daily", "Wash the bowl; check and brush the spout."], ["**Bottom check**", "Daily", "Look for wet or dirty fur in the evening."], ["**Coat**", "Twice a week" if c.p["coat"] == "Long" else "Not needed", "Soft toothbrush, short strokes." if c.p["coat"] == "Long" else "Short-haired hamsters groom themselves."], ["**Nails**", "Weekly look", "Ask a vet to trim them if they curl."], ["**Sand dish**", "Once or twice a week", "15-20 minutes, then take it out."]], ["HS07"] + OWN))
    b += pairs(x.these("SH01", "SH02", "SH03", "SH04", "SH05") + x.rest("SH"))
    b += close("a wet bottom, bald patches, flaky skin, or runny eyes", ["Spot clean: daily", "Cage clean: weekly", "Bottom check: daily"], ["A one-minute hamster health check", "Cleaning a cage without the stress", "Setting up a sand bath"], ["Paper bedding", "Sand dish", "Scent-free soap"])
    return f"This section covers {c.name}'s cage, bedding, coat and nails. The evening bottom check matters most: it catches wet tail early.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
