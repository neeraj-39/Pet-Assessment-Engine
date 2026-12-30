"""Section layout of the fish Health Scorecard: same order as the other animals. Activity covers room to swim, and hygiene covers the water. REQUIRED sections must be on every fish report."""
from ..shared.core import card, close, pairs, table, told, _list
from . import mapping

REQUIRED = {
    "top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", "Have a specific health question about your fish?"],
    "medical": ["When a fish looks sick", "New fish: 30 days apart", "A vet for fish", "Store antibiotics", "Germs and your family", "Normal signs, and when to act", "Care calendar", "First-aid kit for the tank"],
    "nutritional": ["How much and how often", "The right food", "Keep food fresh", "Good food habits vs. what to avoid"],
    "activity": ["Room to swim", "Flow, air and layout", "Finding a new home", "Setting up the space"],
    "behavioral": ["Tank mates", "Places to hide", "Day and night", "Reading your fish"],
    "hygiene": ["Water targets", "Water changes", "Tap water", "Testing the water", "Filter and equipment", "Temperature", "Tank care routine"],
    "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"]}
OWN = ["FS26"]


def _n(v, unit=""):
    return None if v in (None, "") else f"{float(v):g}{unit}"


def medical(x):
    c, a = x.c, x.a
    b = [told([("New fish kept apart first", a.get("quarantine")), ("New fish, last 30 days", a.get("new_fish")), ("Fish that died, last 30 days", a.get("deaths")), ("Illness in this tank", _list(a.get("conditions"))), ("Medicines or treatments", _list(a.get("medications"))), ("Store antibiotics", a.get("otc_antibiotics")),
               ("Vet who treats fish", a.get("fish_vet")), ("Zoanthid corals", a.get("zoanthids")), ("Gloves for cleaning", a.get("gloves")), ("People who need extra care", _list([p for p in a.get("household") or [] if p != "None of these"]))])]
    b += pairs(x.these("FM07", "FM01", "FM02", "FM03", "FM04", "FM05", "FM06", "FM09"))
    b.append(table("Normal signs, and when to act", ["Check", "Normal", "Act on this"], [["**Swimming**", "Steady and level", "Spinning, sinking, floating, or lying on its side"], ["**Breathing**", "Slow, even gill movement", "Gasping at the surface or very fast. This is an emergency"], ["**Eating**", "Comes to food quickly", "Nothing eaten for more than a day"],
        ["**Skin and scales**", "Smooth and bright", "White spots, gold dust, fuzz, sores, or scales sticking out"], ["**Fins**", "Open and whole", "Held tight to the body, ragged or red"], ["**Eyes**", "Clear and flat", "Cloudy, bloody or bulging"], ["**Belly**", "Gently rounded", "Swollen, or sunken in"]], ["FS01", "FS05", "FS11", "FS12", "FS17"]))
    b.append(table("Care calendar", ["Item", "How often", "Note"], [["Look at every fish, the temperature and the equipment", "Daily", "Feeding time is the best moment"], ["Ammonia, nitrite, nitrate and pH", "Weekly", "Daily in a new tank, or when a reading isn't 0"], ["Water change", "Every 2 weeks", "10-25%, weekly for small tanks"], ["New fish", "30 days or more in their own tank", "With their own net"], ["Filter material", "About monthly, or when clogged", "Replace only part at a time {{red}}"], ["Lights", "Check every 6 months", ""]], ["FS01", "FS06", "FS11"] + OWN))
    b += pairs([card("First-aid kit for the tank", bullets=["Liquid test kit for ammonia, nitrite, nitrate and pH", "Thermometer", "Water conditioner", "Battery air pump and air stone", "A spare tank or clean bucket used only for fish", "Soft net", "Phone number of a vet who treats fish"], note="Set this up before you need it. {{red}}", src=OWN), x.rule("FM08")] + x.rest("FM"))
    b += close("white spots, torn fins, a swollen belly, or a fish that hides", ["Fish check: daily at feeding time", "Water test: weekly", "End of the 30 days apart for new fish"], ["Setting up a quarantine tank", "A two-minute fish health check", "How to film your fish for the vet"], ["Water test kit", "Quarantine tank", "Battery air pump"])
    return f"This section covers what keeps {c.name} safe: clean water, new fish kept apart, and knowing the signs that can't wait. Fish hide illness until late, so small changes matter.", b


def nutritional(x):
    c, a = x.c, x.a
    b = [told([("Foods", _list(a.get("foods"))), ("Variety", a.get("variety")), ("Feeds", a.get("feeds")), ("Finished within 2 minutes", a.get("leftovers")), ("Dry food open", a.get("food_age")), ("Appetite", a.get("appetite")), ("Body shape", {"Ideal": "Normal", "Overweight": "Very round"}.get(a.get("body_condition"), a.get("body_condition")))])]
    b += pairs(x.these("FN04", "FN01", "FN02", "FN05", "FN03"))
    b.append(table("Good food habits vs. what to avoid", ["Do", "Avoid"], [["Small meals, finished in 1-2 minutes", "**Food left lying in the tank**"], ["Food made for this kind of fish", "One general flake for every fish"], ["Two or three foods in rotation", "The same food all year"], ["Thaw frozen food first", "Dropping in frozen blocks"], ["Skip a day or use a tested feeder when you travel", "\"Holiday\" food blocks you haven't tried before {{red}}"], ["Vegetables, such as zucchini, for plant eaters", "Bread, and other people food {{red}}"]], ["FS02", "FS11", "FS15", "FS18"] + OWN))
    b += pairs(x.rest("FN"))
    b += close("a picky eater, a thin fish, or how much to feed", ["Feeding: same time each day", "New pack of dry food: every 2 months"], ["How much is one meal?", "Target feeding a shy fish", "Preparing frozen food"], ["Pellets and flakes", "Frozen food", "Automatic feeder"])
    return f"This section sets out how to feed {c.name}. Overfeeding is a common mistake: it harms the fish and the water at the same time.", b


def activity(x):
    c, a = x.c, x.a
    b = [told([("Lives in", a.get("housing")), ("Size", _n(a.get("tank_gallons"), " gallons")), ("Running for", a.get("tank_age")), ("Fish in it", _n(a.get("fish_count"))), ("Inches of fish", _n(a.get("fish_inches")))])]
    b += pairs([dict(x.rule("FA01") or x.rule("FA02"), title="Room to swim")] + x.these("FA03", "FA04"))
    b.append(table("Setting up the space", ["Part", "Do", "Avoid"], [["**Place**", "A strong, level stand: a gallon of water weighs over 8 lb", "Windowsills, heaters and wobbly furniture"], ["**Open water**", "A clear lane to swim in", "Decor from wall to wall"], ["**Bottom**", "Smooth gravel or sand, rinsed first", "Sharp stones, above all for bottom fish"], ["**Lid**", "A lid with no gaps: many fish jump", "Open tops"], ["**Power**", "A drip loop on every cord", "Hands in the water with broken equipment plugged in"]], ["FS02"] + OWN, note="Setup guide by Spencera, with weights and gravel advice from Merck. {{red}}"))
    b += pairs(x.rest("FA"))
    b += close("a crowded tank, a fish that jumps, or choosing the next tank", ["Count your fish and inches: every 3 months"], ["Choosing the right tank size", "Moving fish to a bigger tank"], ["Aquarium", "Tank lid", "Air pump"])
    return "For fish, this section is about room to swim. Space also protects the water: the more gallons, the slower it goes bad." + (f" It isn't scored while {c.name} is under treatment." if c.rest else ""), b


def behavioral(x):
    c, a = x.c, x.a
    b = [told([("Tank mates", a.get("company")), ("Same kind together", _n(a.get("same_kind"))), ("Places to hide", a.get("hiding")), ("Lights", a.get("light")), ("Direct sun", a.get("sun")), ("Behaviors", _list(a.get("behaviors")))])]
    b += pairs(x.these("FB04", "FB01", "FB02", "FB03"))
    rows = [["Steady swimming, open fins", "Settled", "Enjoy it"], ["Quick rush to the glass at feeding time", "Healthy appetite", "Feed a small meal"], ["A gulp of air now and then (bettas, gouramis, corydoras)", "Normal for these kinds", "Nothing"], ["Fins held tight, hiding, or pale", "Stress or illness", "Test the water today"], ["Rubbing on rocks or gravel", "Itching, often from parasites or poor water", "Test the water, and book a fish vet"], ["Chasing or nipping", "Guarding a territory", "Add hiding places, or separate them"], ["Gasping at the surface", "Not enough oxygen, or poisoned water", "Act now"]]
    b.append(table("Reading your fish", ["You see", "It often means", "What to do"], rows, ["FS12", "FS05", "FS13", "FS07"] + OWN, note="Body language guide by Spencera, apart from the illness signs. {{red}}"))
    b += pairs(x.rest("FB"))
    b += close("bullying, hiding, or fish that don't get along", ["Watch the tank for 5 minutes: daily", "Light timer check: monthly"], ["Choosing tank mates", "Reading fish body language"], ["Light timer", "Caves and plants"])
    return f"This section looks at how settled {c.name} is: tank mates, hiding places, and day and night. Stress makes fish ill.", b


def hygiene(x):
    c, a, t = x.c, x.a, x.s["targets"]
    lo, hi = c.p["temp"]
    ph, pond = mapping.PH[c.p["water"]], a.get("housing") == "Outdoor pond"
    known = lambda k: None if a.get(k) in (None, "", "Don't know") else a[k]
    b = [told([("Filter", a.get("filter")), ("Heater", a.get("heater")), ("Water changed", a.get("change_every")), ("Share changed", a.get("change_share")), ("Tap water treated", a.get("conditioner")), ("Last water test", a.get("last_test")), ("Ammonia", a.get("ammonia")), ("Nitrite", a.get("nitrite")), ("Nitrate", a.get("nitrate")), ("pH", _n(a.get("ph"))),
               ("Salt level", f"{float(a['gravity']):.3f}" if a.get("gravity") else None), ("Water temperature", _n(a.get("temp_f"), "°F"))])]
    yours = lambda v: v or "Not known"
    rows = [["**Ammonia**", "0 mg/L", yours(known("ammonia"))], ["**Nitrite**", "0 mg/L", yours(known("nitrite"))], ["**Nitrate**", t["nitrate"][:1].upper() + t["nitrate"][1:], yours(known("nitrate"))], ["**pH**", f"{ph[0]:g}-{ph[1]:g}, and steady", yours(_n(a.get("ph")))],
            ["**Temperature**", "Follows the season; watch for heat" if pond else f"{lo}-{hi}°F, within 2 degrees a day", yours(_n(a.get("temp_f"), "°F"))], ["**Chlorine**", "0 mg/L: treat all tap water", yours(a.get("conditioner"))]]
    if c.salt:
        rows.insert(5, ["**Salt level**", "1.020-1.025 specific gravity", yours(f"{float(a['gravity']):.3f}" if a.get("gravity") else None)])
    b.append(table("Water targets", ["Check", "Target", "Yours"], rows, ["FS04", "FS15" if c.p["breed"] == "Goldfish" else "FS18" if c.salt else "FS17"] + ([c.p["care_source"]] if c.p["care_source"] else []), note="Some kits show nitrite and nitrate as nitrogen (NO2-N, NO3-N), so read the leaflet. A steady pH matters more than a perfect one. {{red}}"))
    b += pairs(x.these("FH04", "FH01", "FH02", "FH03", "FH05", "FH06", "FH07"))
    b.append(table("Tank care routine", ["Task", "How often", "How"], [["**Check fish, heat and equipment**", "Daily", "Take out uneaten food and dead leaves."], ["**Glass and lid**", "Weekly", "Wipe off algae. Top up what has evaporated."], ["**Water change and gravel**", "Every 2 weeks", "10-25%. Stir or vacuum the gravel."], ["**Filter**", "About monthly", "Rinse in old tank water. {{red}}"], ["**Pump, pipes and skimmer**", "Every 1-3 months", "Clean and check the flow."]], ["FS01"] + OWN, note="Use buckets and sponges that have never touched soap. {{red}}"))
    b += pairs(x.rest("FH"))
    b += close("cloudy water, algae, a test result you don't understand, or a new tank", ["Water test: weekly", "Water change: every 2 weeks", "Filter check: monthly"], ["Testing water step by step", "A safe water change", "Starting a new tank"], ["Water conditioner", "Test kit", "Gravel vacuum"])
    return f"For fish, clean means clean water. This is the section that keeps {c.name} alive.", b


BUILDERS = {"medical": medical, "nutritional": nutritional, "activity": activity, "behavioral": behavioral, "hygiene": hygiene}
