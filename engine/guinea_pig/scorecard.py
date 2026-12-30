"""Section layout of the guinea pig Health Scorecard: same order as the cat and horse reports. REQUIRED sections must be on every guinea pig report."""
from ..shared import small
from ..shared.core import card, close, cups, pairs, table, told, weight_text, _list

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your guinea pig?"],
    "medical": ["Check-ups, and no vaccines", "Weigh every week", "Teeth", "Breathing infections", "Bladder stones", "Medicines that can kill", "Keep your family safe", "Normal signs, and when to call", "Care calendar"],
    "nutritional": ["Daily amounts", "Vitamin C, every day", "Hay first", "Greens and vegetables", "Water", "Vitamin C in common foods", "Safe foods vs. foods to never give"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "Heat, cold and safety", "No wheels or balls", "Adjust activity for condition and age"],
    "behavioral": ["Company", "Handling", "Reading your guinea pig", "Safe vs. unsafe home"],
    "hygiene": ["Care routine", "Cage cleaning", "Feet", "Brushing and coat", "Nails", "Baths and the grease gland", "Eyes, ears and nose"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["GP12"]


def medical(x):
    c, a = x.c, x.a
    b = [told([("Last check-up", a.get("last_vet_visit")), ("Weighed", a.get("weighing")), (c.fix.capitalize() + " status", c.fix_text), ("Breeding status", None if a.get("breeding_status") == "No" else a.get("breeding_status")), ("Pups before", a.get("had_litter")),
               ("Droppings", a.get("droppings")), *small.told_history(a, _list), ("Kind of home", a.get("enclosure")), ("Where", a.get("living")), *small.told_home(a, _list)])]
    b += pairs(x.these("GM09", "GM01", "GM02", "GM03", "GM04", "GM06", "GM07", "GM08", "GM05", "GM13", "GM12", "GM11"))
    b.append(table("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Eating**", "Grazes on and off all day and squeaks for greens", "Eats a little less: see a vet today. Not eating is an emergency"], ["**Droppings**", "Many, dry and bean-shaped", "Soft: call a vet. No droppings, or fewer or smaller than usual, is an emergency"], ["**Temperature**", "101.5-103°F", "Outside that range. Only measure if a vet has shown you how"],
        ["**Breathing**", "Quiet, through the nose", "Clicking, wheezing, heaving sides or an open mouth"], ["**Pee**", "Clear to cloudy yellow", "Blood, straining, squeaking, or none"], ["**Movement**", "Walks freely, jumps for joy", "Stiff, limping, swollen joints, or sitting hunched"]], ["GP01", "GP04", "GP06", "GP13", "GP16"] + OWN))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Yearly" + (", or every 6 months at this age" if c.senior else ""), "With a look at the back teeth"], ["Weight", "Weekly", "Same scale, same time of day"], ["Feet check", "Weekly", "Do it with the weigh-in"], ["Nails", "Every few weeks", ""], ["New pellets", "Every 90 days or sooner", "By the milling date on the bag"], ["Vaccines", "None needed", ""]], ["GP01", "GP04"] + OWN))
    b += pairs(x.rest("GM"))
    b += close("eating less, crusty eyes, a new lump, or hair loss", ["Check-up: yearly", "Weigh-in: weekly", "Nail trim: every few weeks", "Fresh pellets: every 90 days"], ["Weighing a guinea pig", "Spotting illness early", "Packing for a vet visit"], ["Small pet carrier", "Kitchen scale in grams", "Styptic powder"])
    return f"This section covers what keeps {c.name} safe: yearly check-ups, a weekly weigh-in, and the lung, tooth and bladder problems that hit guinea pigs hardest." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""), b


def nutritional(x):
    c, a, t = x.c, x.a, x.s["targets"]
    q = f"{a['pellet_quantity']:g} {a['pellet_units']}" if a.get("pellet_quantity") not in (None, "") else a.get("pellet_units")
    b = [told([("Grass hay", a.get("hay")), ("Alfalfa", a.get("alfalfa")), ("Vitamin C", _list(a.get("vitamin_c"))), ("Pellets", q), ("Pellet type", a.get("pellet_type")), ("Greens", a.get("greens")), ("Treats", a.get("treats")), ("Water", a.get("water")), ("Appetite", a.get("appetite")), ("Teeth and mouth", a.get("teeth")), ("Weight", weight_text(a)), ("Body condition", a.get("body_condition"))])]
    b.append(table("Daily amounts", ["Food", f"For {c.name}", "Note"], [["Grass hay", "Always there", "About 80% of the diet"], ["**Vitamin C**", (f"{t['vitamin_c_mg']}-{t['vitamin_c_max_mg']} mg" if t.get("vitamin_c_max_mg") else f"at least {t['vitamin_c_mg']} mg") if t.get("vitamin_c_mg") else "10-25 mg per kg", "From vegetables or a tablet, not from drops in the water"],
        ["Leafy greens", f"about {cups(t['greens_cups'])}" if t.get("greens_cups") else "1/2 cup per 2 lb", "Two or three kinds, washed"], ["Bell pepper", "1-2 tablespoons, chopped", "The easiest daily vitamin C"],
        ["Pellets", f"{t['pellet_tbsp']} tablespoon{'s' if t['pellet_tbsp'] != '1' else ''}" if t.get("pellet_tbsp") else "No limit shown", "Plain guinea pig pellets" if t.get("pellet_tbsp") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 6 else "a thin guinea pig needs a check first")],
        ["Fruit or carrot", "none for now" if c.heavy else "a 1/2-inch piece, a few times a week", "A treat, not a food group"], ["Water", "Always there, no limit", "Fresh every day"]], ["GP03", "GP16", "GP17"], intro=f"Worked out for {weight_text(a)}." if weight_text(a) else None))
    b += pairs(x.these("GN08", "GN06", "GN05", "GN01", "GN02", "GN03", "GN04", "GN07"))
    b.append(table("Vitamin C in common foods", ["Food", "How good a source", "How often"], [["Bell pepper, red or yellow", "Excellent", "Daily"], ["Kale, parsley, turnip greens", "Excellent, but high in calcium", "A few times a week"], ["Broccoli, red cabbage", "Good, but can cause gas", "Small amounts"], ["Orange or strawberry", "Good, but sugary", "A small piece, now and then"], ["Romaine, leaf lettuce, cilantro", "Some", "Daily"], ["Pellets", "Good when fresh, then fades", "Use within 90 days of milling"]], ["GP02", "GP04"] + OWN, note="How often is Spencera's suggestion. {{red}}"))
    b.append(table("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Timothy, orchard or meadow hay", "**Chocolate, caffeine, onion and garlic**"], ["Bell pepper, romaine, cilantro", "**Avocado**"], ["Small amounts of parsley, kale, broccoli", "**Rhubarb, potato leaves and green potato, tomato leaves**"], ["A small piece of apple with no seeds, now and then", "**Bread, cereal, seeds, nuts, dried beans and corn**"], ["Plain guinea pig pellets", "**Rabbit pellets, yogurt drops, dairy and meat**"]], ["GP03", "GP07"] + OWN, note="If your guinea pig eats something poisonous, go to a vet now. Guinea pigs can't vomit. {{red}}"))
    b += pairs(x.rest("GN"))
    b += close("a picky appetite, soft droppings, weight change, or which vitamin C to use", ["Bell pepper: daily", "Hay top-up: twice a day", "Pellet bag date check: monthly"], ["Easy daily vitamin C", "Building a hay-first menu", "Introducing new greens safely"], ["Timothy hay", "Hay rack", "Water bottle and brush", "Tablespoon measure for pellets"])
    return f"This section sets out what {c.name} should eat in a day. Two things matter most: hay that never runs out, and vitamin C every single day.", b


def activity(x):
    c, a, r = x.c, x.a, x.r
    b = [told([("Cage", f"{a['cage_length']:g} x {a['cage_width']:g} inches ({r['cage_sqft']:g} sq ft)" if "cage_sqft" in r else None), ("Guinea pigs in it", f"{c.pigs}"), ("Floor", a.get("floor")), ("Floor time", a.get("floor_time")), ("Room temperature", {"Yes": "65-75°F", None: None}.get(a.get("room_temp"), a.get("room_temp"))), ("Vet-ordered rest", "Yes" if a.get("vet_rest") == "Yes" else None)])]
    how = dict(x.rule("GA01") or x.rule("GA02") or x.rule("GA03"), title="How much")
    ideas = ["Tunnels and boxes with two doors.", "A trail of greens around the pen.", "A pile of hay with pellets hidden inside.", "A fleece forest: strips of fleece hung over a frame."]
    day = ["**Morning:** fresh hay, pellets and water, and a quick look at everyone eating", "**Afternoon:** quiet time with hides and hay", "**Evening:** greens and bell pepper, then floor time together", "*Guinea pigs nap in short bursts all day and night.*"]
    if c.expecting or c.rest:
        ideas = ["One level, no ramps.", "Hay, water and a hide close together.", "Soft, deep bedding."]
        day = ["**Morning:** fresh hay, pellets and water, and check that breakfast is eaten", "**Afternoon:** peace and quiet", "**Evening:** greens, bell pepper and clean bedding", "*Call your vet if a meal is missed.*"]
    elif c.senior:
        ideas = ["Everything on one level.", "Soft fleece underfoot.", "Greens hand-fed a little further away each day."]
    b += pairs([how, card("Practical ways to do it", bullets=ideas, note="Ideas, not rules. {{red}}", src=OWN), card("Sample day", day, src=OWN)] + x.these("GA04", "GA05"))
    b.append(table("Adjust activity for condition and age", ["Condition or stage", "Do", "Avoid"], [["**Overweight**", "Food spread around the pen, more floor time", "Wire floors; a bowl that's always full"], ["**Senior or arthritis**", "One level, low-sided hides, soft fleece", "Ramps and slippery floors"], ["**Sore feet**", "Clean, dry, soft bedding", "Wire, wet bedding and rough towels"], ["**Hairless breeds**", "Fleece to hide in, a warm room", "Drafts and direct sun"], ["**Under 6 months**", "Short, free play in a safe pen", "Gaps to squeeze through"]] + ([[f"**{c.expecting_text.capitalize()}**", "Quiet, one-level space", "Lifting, baths and new animals"]] if c.expecting else []), ["GP04", "GP06"] + OWN))
    b += pairs(x.rest("GA"))
    b += close("moving less, stiff legs, or lying down a lot", ["Floor time: every evening", "Pen check for gaps and cords: weekly", "Toy swap: weekly"], ["Setting up a floor-time pen", "Making a fleece forest", "Building a bigger cage from panels"], ["Playpen panels", "Fleece liners", "Tunnels and hides"])
    return f"This section is about space to move. Guinea pigs need floor, not height." + (f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Company", a.get("company")), ("Behaviors", _list(a.get("behaviors"))), ("Hiding places", a.get("hiding_place"))])]
    b += pairs(x.these("GB01", "GB06", "GB02", "GB03", "GB04", "GB05"))
    b.append(table("Reading your guinea pig", ["You see or hear", "It often means", "What to do"], [["Jumping straight up and twisting (popcorning)", "Joy", "Enjoy it"], ["Loud wheeking", "Food, please!", "Feed at steady times"], ["Low, steady purr with a relaxed body", "Content", "Carry on"], ["Short, sharp purr and stiff body", "Annoyed or worried", "Stop and give space"], ["Teeth chattering", "Back off", "Separate, or put your hand away"], ["Hunched, fluffed up, quiet", "Illness or pain", "See a vet today"]], OWN + ["GP01"], note="Body language guide by Spencera, apart from the illness signs. {{red}}"))
    b.append(table("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A hide for each guinea pig, with two exits", "One small hide to fight over"], ["Walls at least 10 inches high and good airflow", "Glass tanks and closed plastic bins"], ["A solid floor with soft bedding", "Wire floors"], ["A quiet family room, out of drafts and sun", "Garages, kitchens and sunny windows"], ["Other pets kept out", "Rabbits, dogs, cats and ferrets sharing the space"]], ["GP04", "GP08"] + OWN, after=small.shared_space(c) + [f"{c.name} has no hiding place. A cardboard box with two doors is enough to start."] if a.get("hiding_place") == "No" else small.shared_space(c)))
    b += pairs(x.rest("GB"))
    b += close("sudden biting, fighting, hiding, or chewing fur", ["Lap time: daily", "Hide and toy swap: weekly"], ["Picking up a guinea pig", "Introducing a new friend", "What guinea pig sounds mean"], ["Hides with two exits", "Lap fleece", "Chew toys"])
    return f"This section looks at how settled {c.name} is: company, hiding, handling and sounds. A quiet guinea pig is often a sick one.", b


def hygiene(x):
    c, a = x.c, x.a
    b = [told([("Bedding", a.get("bedding")), ("Wet bedding removed", a.get("spot_clean")), ("Whole cage cleaned", a.get("full_clean")), ("Brushing", f"{a['brushing']:g} a week" if a.get("brushing") not in (None, "") else None), ("Nails", a.get("nails")), ("Feet check", a.get("foot_check")), ("Skin, fur, lumps and feet", _list(a.get("skin"))), ("Eyes", _list(a.get("eyes")))])]
    b.append(table("Care routine", ["Task", "How often", "How"], [["**Spot clean**", "Daily", "Remove wet bedding, droppings and old greens."], ["**Whole cage**", "Weekly", "Mild soap or white vinegar, rinse, dry, new bedding."], ["**Water bottle**", "Daily refill, weekly brush", "Check that the spout drips."], ["**Brushing**", {"Long": "Daily", "Hairless": "Not needed"}.get(c.p["coat"], "Weekly"), "Soft brush, short strokes."], ["**Feet and bottom**", "Weekly", "Look for redness, scabs and stuck droppings."], ["**Nails**", "Every few weeks", "Clip the clear tip only."], ["**Bath**", "Only when dirty", "Warm water, guinea pig shampoo, dry fully."]], ["GP01", "GP04"] + OWN))
    b += pairs(x.these("GH01", "GH02", "GH03", "GH04", "GH05", "GH06") + x.rest("GH"))
    b += close("a sore foot, flaky skin, bald patches, or crusty eyes", ["Spot clean: daily", "Cage clean: weekly", "Feet check: weekly", "Nail trim: every few weeks"], ["A two-minute guinea pig health check", "Trimming nails without a struggle", "Cleaning the grease gland" if c.male else "Bathing safely"], ["Paper bedding", "Soft brush", "Small nail clipper"])
    return f"This section covers {c.name}'s cage, feet, coat and nails. Clean, dry bedding protects both the feet and the lungs.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
