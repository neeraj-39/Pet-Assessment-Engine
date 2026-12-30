"""Section layout of the rabbit Health Scorecard: same order as the cat and horse reports. REQUIRED sections must be on every rabbit report."""
from ..shared import small
from ..shared.core import R, card, close, cups, pairs, table, told, weight_text, _list

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your rabbit?"],
    "medical": ["RHDV2 vaccine", "Gut stasis: the biggest risk", "Teeth", "Check-ups", "Medicines that can kill", "Keep your family safe", "Normal signs, and when to call", "Care calendar"],
    "nutritional": ["Daily amounts", "Hay first", "Leafy greens", "Water", "Night droppings are food", "Safe foods vs. foods to never give"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "Heat and safety", "Adjust activity for condition and age"],
    "behavioral": ["Company", "Chewing", "Handling", "Reading your rabbit", "Safe vs. unsafe home"],
    "hygiene": ["Care routine", "Bottom check and flystrike", "Brushing", "Nails", "Feet and floor", "Litter box and cage", "Ears and eyes"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["RB13"]


def medical(x):
    c, a = x.c, x.a
    b = [told([("RHDV2 vaccine", a.get("vac_rhd")), ("Last check-up", a.get("last_vet_visit")), (c.fix.capitalize() + " status", c.fix_text), ("Breeding status", None if a.get("breeding_status") == "No" else a.get("breeding_status")), ("Droppings", a.get("droppings")),
               *small.told_history(a, _list), ("Flea and tick prevention", a.get("flea_prevention")), ("Flea or tick product", a.get("flea_product") if a.get("flea_prevention") == "Yes" else None), ("Where", a.get("living")), *small.told_home(a, _list)])]
    b += pairs(x.these("LM07", "LM01", "LM02", "LM03", "LM04", "LM05", "LM06", "LM11", "LM09", "LM12", "LM13", "LM10"))
    b.append(table("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [
        ["**Eating**", "Nibbles hay on and off all day", "Eats a little less, or refuses a favorite food: see a vet today. Not eating is an emergency"], ["**Droppings**", "Many, round, dry and about the same size", "Strung together or soft: call a vet. No droppings, or fewer or smaller than usual, is an emergency"],
        ["**Temperature**", "About 101.5-104°F", "Under 100.4°F or over 105°F"], ["**Breathing**", "Quiet, through the nose; the nose twitches", "Noisy, open mouth, or a runny nose"],
        ["**Pee**", "Clear yellow to orange or reddish-brown, often cloudy", "Bright or dark blood, or thick like paste. Straining is an emergency"], ["**Posture**", "Relaxed, stretched out or loafing", "Hunched, grinding teeth, or pressing the belly down"]],
        ["RB01", "RB04", "RB05", "RB14", "RB17"] + OWN, note="Our two main sources give slightly different normal temperatures, so the range here covers both. Only take a temperature if a vet has shown you how."))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["RHDV2 vaccine", "Two doses 3 weeks apart, then yearly", "Ask when your clinic holds vaccine days"], ["Vet check-up", "Yearly" + (", or twice a year at this age" if c.senior else ""), "With a look at the back teeth"],
        ["Weight", "Every 2 weeks", "Same scale, same time of day"], ["Nails", "Every 1-2 months", ""], ["Droppings test", "At check-ups", "Bring a few fresh droppings"], ["Bottom check", "Daily", "Twice a day in warm weather"]], ["RB01", "RB10", "RB14"] + OWN))
    b += pairs(x.rest("LM"))
    b += close("a refused treat, a runny nose, a dirty bottom, or whether to book surgery", ["RHDV2 booster: yearly", "Check-up: yearly", "Weigh-in: every 2 weeks", "Nail trim: every 1-2 months"],
               ["Checking your rabbit's droppings and belly", "Weighing a rabbit without stress", "Packing for a vet visit"], ["Pet carrier with a top door", "Kitchen or baby scale", "Soft grooming brush"])
    return f"This section covers what keeps {c.name} safe: the one vaccine rabbits need, the gut and teeth problems that hit rabbits hardest, check-ups, and the signs that can't wait." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""), b


def nutritional(x):
    c, a, t = x.c, x.a, x.s["targets"]
    q = f"{a['pellet_quantity']:g} {a['pellet_units']}" if a.get("pellet_quantity") not in (None, "") else a.get("pellet_units")
    b = [told([("Hay", a.get("hay")), ("Hay type", a.get("hay_type")), ("Pellets", q), ("Pellet type", a.get("pellet_type")), ("Greens", a.get("greens")), ("Treats", a.get("treats")), ("Water", a.get("water")), ("Appetite", a.get("appetite")), ("Teeth and mouth", a.get("teeth")),
               ("Weight", weight_text(a)), ("Body condition", a.get("body_condition"))])]
    rows = [["Grass hay", "Always there", "A pile as big as your rabbit, topped up twice a day"], ["Leafy greens", "Ask your vet at this age" if c.months < 3 else f"about {cups(t['greens_cups'])}" if t.get("greens_cups") else "1 cup per 2 lb", "Three or more kinds, washed" + R],
            ["Pellets", f"up to {t['pellet_tbsp']} tablespoon{'s' if t['pellet_tbsp'] != 1 else ''}" if t.get("pellet_tbsp") else "No limit shown", "Plain, timothy-based" if t.get("pellet_tbsp") else "Ask your vet: " + ("she needs more now" if c.expecting else "still growing" if c.months < 12 else "a thin rabbit needs a check first")],
            ["Fruit", "none for now" if c.heavy or c.months < 12 else "up to 1-2 teaspoons", "A treat, not a food group"], ["Water", "Always there", "Fresh every day"]]
    b.append(table("Daily amounts", ["Food", f"For {c.name}", "Note"], rows, ["RB02", "RB06"], intro=(f"Worked out for {t['feed_lb']:g} lb, the top of the usual range for the breed, not today's weight." if c.r.get("feed_lb") != c.lb else f"Worked out for {weight_text(a)}.") if t else None))
    b += pairs(x.these("LN07", "LN05", "LN04", "LN01", "LN02", "LN03", "LN06", "LN08"))
    b.append(table("Safe foods vs. foods to never give", ["Good choices", "Never give"], [
        ["Grass hay: timothy, orchard, meadow, oat", "**Chocolate, and anything with caffeine**"], ["Romaine, red or green leaf lettuce, carrot tops", "**Rhubarb leaves, raw beans, potato shoots and green potato**"], ["Bell pepper, endive, squash", "**Lily of the valley, calla lily, azalea, aloe, philodendron**"],
        ["Small amounts of kale, parsley, dandelion, collards", "**Bread, crackers, cereal, oats, corn, seeds and nuts**"], ["A thin slice of apple with no seeds, now and then", "**Yogurt drops and other sweet pet treats; bananas and grapes**"]], ["RB02", "RB05", "RB06"], note="If your rabbit eats something from the right-hand column that is poisonous, go to a vet now. Rabbits can't vomit. {{red}}"))
    b += pairs(x.rest("LN"))
    b += close("a picky appetite, soft droppings, weight gain, or changing to a new pellet", ["Hay top-up: twice a day", "Greens: daily", "Weigh-in: every 2 weeks", "Hay order: when a week's supply is left"],
               ["Building a hay-first menu", "Introducing new greens safely", "Feeling for body condition"], ["Grass hay", "Hay rack", "Heavy ceramic water bowl", "Tablespoon measure for pellets"])
    return f"This section sets out what {c.name} should eat in a day. For rabbits the order is simple: hay, then greens, then a few pellets. Getting it right protects the gut and the teeth.", b


def activity(x):
    c, a = x.c, x.a
    b = [told([("Where", a.get("housing")), ("Room to hop, run, stretch and stand up", a.get("run_space")), ("Floor", a.get("floor")), ("Vet-ordered rest", "Yes" if a.get("vet_rest") == "Yes" else None), ("Body condition", a.get("body_condition"))])]
    how = x.rule("LA01") or x.rule("LA02") or x.rule("LA05")
    how = dict(how, title="How much")
    ideas = ["A digging box with paper strips or soil.", "Cardboard boxes with two doors cut in them.", "Tunnels, low platforms and a stool to jump on.", "Pellets hidden in a toilet-roll tube stuffed with hay."]
    if c.expecting or c.rest:
        ideas = ["A quiet pen on one level.", "Soft, non-slip floor.", "Hay, water and litter close together."]
    elif c.senior:
        ideas = ["Low ramps instead of jumps.", "Rugs so the feet don't slip.", "Short, gentle games with food."]
    elif c.months < 6:
        ideas = ["A rabbit-proof pen, checked for gaps every day.", "Boxes and tunnels, swapped weekly.", "Short, calm visits from people, several times a day."]
    day = ["**Early morning:** fresh hay, greens and a run while the house is quiet", "**Daytime:** rest in a shady hiding place with hay in reach", "**Evening:** a long run, a food puzzle, and the bottom check", "*Rabbits are most active at dawn and dusk.*"]
    if c.expecting or c.rest:
        day = ["**Morning:** fresh hay, water and a quick look at appetite and droppings", "**Daytime:** peace and quiet", "**Evening:** greens, clean litter and a gentle check", "*Call your vet if a meal is missed.*"]
    b += pairs([how, card("Practical ways to do it", bullets=ideas, note="Ideas, not rules. {{red}}", src=["RB03"] + OWN), card("Sample day", day, src=OWN)] + x.these("LA03", "LA04"))
    b.append(table("Adjust activity for condition and age", ["Condition or stage", "Do", "Avoid"], [["**Overweight**", "Food scattered around the pen, more floor time, soft floors", "Chasing; hard or wire floors"], ["**Senior or arthritis**", "Low steps, rugs, a low-sided litter box", "High jumps and slippery floors"],
        ["**Sore heels**", "Deep, soft, dry bedding", "Bare wood, tile or wire"], ["**Head tilt**", "A small, padded space until the vet clears it", "Heights and stairs"], ["**Under 6 months**", "Short, free play in a safe pen", "Rough handling; gaps to squeeze through"]] + ([[f"**{c.expecting_text.capitalize()}**", "Quiet, one-level space", "Lifting, chasing and new animals"]] if c.expecting else []), ["RB03", "RB06"] + OWN, note="Stop and call a vet if your rabbit drags a leg, breathes with an open mouth or lies stretched out and limp."))
    b += pairs(x.rest("LA"))
    b += close("not hopping as much, a stiff back end, or lying around more", ["Room to run: open all day", "Pen check for gaps and cords: weekly", "Toy swap: weekly"], ["Rabbit-proofing a room", "Making a digging box", "Food puzzles from cardboard"], ["Folding exercise pen", "Play tunnel", "Foam mats and washable rugs"])
    return f"This section is about space to move. It covers how much room {c.name} needs, easy ways to give it, and when to hold back." + (f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Company", a.get("company")), ("Behaviors", _list(a.get("behaviors"))), ("Hiding place", a.get("hiding_place"))])]
    b += pairs(x.these("LB01", "LB07", "LB02", "LB03", "LB05", "LB04", "LB06"))
    b.append(table("Reading your rabbit", ["You see", "It often means", "What to do"], [["Leaping and twisting in the air", "Joy", "Enjoy it"], ["Flopping on the side", "Relaxed and safe", "Leave your rabbit to rest"], ["Thumping a back foot", "Alarm", "Look for the noise or smell, and speak softly"], ["Soft tooth purring while stroked", "Content", "Carry on"],
        ["Loud tooth grinding, hunched", "Pain", "Call a vet today"], ["Ears flat back, lunging", "Fear or guarding", "Give space, and see Company and Handling"]], OWN + ["RB04"], note="Body language guide by Spencera, apart from the pain signs. {{red}}"))
    hide = small.shared_space(c) if a.get("hiding_place") != "No" else small.shared_space(c) + [f"{c.name} has no hiding place. A cardboard box with two exits is enough."]
    b.append(table("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["A box or house with two exits", "Open spaces with nowhere to hide"], ["Cords in hard tubing or lifted up", "Cords and chargers on the floor"], ["Untreated wood, cardboard and wicker", "Painted, treated or glued wood, carpet and foam that gets eaten"], ["A solid floor with rugs", "Wire floors and slippery boards"], ["Pets kept apart, or watched every second", "Dogs, cats and ferrets left alone with a rabbit"], ["A pen with sides about 4 feet high", "Low barriers, open balconies and unfenced yards"]], ["RB03"] + OWN, after=hide))
    b += pairs(x.rest("LB"))
    b += close("sudden biting, hiding, fighting with a friend, or accidents outside the box", ["Company time: every day", "Handling practice: a few minutes, most days", "Chew toys: swap weekly"], ["Picking up a rabbit safely", "Introducing two rabbits", "Litter training in a week"], ["Hide house with two exits", "Cord covers", "Willow and apple-wood chews"])
    return f"This section looks at how settled {c.name} is: company, hiding, chewing and handling. A change in behavior in a rabbit is often the first sign of pain.", b


def hygiene(x):
    c, a = x.c, x.a
    b = [told([("Litter", a.get("litter_type")), ("Litter cleaned", a.get("litter_cleaning")), ("Brushing", f"{a['brushing']:g} a week" if a.get("brushing") not in (None, "") else None), ("Nails", a.get("nails")), ("Bottom and feet check", a.get("bottom_check")), ("Skin, fur and lumps", _list(a.get("skin"))), ("Ears", _list(a.get("ears"))), ("Eyes", _list(a.get("eyes")))])]
    b.append(table("Care routine", ["Task", "How often", "How"], [["**Bottom check**", "Daily; twice a day in warm weather", "Lift the tail. Look for stuck droppings, damp fur, eggs or maggots."], ["**Litter box**", "Daily", "Remove wet litter; add fresh hay."], ["**Whole cage or pen**", "Weekly", "Wash with mild soap or white vinegar, rinse and dry."],
        ["**Brushing**", "Daily" if c.p["coat"] == "Long" else "Twice a week; daily when shedding", "Soft brush, short strokes."], ["**Nails**", "Every 1-2 months", "Clip the clear tip only."], ["**Ears, eyes, feet, chin**", "Weekly", "Look for wax, gunk, bare heels and a wet chin."], ["**Bath**", "Never as routine", "Spot-clean with a damp cloth and dry well."]], ["RB01", "RB10"] + OWN))
    b += pairs(x.these("LH01", "LH05", "LH02", "LH03", "LH04", "LH06") + x.rest("LH"))
    b += close("a messy bottom, dandruff, a wet chin, crusty ears, or sore heels", ["Bottom check: daily", "Litter: daily", "Cage clean: weekly", "Nail trim: every 1-2 months"], ["A two-minute rabbit health check", "Trimming nails without a struggle", "Cleaning a messy bottom safely"], ["Soft slicker brush", "Small nail clipper", "Paper-pellet litter", "Fly screen for hutches"])
    return f"This section covers {c.name}'s coat, feet, nails and litter box. The daily bottom check matters most: it can save a rabbit's life in summer.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
