"""Section layout of the bird Health Scorecard: same order as the cat and horse reports. REQUIRED sections must be on every bird report."""
from ..exotic.core import card, close, pairs, table, told, weight_text, _list

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your bird?"],
    "medical": ["Fumes: the hidden danger", "Check-ups", "Weigh every week", "Bird germs and your family", "New birds: 30 days apart", "Lead, zinc and other metals", "Normal signs, and when to call", "Care calendar", "First-aid kit"],
    "nutritional": ["What to aim for", "The food bowl", "Vegetables and fruit", "Calcium, grit and vitamins", "Water", "Safe foods vs. foods to never give"],
    "activity": ["How much", "Practical ways to do it", "Sample day", "Safe time out of the cage", "Wings", "Adjust activity for condition and age"],
    "behavioral": ["Company", "Sleep", "Toys and food puzzles", "Reading your bird", "Safe vs. unsafe home"],
    "hygiene": ["Care routine", "Cage cleaning", "Droppings: what's normal", "Baths", "Perches and feet", "Nails and beak", "Air and light"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["BD18"]


def medical(x):
    c, a = x.c, x.a
    b = [told([("Nonstick at home", a.get("nonstick")), ("Cage place", a.get("cage_place")), ("Smoke or sprays", a.get("smoke")), ("Last check-up", a.get("last_vet_visit")), ("Weighed", a.get("weighing")), ("Weight, last month", a.get("weight_change")), ("Eggs or chicks", None if a.get("breeding_status") == "No" else a.get("breeding_status")),
               ("New bird", a.get("new_bird")), ("Conditions", _list(a.get("conditions"))), ("Past injuries or surgeries", _list(a.get("surgeries"))), ("Allergies", _list(a.get("allergies"))), ("Allergy confirmed by a vet", a.get("allergy_confirmed")), ("Lays eggs", a.get("lays_eggs")), ("Other animals", _list(a.get("other_pets"))), ("They share space", a.get("pet_contact")), ("Contact with wildlife", a.get("wildlife")), ("People who need extra care", _list([p for p in a.get("household") or [] if p != "None of these"])), ("Medicines", _list(a.get("medications"))), ("Supplements", _list(a.get("supplements"))), ("Microchip or band", a.get("chip"))])]
    b += pairs(x.these("VM07", "VM11", "VM01", "VM02", "VM03", "VM06", "VM04", "VM05", "VM08", "VM10"))
    b.append(table("Normal signs, and when to call", ["Check", "Normal", "Call a vet"], [["**Posture**", "Upright, sleek, perching on one or both feet", "Fluffed up, low on the perch or on the cage floor"], ["**Breathing**", "Silent, beak closed", "Tail bobs, or breathing is fast, hard or noisy. This is an emergency"], ["**Eating**", "Busy with food through the day", "Eating less, or not eating"],
        ["**Voice and mood**", "Usual talking, singing and play", "Quiet, sleepy or a changed voice"], ["**Eyes and nostrils**", "Bright, open, dry", "Red, swollen, cloudy, runny or squinting"], ["**Weight**", "Steady on the gram scale", "Down by about 10%"]], ["BD01", "BD11"] + OWN))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["Vet check-up", "Yearly" + (", or twice a year at this age" if c.senior else ""), "With a vet who treats birds"], ["Weight", "Weekly", "In grams, before breakfast"], ["Nonstick and metal check at home", "Twice a year", "Pans, heaters, toys, cage clips"], ["Nails, beak and feet look-over", "Weekly", ""], ["New bird", "30 days in its own room", "Plus a vet check"]], ["BD11", "BD14", "BD15"] + OWN))
    b += pairs([card("First-aid kit", bullets=["Gram scale and a small carrier", "Styptic powder or cornstarch, for nails and beak tips only", "Clean gauze and a soft towel", "A heat pad or lamp that can keep a box at 80-85°F, with a thermometer", "Phone numbers: your bird vet, the nearest emergency clinic that sees birds, and Pet Poison Helpline 1-800-213-6680 (a fee applies)"], note="A sick bird loses heat fast. Keep it warm, dark and quiet on the way to the vet. If you warm a whole room while you wait, 80-90°F is fine.", src=["BD11", "BD13", "BD31", "BD34"])])
    b += pairs(x.rest("VM"))
    b += close("fluffed feathers, a change in droppings, a quieter voice, or a new sneeze", ["Check-up: yearly", "Weigh-in: weekly", "Home hazard check: twice a year"], ["Weighing a bird on a perch scale", "Spotting illness early", "Making a safe travel carrier"], ["Gram scale with perch", "Travel carrier", "Styptic powder"])
    return f"This section covers what keeps {c.name} safe: clean air, yearly check-ups, a weekly weigh-in, and the signs that can't wait. Birds hide illness, so small changes matter." + (f" It also covers her care while she is {c.expecting_text}." if c.expecting else ""), b


def nutritional(x):
    c, a, t = x.c, x.a, x.s["targets"]
    b = [told([("Foods", _list(a.get("foods"))), ("Pellets", a.get("pellet_share")), ("Nectar diet", a.get("nectar")), ("Vegetables", a.get("veg")), ("People food", a.get("people_food")), ("Cuttlebone or mineral block", a.get("calcium")), ("Water", a.get("water")), ("Appetite", a.get("appetite")), ("Weight", weight_text(a)), ("Breastbone", a.get("body_condition"))])]
    b.append(table("What to aim for", ["Food", f"Share for {c.name}", "Note"], [["Pellets", t["pellets"], "Sized for the beak"], ["Vegetables, with a little fruit", t["veg"], "Dark green and orange first"], ["Seeds and nuts", t["seeds"], "Best used for training"], ["Cuttlebone or mineral block", "Always there", "Calcium"], ["Water", "Fresh daily", "Two sources"]],
                   {"Budgie (parakeet)": ["BD32", "BD04"], "Lovebird": ["BD33", "BD04"], "Parrotlet": ["BD18", "BD04"], "Canary": ["BD25"]}.get(c.p["breed"]) or {"Small parrot": ["BD24", "BD04"], "Finch or canary": ["BD26"], "Dove or pigeon": ["BD27"], "Nectar parrot": ["BD17"], "Other": ["BD04"]}.get(c.p["group"], ["BD10", "BD04"]), after=[t["diet_note"] + ". {{red}}"] if t["diet_note"] else None, note="Vets give slightly different shares, so we show shares instead of spoonfuls. Ask your vet for an amount in grams. {{red}}"))
    b += pairs(x.these("VN08", "VN05", "VN04", "VN01", "VN02", "VN03", "VN06", "VN07"))
    b.append(table("Safe foods vs. foods to never give", ["Good choices", "Never give"], [["Pellets made for your kind of bird" if c.p["group"] != "Nectar parrot" else "Nectar made for lories", "**Avocado and guacamole, every part**"], ["Kale, romaine, broccoli, bell pepper", "**Chocolate, coffee, tea and energy drinks**"], ["Cooked sweet potato, carrot, squash", "**Alcohol**"], ["Cooked brown rice, quinoa and well-cooked beans", "**Salty, sugary or fried food**"], ["A little berry, melon, mango or apple flesh", "**Fruit pits and apple seeds; onion and garlic; raw or dried beans**"], ["Plain almonds or walnuts, now and then, for larger parrots", "**Peanuts, which can carry mold; dog or cat food**"]], ["BD02", "BD03", "BD04"] + OWN, note="If your bird eats something poisonous, go to a vet now, or call Pet Poison Helpline on the way: 1-800-213-6680 (a fee applies). {{red}}"))
    b += pairs(x.rest("VN"))
    b += close("switching to pellets, a picky appetite, weight change, or which vegetables to try", ["Vegetables: daily", "Water change: daily", "Weigh-in: weekly, or daily while changing food"], ["Switching from seeds to pellets", "Chop: a week of vegetables in one go", "Feeling the breastbone"], ["Pellets", "Stainless steel dishes", "Cuttlebone", "Foraging toys"])
    return f"This section sets out what {c.name} should eat. Poor diet is one of the most common causes of illness in pet birds, and it can be fixed slowly and safely.", b


def activity(x):
    c, a = x.c, x.a
    finch = c.p["group"] == "Finch or canary"
    b = [told([("Room to flap", a.get("wing_room")), ("Hours out of the cage", f"{a['out_hours']:g}" if a.get("out_hours") not in (None, "") else None), ("Wings", a.get("wings")), ("Vet-ordered rest", "Yes" if a.get("vet_rest") == "Yes" else None)])]
    how = dict(x.rule("VA01") or x.rule("VA02") or x.rule("VA03"), title="How much")
    ideas = ["Fly or flap from hand to perch for a treat.", "A climbing rope or ladder to a play stand.", "Paper cups with food twisted inside.", "Two-minute training games: step up, turn, touch a target."]
    day = ["**Morning:** uncover, fresh food and water, time out of the cage and a bath", "**Midday:** foraging toys and a rest", "**Evening:** time out with the family, vegetables, then a calm wind-down", "**Night:** 10-12 hours of dark and quiet"]
    if finch:
        ideas = ["Perches at each end of a long cage, with a clear flight path.", "Fresh greens clipped to the bars.", "A shallow bath in the morning.", "Natural branches, swapped often."]
        day = ["**Morning:** fresh food, water and a bath", "**Midday:** flying, singing and greens on the bars", "**Evening:** a quiet hour before dark", "**Night:** 10-12 hours of dark and quiet"]
    if c.expecting or c.rest:
        ideas = ["Low perches, with food and water close by.", "A quiet room and a steady routine.", "No new toys, visitors or cage moves."]
        day = ["**Morning:** fresh food and water, and a quick look at droppings", "**Midday:** peace and quiet", "**Evening:** vegetables and a calm check", "*Call your vet if food is left untouched.*"]
    elif c.senior:
        ideas = ["Lower perches and a padded cage floor in case of falls.", "Flat perches for sore feet.", "Short, gentle training games."]
    b += pairs([how, card("Practical ways to do it", bullets=ideas, note="Ideas, not rules. {{red}}", src=OWN), card("Sample day", day, src=OWN + ["BD12"])] + x.these("VA04", "VA05"))
    b.append(table("Adjust activity for condition and age", ["Condition or stage", "Do", "Avoid"], [["**Overweight**", "Food in several places, climbing, flapping on the hand", "A full bowl beside the favorite perch"], ["**Senior or arthritis**", "Low, wide, soft perches; ramps", "Smooth, thin rods and long drops"], ["**Trimmed wings**", "Climbing toys, padded floor", "High perches; going outside loose"], ["**Breathing trouble**", "Rest until the vet clears it", "Dusty rooms and flying games"], ["**Young bird**", "Short, calm sessions with many new things", "Long sessions and loud rooms"]] + ([[f"**{c.expecting_text.capitalize()}**", "Peace, warmth and food close by", "Handling the belly, or moving the nest"]] if c.expecting else []), OWN))
    b += pairs(x.rest("VA"))
    b += close("less flying or climbing, falling, or a drooping wing", ["Time out: morning and evening" if not finch else "Flight path check: weekly", "Toy and perch swap: every 2 weeks", "Window and fan check: every time the door opens"], ["Bird-proofing a room", "Teaching step up", "Easy foraging toys from paper"], ["Play stand", "Climbing rope or ladder", "Flight cage"])
    return f"This section is about room to fly, climb and flap." + (f" Activity isn't scored while {c.he} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}." if c.expecting or c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Company", a.get("company")), ("Behaviors", _list(a.get("behaviors"))), ("Toys", a.get("toys")), ("Sleep", f"{a['sleep_hours']:g} hours" if a.get("sleep_hours") not in (None, "") else None)])]
    b += pairs(x.these("VB07", "VB02", "VB03", "VB06", "VB01", "VB04", "VB05"))
    b.append(table("Reading your bird", ["You see or hear", "It often means", "What to do"], [["Grinding the beak softly at bedtime", "Relaxed", "Say good night"], ["Preening, then a quick shake", "Content", "Enjoy it"], ["Pinned eyes, flared tail, raised neck", "Very excited or about to bite", "Give space"], ["Wings held away, begging", "Wants food or attention, or is too hot", "Check the room temperature"], ["Fluffed up, eyes half shut in the daytime", "Often illness", "See a vet today"], ["Tail bobbing with each breath", "Trouble breathing", "Go to a vet now"]], OWN + ["BD01"], note="Body language guide by Spencera, apart from the illness signs. {{red}}"))
    b.append(table("Safe vs. unsafe home", ["Safer choices", "Avoid"], [["Stainless steel, cast iron or PTFE-free pans", "Nonstick pans, liners and heaters"], ["A family room, cage against a wall", "Kitchens, windows in full sun, air vents"], ["Stainless steel clips and bowls", "Galvanized wire, lead weights, cheap metal toys"], ["Toys of paper, palm and soft wood", "Mirrors, frayed rope and small bells"], ["Closed windows and lids, fans off", "Open water, ceiling fans, open doors"], ["Dogs and cats in another room", "Any pet alone with a bird"]], ["BD02", "BD05"] + OWN))
    b += pairs(x.rest("VB"))
    b += close("plucking, new biting, long screaming, or nesting", ["Bedtime: same time every night", "Toy swap: every 2 weeks", "Training: 5 minutes a day"], ["Reading bird body language", "Helping a bird that plucks", "A better bedtime"], ["Foraging toys", "Shreddable toys", "Sleep cage"])
    return f"This section looks at how settled {c.name} is: company, sleep, toys and habits. A sudden change in behavior is often a health sign.", b


def hygiene(x):
    c, a = x.c, x.a
    b = [told([("Liner changed", a.get("liner")), ("Liner", a.get("liner_type")), ("Dishes washed", a.get("dishes")), ("Cage scrubbed", a.get("scrub")), ("Bath or misting", a.get("bath")), ("Perches", a.get("perches")), ("Nails", a.get("nails")), ("Beak", a.get("beak")), ("Eyes", _list(a.get("eyes"))), ("Feathers and feet", _list(a.get("feathers")))])]
    b.append(table("Care routine", ["Task", "How often", "How"], [["**Liner**", "Daily", "Plain paper. Look at the droppings first."], ["**Dishes**", "Daily", "Hot, soapy water. Rinse and dry."], ["**Perches and toys**", "Weekly", "Scrub, rinse and dry fully."], ["**Whole cage**", "Monthly or more", "Bird in another room. Rinse well."], ["**Bath or mist**", "Most days", "Plain lukewarm water, in the morning."], ["**Nails, beak, feet**", "Weekly look", "Trim nails only when they curl or catch."]], ["BD08", "BD06"] + OWN))
    b += pairs(x.these("VH01", "VH02", "VH03", "VH04", "VH05", "VH06") + x.rest("VH"))
    b += close("odd droppings, sore feet, a flaky beak, or dull feathers", ["Liner and dishes: daily", "Bath: most days", "Cage scrub: monthly"], ["A two-minute bird health check", "Trimming nails safely", "Choosing the right perches"], ["Natural wood perches", "Bird bath", "Bird-safe cage cleaner"])
    return f"This section covers {c.name}'s cage, feathers, feet and air. A clean cage protects the lungs, and yours too.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
