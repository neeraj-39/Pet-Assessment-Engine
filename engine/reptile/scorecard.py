"""Section layout of the reptile Health Scorecard: same order as the other animals. Activity covers room to move, and hygiene covers heat, light and cleaning. REQUIRED sections must be on every reptile report."""
from ..shared.core import card, close, pairs, table, told, _list

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your reptile?"],
    "medical": ["When your reptile seems unwell", "A vet who treats reptiles", "Salmonella and your family", "New reptiles: kept apart first", "Normal signs, and when to act", "Care calendar", "Reptile first-aid kit"],
    "nutritional": ["What it eats", "Water", "Good food habits vs. what to avoid"],
    "activity": ["Room to move", "Finding a new home", "Setting up the space"],
    "behavioral": ["Living alone or together", "Places to hide", "Day and night", "Handling", "Reading your reptile"],
    "hygiene": ["Habitat targets", "Heat and temperature", "UVB light", "What covers the floor", "Cleaning", "Habitat care routine"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["RP30"]
GENERAL = {"RN01": ["RP01"], "RN02": ["RP30"], "RN05": ["RP01"], "RA01": ["RP01"], "RH01": ["RP01"], "RH02": ["RP01", "RP02", "RP05"], "RH03": ["RP01", "RP04"], "RB01": ["RP06", "RP01"], "RB04": ["RP07", "RP30"]}


def kind(x, id):
    """A card whose rule lists every kind's care sheet: keep only the general sources and this kind's own."""
    cd = x.rule(id)
    if cd:
        p = x.c.p
        own = [p[k] for k in ("care_source", "life_source", "climate_source") if p.get(k)]
        cd["sources"] = list(dict.fromkeys(GENERAL[id] + own)) or GENERAL[id]
    return cd


def _floor(x):
    cd = x.rule("RH04")
    cd["sources"] = ["RP01"] + (["RP33"] if x.a.get("breed") in ("Western hognose snake", "Sand boa (Kenyan or other)") else [])
    return cd


def _clean(x):
    cd = x.rule("RH05")
    cd["sources"] = ["RP01", "RP07"] + (["RP16"] if x.c.p["group"] == "Aquatic turtle" else [])
    return cd


def _n(v, unit=""):
    return None if v in (None, "") else f"{float(v):g}{unit}"


NORMAL = {
    "snake": [["**Breathing**", "Calm, mouth closed", "Gasping, wheezing, bubbles at the nose, or often holding the mouth open"], ["**Eating**", "Takes its meals (may skip one before a shed)", "Refuses food for over a month, or loses weight"],
              ["**Eyes**", "Clear (cloudy for a few days before a shed)", "Cloudy outside a shed, or stuck eye caps after one"], ["**Mouth**", "Pink and clean", "Cheesy material, red spots or sores"],
              ["**Skin**", "Smooth scales; sheds in one piece", "Blisters, brown or red belly scales, tiny moving dots (mites), or stuck shed"], ["**Movement**", "Alert, tongue flicking, grips gently when held", "Limp, star-gazing, or can't turn itself the right way up"],
              ["**Droppings**", "Formed, with white urates, a few days after a meal", "Runny for days, bloody, or none with a swollen belly"]],
    "lizard": [["**Breathing**", "Calm, mouth closed (may gape under the lamp to cool down)", "Gasping, wheezing, or bubbles at the nose"], ["**Eating**", "Eats at its usual times", "Refuses food and loses weight"],
               ["**Eyes and nose**", "Clear and open", "Swollen, shut, or a runny nose"], ["**Mouth and jaw**", "Pink and clean; firm jaw", "Sores, cheesy material, or a soft, swollen jaw"],
               ["**Skin**", "Smooth; sheds in patches", "Burns, tiny moving dots (mites), or stuck shed on the toes or tail"], ["**Movement**", "Alert, walks and climbs well", "Limp, trembling, or dragging the back legs"],
               ["**Droppings**", "Formed, with white urates", "Runny for days, bloody, or none with a swollen belly"]],
    "water": [["**Breathing**", "Calm, no sounds", "Wheezing, bubbles at the nose, or breathing with the mouth open"], ["**Eating**", "Eats eagerly at feeding time", "Refuses food and loses weight"],
              ["**Eyes and ears**", "Clear and open; flat sides of the head", "Swollen or shut eyes, or a bulge behind the eye (ear)"], ["**Shell**", "Hard and smooth", "Soft spots, pits, white patches, or a bad smell"],
              ["**Swimming**", "Swims level and dives easily", "Floats lopsided, or can't dive"], ["**Basking**", "Climbs out to bask most days", "Basks all day and won't go in the water, or never basks"],
              ["**Droppings**", "Formed", "Runny for days, or bloody"]],
    "land": [["**Breathing**", "Calm, no sounds", "Wheezing, bubbles at the nose, or breathing with the mouth open"], ["**Eating**", "Eats its greens every day", "Refuses food and loses weight"],
             ["**Eyes and ears**", "Clear and open; flat sides of the head", "Swollen or shut eyes, or a bulge behind the eye (ear)"], ["**Shell**", "Hard and smooth", "Soft spots, pits, a bad smell, or bumpy, pyramid-shaped plates"],
             ["**Beak and nails**", "Neat and worn down", "Overgrown or cracked"], ["**Movement**", "Alert, walks well, lifts its shell off the ground", "Limp, dragging its legs, or very sleepy"],
             ["**Droppings**", "Formed, with white urates", "Runny for days, or bloody"]]}
FOOD_HABITS = {
    "snake": [["Thawed frozen prey, warmed to room temperature", "**Live rodents left in the enclosure**"], ["Prey about as wide as the thickest part of the body", "Prey clearly bigger than that"],
              ["Feeding on paper or in a separate tub", "Feeding on loose bedding"], ["Weighing monthly", "Feeding more often because it looks hungry {{red}}"]],
    "lizard": [["Food made for this kind, with calcium as your vet advises", "**Dog food, cat food or meat** {{red}}"], ["Gut-loaded insects, no bigger than the space between its eyes", "Wild-caught insects {{red}}"],
               ["Fresh greens daily for plant and mixed eaters", "Iceberg lettuce as the main green {{red}}"], ["Taking out uneaten live insects", "Leaving live crickets in overnight"]],
    "water": [["Turtle pellets plus greens and water plants", "Feeding as much as it will eat {{red}}"], ["Feeding in a separate tub, or removing leftovers", "Leftover food left to rot in the tank"],
              ["Calcium as your vet advises", "**Raw meat, dog food or cat food** {{red}}"], ["More greens as it grows up", "Feeder fish as the main food {{red}}"]],
    "land": [["Mostly leafy greens, weeds and grass hay", "Fruit as an everyday food {{red}}"], ["Calcium as your vet advises", "**Meat, insects, dog food or cat food** (except red-footed tortoises)"],
             ["Washed greens and plants you can name", "Wild plants you can't identify {{red}}"], ["A shallow dish of water to soak in", "Iceberg lettuce as the main green {{red}}"]]}
INTRO_FOOD = {"snake": "Snakes need whole prey of the right size, fed at the right interval for their age.", "lizard": "Lizards need the right food for their kind and, for most, calcium and vitamin powder: diet problems are behind many lizard illnesses.",
              "water": "Water turtles need a mix of pellets, greens and a little animal food that changes as they grow, plus calcium.", "land": "Tortoises and box turtles need a high-fiber diet of greens and hay, plus calcium: diet problems are behind many shell and bone illnesses."}
READING = {
    "snake": [["Moving between the warm and cool ends", "Normal: it is managing its temperature", "Nothing"], ["Tongue flicking", "Exploring and smelling", "Enjoy it"], ["Dull skin and cloudy eyes", "A shed is coming", "Raise humidity a little; offer a humid hide"],
              ["Curling into a tight ball (ball pythons)", "Scared", "Put it down gently and handle less"], ["Hissing or striking", "Fear", "Move slowly; handle less"], ["Pushing on the lid for hours", "Stress, space or temperature", "Check heat, hides and size"],
              ["Soaking in the water bowl all the time", "Mites, or too hot", "Check for tiny moving dots and check the warm side"]],
    "lizard": [["Basking, then moving to the cool end", "Normal: it is managing its temperature", "Nothing"], ["Sitting with the mouth open under the lamp", "Cooling down", "Check the warm spot isn't too hot"], ["Dull, patchy skin", "A shed is coming", "Raise humidity a little; offer a humid hide"],
               ["Head bobbing or arm waving", "Communicating; it may see its reflection {{red}}", "Cover the lower glass if it goes on"], ["Black beard or dark colors for hours", "Stress, cold or illness", "Check the heat; see a vet if it goes on"],
               ["Running at the glass", "Stress, space or temperature", "Check heat, hides and size"], ["Hiding all day and not eating", "Too cool, stressed or unwell", "Check the heat; see a vet if it goes on"]],
    "water": [["Basking under the lamp, then swimming", "Normal: it is warming up and drying off", "Nothing"], ["Diving away when you come close", "Shy, which is normal", "Let it come to you"], ["Scratching at the glass", "Wants more space, or sees its reflection {{red}}", "Check the tank size"],
              ["Basking all day and won't swim", "Water too cold or dirty", "Check the water temperature and filter"], ["Never basking", "Basking spot too cool or hard to reach", "Check the dock and lamp"], ["Female restless and trying to climb out", "May want to lay eggs", "See the eggs card; ask your vet"]],
    "land": [["Basking in the morning, then eating and exploring", "Normal: it is warming up", "Nothing"], ["Pulling into its shell when you come close", "Shy, which is normal", "Move slowly; let it come out"], ["Pacing or scratching at the walls", "Wants more space, or sees out through glass {{red}}", "Check the pen size; cover clear walls"],
             ["Digging a lot", "Natural, or a female looking to lay eggs", "Give deep soil; ask your vet if she seems restless"], ["Sleepy, not basking, not eating", "Too cool or unwell", "Check the heat; see a vet if it goes on"], ["Ramming or biting another tortoise", "Males fighting", "Separate them"]]}
WATCH = {"snake": "stuck shed, a runny nose, skipped meals, or a lump", "lizard": "stuck shed, a runny nose, a thin tail, or a lump", "water": "swollen eyes, a soft shell, cloudy water, or skipped meals",
         "land": "swollen eyes, a soft or bumpy shell, skipped meals, or a lump"}


def fkey(c):
    return c.family if not c.turtle else ("water" if c.p["group"] == "Aquatic turtle" else "land")


def medical(x):
    c, a = x.c, x.a
    b = [told([("Last check-up", a.get("last_vet_visit")), ("Parasite test", a.get("fecal")), ("Came from", a.get("origin")), ("New reptile, last 3 months", a.get("new_reptile")), ("Weighed", a.get("weighing")), ("Eggs", a.get("eggs") if not c.male else None),
               ("Brumation now", a.get("brumation")), ("Conditions", _list(a.get("conditions"))), ("Past injuries or surgeries", _list(a.get("surgeries"))), ("Medicines", _list(a.get("medications"))), ("Hand washing", a.get("handwash")), ("Cleaned in", a.get("cleaned_where")),
               ("People who need extra care", _list([p for p in a.get("household") or [] if p != "None of these"]))])]
    b += pairs(x.these("RM07", "RM01", "RM02", "RM03", "RM04", "RM05", "RM06", "RM09"))
    rows = NORMAL[x.c.family if not x.c.turtle else ("water" if x.c.p["group"] == "Aquatic turtle" else "land")]
    b.append(table("Normal signs, and when to act", ["Check", "Normal", "Act on this"], rows, ["RP03", "RP04"] + ([c.p["care_source"]] if c.p["care_source"] else []) + OWN))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["Check temperatures and look it over", "Daily", "Feeding time is a good moment"], ["Weigh", "Monthly", "Write it down: weight loss is often the first sign"], ["Check-up with a reptile vet", "Yearly", "Bring a fresh dropping for a parasite test"],
        ["UVB bulb", "On the maker's schedule, often every 6-12 months", "UVB fades before the light does"], ["New reptiles", "Kept apart until a vet has checked them", "Ask your vet how long {{red}}"]], ["RP04", "RP01", "RP05", "RP03"] + OWN))
    b += pairs([card("Reptile first-aid kit", bullets=["Two digital thermometers, or a temperature gun", "A humidity gauge", "A kitchen scale that weighs in grams", "A small carry box with paper towels", "A spare UVB bulb and heat bulb", "Phone number of a vet who treats reptiles"], note="Set this up before you need it. {{red}}", src=OWN), x.rule("RM08")] + x.rest("RM"))
    b += close(WATCH[fkey(c)], ["Weigh: monthly", "Check-up: yearly", "Parasite test: yearly"], ["A two-minute reptile health check", "How to weigh your reptile", "Finding a reptile vet"], ["Digital thermometer", "Gram scale", "Carry box"])
    return f"This section covers what keeps {c.name} safe: a vet who knows reptiles, new reptiles kept apart, germs at home, and the signs that can't wait. Reptiles hide illness until late, so small changes matter.", b


def nutritional(x):
    c, a = x.c, x.a
    body = {"Ideal": "Ideal", "Thin": "Thin", "Overweight": "Overweight"}.get(a.get("body_condition"), a.get("body_condition"))
    b = [told([("Foods", _list(a.get("foods"))), ("Insects", _list(a.get("insects"))), ("Live prey", a.get("live_prey")), ("Prey size", a.get("prey_size")), ("Fed", a.get("feed_every")), ("Eats", a.get("feed_where")), ("Greens", a.get("greens")), ("Insects gut-loaded", a.get("gutload")), ("Calcium powder", a.get("calcium")), ("Multivitamin", a.get("multivitamin")),
               ("Water", a.get("water")), ("Appetite", a.get("appetite")), ("Not eating for", a.get("refusing_for")), ("Weight over the last month", a.get("weight_change")), ("Body shape", body)])]
    b += pairs([x.rule("RN06"), kind(x, "RN01"), x.rule("RN03"), kind(x, "RN02"), x.rule("RN04"), kind(x, "RN05"), x.rule("RN07")])
    rows = FOOD_HABITS[fkey(c)]
    b.append(table("Good food habits vs. what to avoid", ["Do", "Avoid"], rows, (["RP12", "RP13", "RP01"] if c.snake else ["RP01"] + ([c.p["care_source"]] if c.p["care_source"] else [])) + OWN))
    b += pairs(x.rest("RN"))
    remind = ["Feeding: every 1-2 weeks for adults", "Weigh: monthly"] if c.snake else (["Fresh greens: daily"] if c.p["diet"] in ("Omnivore", "Herbivore") else ["Feeding: on its usual schedule"]) + ["Calcium and multivitamin: on your vet's plan", "Weigh: monthly"]
    k = fkey(c)
    videos = {"snake": ["Thawing frozen prey safely", "Choosing the right prey size"], "lizard": ["Gut-loading insects", "Dusting food with calcium"], "water": ["Feeding a water turtle", "Keeping the tank clean at feeding time"], "land": ["Building a tortoise salad", "Safe and unsafe plants"]}[k]
    gear = {"snake": ["Frozen feeders", "Feeding tongs"], "lizard": ["Calcium powder", "Feeding tongs"], "water": ["Turtle pellets", "Cuttlebone"], "land": ["Grass hay", "Calcium powder"]}[k]
    topics = {"snake": "skipped meals, prey size, or switching to frozen prey", "lizard": "a picky eater, which insects to buy, or what greens to offer", "water": "how much to feed, pellets, or what greens to offer", "land": "what greens to buy, safe plants, or a tortoise that won't eat"}[k]
    b += close(topics, remind, videos, gear)
    return f"This section sets out how to feed {c.name}. " + INTRO_FOOD[fkey(c)], b


def activity(x):
    c, a = x.c, x.a
    b = [told([("Enclosure size", a.get("enclosure") or a.get("land_enclosure")), ("Water in the tank", _n(a.get("water_gal"), " gallons")), ("Height", _n(a.get("height_in"), " inches")), ("Length", _n(a.get("length_ft"), " feet")),
               ("Length" if not c.turtle else "Shell length", _n(a.get("length_in"), " inches")), ("Dry basking spot", a.get("basking_dock")),
               ("Places to climb or dig", a.get("climb")), ("Hospital enclosure", a.get("vet_rest"))])]
    first = kind(x, "RA01") or x.rule("RA02")
    b += pairs([dict(first, title="Room to move")] + x.these("RA03", "RA04", "RA05"))
    rows = [["**Place**", "A quiet room away from windows, drafts and heaters", "Direct sun through glass: it can overheat the enclosure"], ["**Lid**", "A secure, locking lid with mesh for air", "Loose lids: reptiles are good escape artists"],
            ["**Heat**", "Lamps over one end, on a thermostat, out of reach", "Heat rocks and unguarded bulbs"], ["**Layout**", "Warm end, cool end, a hide at each, water at the cool side", "One hide, or food and water under the lamp {{red}}"]]
    b.append(table("Setting up the space", ["Part", "Do", "Avoid"], rows, ["RP01"] + OWN, note="Setup guide by Spencera, with heat advice from Merck. {{red}}"))
    b += pairs(x.rest("RA"))
    b += close("a bigger enclosure, a reptile that escapes, or building a pen", ["Measure your reptile: every 3 months"], ["Choosing the right enclosure size", "Building a safe basking spot"], ["Enclosure", "Locking lid", "Basking dock" if c.p["group"] == "Aquatic turtle" else "Climbing branches"])
    return f"For reptiles, this section is about room to move, climb and get away from the heat. A small enclosure also can't hold a proper warm end and cool end." + (f" It isn't scored while {c.name} is under treatment." if c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Lives", a.get("housing_with")), ("Two or more males", a.get("males_together")), ("Hiding places", a.get("hides")), ("Humid hide", a.get("humid_hide")), ("Lights", a.get("light")), ("Behaviors", _list(a.get("behaviors")))])]
    b += pairs([x.rule("RB05"), kind(x, "RB01")] + x.these("RB02", "RB03") + [kind(x, "RB04")])
    rows = READING[fkey(c)]
    b.append(table("Reading your reptile", ["You see", "It often means", "What to do"], rows, ["RP03", "RP04", "RP02"] + OWN, note="Body language guide by Spencera, apart from the illness signs. {{red}}"))
    b += pairs(x.rest("RB"))
    b += close("biting, hiding, glass rubbing, or two reptiles that fight", ["Light timer check: monthly"], ["Handling your reptile safely", "Reading reptile body language"], ["Light timer", "Hides"])
    return f"This section looks at how settled {c.name} is: living alone or together, hiding places, day and night, and handling. Stress lowers a reptile's defenses.", b


def hygiene(x):
    c, a, p = x.c, x.a, x.c.p
    b = [told([("Temperature checked with", a.get("thermometer")), ("Warm spot", _n(a.get("warm_f"), "°F")), ("Cool end", _n(a.get("cool_f"), "°F")), ("Water", _n(a.get("water_f"), "°F")), ("Humidity", _n(a.get("humidity"), "%")), ("Heat source", a.get("heat")), ("Water heater", a.get("water_heater")), ("Can touch the heater", a.get("heat_guard")),
               ("UVB light", a.get("uvb")), ("UVB bulb replaced", a.get("uvb_age")), ("Glass or plastic under the UVB", a.get("uvb_glass")), ("Floor", a.get("substrate")), ("Droppings removed", a.get("spot_clean")), ("Bedding replaced", a.get("deep_clean")), ("Filter", a.get("filter")),
               ("Water changed", a.get("water_change")), ("Last shed", a.get("shed")), ("Shell", a.get("shell")), ("Beak and nails", a.get("beak"))])]
    yours = lambda v: v or "Not known"
    ask = "Ask your vet"
    rows = [["**Warm spot**", f"{p['warm_low_f']}-{p['warm_high_f']}°F" if c.known else ask, yours(_n(a.get("warm_f"), "°F"))]]
    if c.p["group"] != "Aquatic turtle":
        rows.append(["**Cool end**", f"About {p['cool_low_f']}°F" if c.known else ask, yours(_n(a.get("cool_f"), "°F"))])
    if c.p["group"] == "Aquatic turtle":
        rows.append(["**Water**", f"{p['water_low_f']}-{p['water_high_f']}°F" if p["water_low_f"] else ask, yours(_n(a.get("water_f"), "°F"))])
    else:
        hum = f"{p['humidity_low']}-{p['humidity_high']}%" if p["humidity_low"] and p["humidity_high"] else f"Under {p['humidity_high']}%" if p["humidity_high"] else ask
        rows.append(["**Humidity**", hum, yours(_n(a.get("humidity"), "%"))])
    rows += [["**UVB**", "Needed" if p["uvb"] == "required" else "Recommended", yours(a.get("uvb"))], ["**Light**", "10-14 hours a day, dark at night", yours(a.get("light"))]]
    src = ["RP01", "RP02"] + ([p["care_source"]] if p["care_source"] else []) + (["RP17"] if c.p["group"] == "Aquatic turtle" else [])
    b.append(table("Habitat targets", ["Check", "Target", "Yours"], rows, list(dict.fromkeys(src)), note="Measure air temperature with a digital thermometer; a temperature gun reads surfaces, such as the basking rock. {{red}}"))
    aqua = c.p["group"] == "Aquatic turtle"
    b += pairs([kind(x, "RH01"), kind(x, "RH02"), kind(x, "RH03")] + x.these("RH06") + [_floor(x), _clean(x)] + x.these("RH07", "RH08"))
    rows = [["**Droppings" + ("" if c.turtle else ", shed skin") + " and food**", "Daily", "Remove with a scoop; disinfect it after."], ["**Temperatures**", "Daily", "The basking spot and the water." if aqua else "Both ends."], ["**Water dish**", "Weekly or sooner", "Scrub and refill; daily if it is soiled."],
            ["**Water change**" if aqua else "**Bedding**", "Weekly" if aqua else "Monthly", "25% of the water, same temperature." if aqua else "Replace it all."], ["**Whole setup**", "Every 3 months", "Take apart and disinfect; rinse well."]]
    b.append(table("Habitat care routine", ["Task", "How often", "How"], rows, ["RP01", "RP07"] + (["RP16"] if aqua else []), note="Clean in a laundry sink, tub or outdoors, never the kitchen."))
    b += pairs(x.rest("RH"))
    b += close("a temperature you aren't sure about, " + ("cloudy water" if aqua else "a bumpy shell" if c.turtle else "stuck shed") + ", or a new UVB bulb", ["Temperatures: daily", "Bedding: monthly", "UVB bulb: on the maker's schedule"], ["Setting up heat and UVB", "Measuring temperatures the right way", "A safe deep clean"], ["Thermostat", "UVB bulb", "Digital thermometer"])
    return f"For reptiles, the habitat does the work a body does for us: it sets the temperature, the light and the cleanliness. This section keeps {c.name}'s home right.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
