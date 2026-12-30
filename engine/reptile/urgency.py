"""Urgency signs and findings for pet reptiles (turtles and tortoises, snakes, lizards). DRAFT until a vet signs it off.
Bands are shared with the other animals. The signs come from Merck (RP03, RP04) and the vet-reviewed care sheets; which band each sign gets is a Spencera proposal (RP30)."""
from ..dog import urgency as dog
from ..shared import core

BANDS = dict(dog.BANDS, U1="Go to a reptile vet now")
EMERGENCY_HEADLINE = "{name} needs a vet now"
EMERGENCY_MESSAGE = "Based on your answers, this may be life-threatening. Take your reptile to a vet who treats reptiles, or the nearest emergency vet, right away. Don't wait to see if it improves."
RESUME_NOTE = dog.RESUME_NOTE
TIPS_TITLE = "On the way to the vet"
ON_THE_WAY = [
    "Carry {him} in a small box or tub lined with paper towels, with air holes. Keep {him} warm, near the top of {his} usual range, but never on a heat rock or heat mat.",
    "Don't give food, water by syringe, or any medicine unless a vet tells you to.",
    "Find a vet who treats reptiles at arav.org (Find a Vet). If none is close, call the nearest emergency vet: many will help or tell you where to go.",
    "Wash your hands after you handle {him}.",
]
BREATH, LIMP, FIT, VENT, EGG, CHEM = (
    "Struggling to breathe: gasping, or neck stretched out with the mouth open", "Limp, can't lift its head, or doesn't react when touched", "Seizure, twitching, rolling over, or head held up staring",
    "Pink or red tissue sticking out of the vent", "Straining to lay eggs and getting weak", "Swallowed or touched something poisonous, such as a cleaner, bug spray or a medicine")
BLEED_S, BLEED_L, BLEED_T = "Bleeding or a deep wound, such as a bite from prey", "Bleeding or a deep wound", "Bleeding, a deep wound, or a cracked or crushed shell"
# snakes
NOSE_S, MOUTH, REGURG, SCALE, SHED_S, MITES_S, BURN, LUMP_S, STRAIN, BLOOD, RUNNY, TIRED_S, THIN_S = (
    "Runny nose, bubbles from the nose or mouth, or wheezing", "Cheesy material, red spots or sores in the mouth", "Bringing up a meal", "Brown, red or blistered belly scales",
    "Stuck shed or eye caps after shedding", "Tiny black or red dots that move, or soaking in the water bowl all the time", "Burn or blisters from a lamp, heat rock or heat mat",
    "Lump, swelling or a kink along the body", "Swollen belly, or straining with nothing coming out", "Blood in the droppings", "Runny droppings for more than 2 days",
    "Hiding much more than usual, or weak when held", "Losing weight, or spine and ribs showing")
# lizards
NOSE, EYES, BONE_L, SHED_L, TAIL, LEGS, DARK, TIRED, THIN_L, LUMP, MITES_L = (
    "Runny nose, bubbles from the nose, or wheezing", "Swollen eyes, or eyes kept shut", "Soft or swollen jaw, swollen legs, or trembling", "Stuck shed on the toes or tail tip",
    "Dropped its tail, or the tail tip looks dark or dry", "Can't use its back legs, or drags its body", "Stays dark or black for hours", "Sleeping or hiding much more than usual",
    "Losing weight, or hips and tail looking thin", "New lump or swelling", "Tiny black or red dots that move")
# turtles and tortoises
EAR, BONE_T, SHELL, PYRAMID, FLOAT, BEAK, TIRED_T, THIN_T = (
    "Swelling on the side of the head behind the eye (ear)", "Soft shell, swollen legs, or trembling", "Pits, white or soft patches, or a bad smell on the shell", "Bumpy, pyramid-shaped shell plates",
    "Floating lopsided, or can't dive", "Overgrown beak or nails", "Sleepy, weak, or not basking", "Losing weight, or feels light for its size")
FAMILY_SIGNS = {
    "snake": [BREATH, LIMP, FIT, BLEED_S, VENT, EGG, CHEM, NOSE_S, MOUTH, REGURG, SCALE, SHED_S, MITES_S, BURN, LUMP_S, STRAIN, BLOOD, RUNNY, TIRED_S, THIN_S],
    "lizard": [BREATH, LIMP, FIT, BLEED_L, VENT, EGG, CHEM, NOSE, EYES, MOUTH, BONE_L, SHED_L, TAIL, LEGS, STRAIN, BURN, BLOOD, RUNNY, DARK, TIRED, THIN_L, LUMP, MITES_L],
    "turtle": [BREATH, LIMP, FIT, BLEED_T, VENT, EGG, CHEM, NOSE, EYES, EAR, MOUTH, BONE_T, SHELL, PYRAMID, FLOAT, BEAK, STRAIN, BURN, BLOOD, RUNNY, TIRED_T, THIN_T]}
WATER_ONLY, LAND_ONLY = (FLOAT,), (PYRAMID,)


def _fits(sign, a):
    from . import mapping
    fam, g = mapping.family(a), mapping.group(a)
    if sign not in FAMILY_SIGNS[fam]:
        return False
    if sign in WATER_ONLY:
        return g == "Aquatic turtle"
    if sign in LAND_ONLY:
        return g != "Aquatic turtle"
    if sign == EGG:
        return a.get("sex") != "Male"
    return True


OTHER = list(dict.fromkeys(x for fam in FAMILY_SIGNS.values() for x in fam if x not in (BREATH, LIMP, FIT, BLEED_S, BLEED_L, BLEED_T, VENT, EGG, CHEM)))
SIGNS = core.Signs(
    [("breath_u1", (BREATH,), "Struggling to breathe", "Go to a vet now. Bearded dragons and some other lizards hold the mouth open while basking to cool down: that is normal if the breathing is calm.", None, ["RP03", "RP30"]),
     ("limp_u1", (LIMP,), "Limp or not responding", "Go to a vet now. Reptiles hide illness until they are very weak.", "Keep {him} warm on the way, near the top of {his} usual range: a cold reptile can't fight illness.", ["RP03", "RP04"]),
     ("fit_u1", (FIT,), "Seizure or odd head movements", "Go to a vet now. Infection in the blood or a virus in snakes can cause this.", "Put {him} in a padded, dim box so {he} can't get hurt.", ["RP03"]),
     ("bleed_u1", (BLEED_S, BLEED_L, BLEED_T), "Bleeding or badly hurt", "Go to a vet now.", "Press a clean, damp cloth gently on any bleeding. Don't use tape, glue or creams on a shell or wound.", ["RP30"]),
     ("vent_u1", (VENT,), "Tissue out of the vent (prolapse)", "Go to a vet now. A vet must find out what it is and put it back.", "Keep the tissue moist with a clean paper towel soaked in warm water, and keep {him} on paper towels so it stays clean. Don't push it back in.", ["RP03"]),
     ("egg_u1", (EGG,), "Can't lay her eggs", "Go to a vet now. A female who strains and weakens may be egg-bound, and many need surgery.", None, ["RP03"]),
     ("toxic_u1", (CHEM,), "Poison", "Go to a vet now. Bring the product or its label.", "Rinse any spray or cleaner off the skin with lukewarm water.", ["RP30"])],
    OTHER,
    [(BREATH, ["can't breathe", "cannot breathe", "gasping", "struggling to breathe", "not breathing"]), (LIMP, ["[limp]", "not moving", "won't move", "unresponsive", "not responding", "can't lift its head", "can't lift his head", "can't lift her head"]),
     (FIT, ["[seizure]", "[seizures]", "[seizing]", "[twitching]", "star gazing", "stargazing", "rolling over"]), (BLEED_S, ["[bleeding]", "crushed", "dropped it", "stepped on", "bitten by the rat", "bitten by the mouse", "bitten by the dog", "bitten by the cat"]),
     (BLEED_L, ["[bleeding]", "crushed", "dropped it", "stepped on", "bitten by the dog", "bitten by the cat", "bitten by the cricket"]),
     (BLEED_T, ["[bleeding]", "cracked shell", "shell is cracked", "shell cracked", "crushed", "broken shell", "shell is broken", "dropped it", "stepped on", "bitten by the dog", "bitten by the cat"]),
     (VENT, ["[prolapse]", "coming out of the vent", "out of her vent", "out of his vent", "hanging out"]), (EGG, ["egg bound", "egg-bound", "can't lay", "cannot lay"]),
     (CHEM, ["[poisoned]", "[bleach]", "bug spray", "[pesticide]", "[insecticide]", "flea spray", "[overdosed]"])],
    ("bleach", "cleaner", "pesticide", "insecticide", "bug spray", "flea spray", "rat poison", "tylenol", "ibuprofen"), _fits)            # not "pill": pill bugs are box turtle food


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked, typed or combined. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    from . import mapping
    f = core.Findings(SIGNS, a, BANDS)
    fam, g, h = p["family"], p["group"], mapping.habitat(a, p)
    f.emergencies()
    f.table([("nose", "U2", (NOSE, NOSE_S), "Breathing infection signs", "See a vet today. Check the warm spot first: a reptile kept too cool often gets breathing infections.", ["RP03", "RP01"]),
             ("eyes", "U2", (EYES,), "Swollen or shut eyes", "See a vet today." + (" In turtles this often comes with an eye or ear infection, or too little vitamin A." if fam == "turtle" else ""), ["RP03"]),
             ("mouth", "U2", (MOUTH,), "Mouth sores (mouth rot)", "See a vet today. Treated early, it is less likely to spread to the lungs or gut.", ["RP03"]),
             ("bone", "U2", (BONE_L, BONE_T), "Signs of bone disease", "See a vet today. This often comes from too little UVB light or calcium.", ["RP03", "RP02"]),
             ("scale", "U2", (SCALE,), "Belly scale damage (scale rot)", "See a vet today, and move the snake onto dry paper bedding until then.", ["RP31", "RP32", "RP30"]),
             ("burn", "U2", (BURN,), "Burn", "See a vet today, and switch off or guard the heat source.", ["RP01", "RP30"]),
             ("float", "U2", (FLOAT,), "Floating lopsided", "See a vet today. This can be a lung infection.", ["RP16", "RP30"]),
             ("strain", "U2", (STRAIN,), "Swollen belly or straining", "See a vet today. Swallowed bedding, eggs or a blockage can cause this.", ["RP01", "RP03"]),
             ("legs", "U2", (LEGS,), "Can't use its legs", "See a vet today. A gut blocked by swallowed bedding can do this.", ["RP34", "RP03"]),
             ("blood", "U2", (BLOOD,), "Blood in the droppings", "See a vet today, and take a fresh dropping in a clean bag.", ["RP03", "RP30"])])
    if a.get("shell") == "Soft spots":
        f.add("soft_shell", "U2", "Soft shell", "See a vet today. A soft shell often comes from too little UVB light or calcium.", ["Shell: soft spots"], ["RP03", "RP24"])
    m = []
    if a.get("appetite") == "Refusing food" and a.get("weight_change") == "Losing weight":
        f.add("not_eating_thin", "U2", "Not eating and losing weight", "See a vet today. Check the temperatures first: a cold reptile can't digest food.", ["Appetite: refusing food", "Weight: losing weight"], ["RP03", "RP19"])
    elif a.get("appetite") == "Refusing food":
        weeks = a.get("refusing_for") or "Under 2 weeks"
        brum = (a.get("brumation") or "No").startswith("Yes")
        if brum:
            f.add("brumation_food", "U4", "Not eating in brumation", "Reptiles stop eating in brumation. A sick reptile should never brumate, so see a vet if it loses weight or you see any sign of illness.", ["Brumation: " + a["brumation"].lower()], ["RP01"])
        elif fam == "snake":
            f.add("not_eating", "U3" if weeks == "Over a month" else "U4", "Skipping meals", ("Book a vet visit soon: it has missed meals for over a month. " if weeks == "Over a month" else "Snakes often skip a meal before a shed or when they are too cool. ") + "Check the warm side and the humidity, and weigh it every week. See a vet if it loses weight or misses more than a couple of feedings.",
                  ["Refusing food: " + weeks.lower()], ["RP09", "RP13", "RP04"])
        else:
            f.add("not_eating", "U2" if weeks != "Under 2 weeks" else "U3", "Not eating", ("See a vet today: " if weeks != "Under 2 weeks" else "Book a vet visit soon. ") + "Check the warm spot and the UVB first.", ["Refusing food: " + weeks.lower()], ["RP19", "RP03"])
    if h["too_hot"]:
        f.add("too_hot", "U2", "Dangerously hot", f"Turn the heat down or move the lamp now. Temperatures only 10°F above the safe limit can kill. The warm spot for this kind is {p['warm_low_f']}-{p['warm_high_f']}°F.", [f"Warm spot: {float(a['warm_f']):g}°F" if a.get("warm_f") not in (None, "") else f"Cool end: {float(a['cool_f']):g}°F"], ["RP01", p["care_source"]])
    elif h["warm_hot"]:
        f.add("warm_hot", "U3", "Warm spot too hot", f"Fix this soon: aim for {p['warm_low_f']}-{p['warm_high_f']}°F. Raise the lamp or use a lower-watt bulb on a thermostat.", [f"Warm spot: {float(a['warm_f']):g}°F"], ["RP01", p["care_source"]])
    if h["warm_cold"]:
        far = h["warm_cold"] >= mapping.TEMP_FAR
        f.add("warm_cold", "U2" if far else "U3", "Warm spot too cool", f"{'Fix this today' if far else 'Fix this soon'}: aim for {p['warm_low_f']}-{p['warm_high_f']}°F. A reptile that is too cool can't digest its food or fight off illness.", [f"Warm spot: {float(a['warm_f']):g}°F"], ["RP01", p["care_source"]])
    if h["water_cold"] or h["water_hot"]:
        f.add("water_temp", "U3", "Water temperature off", f"Fix this soon: aim for {p['water_low_f']}-{p['water_high_f']}°F with a heater on a thermostat. Change it slowly.", [f"Water: {float(a['water_f']):g}°F"], ["RP17"])
    if h["cool_cold"]:
        f.add("cool_cold", "U4", "Cool end too cold", f"The cool end should stay at about {p['cool_low_f']}°F or a little above.", [f"Cool end: {float(a['cool_f']):g}°F"], ["RP01", p["care_source"]])
    if h["flat"] and not h["too_hot"]:
        f.add("flat", "U4", "No cooler place", "The whole enclosure is warm. Your reptile needs a cooler end to move to, or it can overheat.", [f"Cool end: {float(a['cool_f']):g}°F"], ["RP01"])
    f.table([("regurg", "U3", (REGURG,), "Bringing up food", "Book a vet visit soon. See a vet today if it happens more than once or it is losing weight. Check the warm side first.", ["RP13", "RP03"]),
             ("runny", "U3", (RUNNY,), "Runny droppings", "Book a vet visit soon, and take a fresh dropping for a parasite test.", ["RP03"]),
             ("shed", "U3", (SHED_S, SHED_L), "Stuck shed", "Book a vet visit soon. Raise the humidity and offer a humid hide or a warm soak. " + ("Never pull stuck eye caps off." if fam == "snake" else "Don't pull skin that won't come away easily: stuck skin on toes and tails can cut off blood flow."), ["RP03", "RP04"]),
             ("mites", "U3", (MITES_S, MITES_L), "Possible mites", "Book a vet visit soon. Mites need treatment and a full clean of the enclosure.", ["RP03"]),
             ("tail", "U3", (TAIL,), "Tail problem", "Book a vet visit soon. A dropped tail usually heals, but keep the stump clean and dry; a dark, dry tip can mean stuck shed or poor blood flow.", ["RP30"]),
             ("ear", "U3", (EAR,), "Ear swelling", "Book a vet visit soon. In turtles this is usually an abscess that a vet needs to drain.", ["RP03", "RP24"]),
             ("lump", "U3", (LUMP, LUMP_S), "Lump or swelling", "Book a vet visit soon.", ["RP03"]),
             ("dark", "U3", (DARK,), "Staying dark", "Book a vet visit soon if it lasts. Check the warm spot first: many lizards darken when cold, stressed or unwell.", ["RP30"]),
             ("tired", "U3", (TIRED, TIRED_S, TIRED_T), "Sleeping or hiding more", "Book a vet visit soon, and check the temperatures today.", ["RP10", "RP03"]),
             ("thin", "U3", (THIN_S, THIN_L, THIN_T), "Losing weight", "Book a vet visit soon, with a fresh dropping for a parasite test.", ["RP10", "RP03"]),
             ("shell", "U3", (SHELL,), "Shell damage or shell rot", "Book a vet visit soon. Keep the enclosure clean and dry, with a dry basking spot.", ["RP27", "RP16"]),
             ("pyramid", "U4", (PYRAMID,), "Pyramiding shell", "Mention at the next checkup. Too little humidity, too much protein and too little calcium are common causes.", ["RP40", "RP30"]),
             ("beak", "U4", (BEAK,), "Overgrown beak or nails", "Mention at the next checkup. A vet can trim them safely.", ["RP24"])])
    if a.get("shell") == "Pits, white patches or a bad smell":
        f.add("shell_rot", "U3", "Possible shell rot", "Book a vet visit soon. Keep the enclosure clean and dry, with a dry basking spot.", ["Shell: pits, white patches or a bad smell"], ["RP27", "RP16"])
    beh = a.get("behaviors") or []
    if "Soaks in the water bowl all the time" in beh:
        f.add("soaking", "U3", "Soaking all the time", "Book a vet visit soon. Snakes that soak constantly may have mites or be too hot. Check for tiny moving dots and check the warm side.", ["Behavior: soaks all the time"], ["RP03"])
    if "Yawns or holds its mouth open often" in beh:
        f.add("yawning", "U3", "Mouth often open", "Book a vet visit soon. Frequent open-mouth breathing can be an early breathing infection.", ["Behavior: yawns or holds its mouth open"], ["RP03", "RP31"])
    if "Basks all day and won't go in the water" in beh:
        f.add("basks_all_day", "U3", "Won't go in the water", "Check the water temperature and cleanliness today, and book a vet visit if it goes on.", ["Behavior: basks all day"], ["RP17", "RP30"])
    if a.get("eggs") == "Carrying eggs, or digging to lay" and a.get("sex") != "Male":
        f.add("eggs", "U3", "Carrying eggs", "Book a vet visit soon to check the eggs, and give her a box of moist digging soil. See a vet today if she strains, digs for days without laying, or seems weak.", ["Eggs: carrying eggs, or digging to lay"], ["RP03", "RP30"])
    if "Live mice or rats" in (a.get("foods") or []) and a.get("live_prey") == "Left in the enclosure":
        f.add("live_prey", "U3", "Live prey left alone with the snake", "Change this soon. A live rodent can bite and badly injure a snake. Switch to thawed frozen prey.", ["Live prey: left in the enclosure"], ["RP12", "RP13"])
    if "Wild-caught bugs" in (a.get("insects") or []):
        f.add("wild_bugs", "U4", "Wild-caught insects", "Stop feeding wild bugs: they can carry pesticides and parasites. Some, such as fireflies, are poisonous to reptiles.", ["Insects: wild-caught bugs"], ["RP30"])
    if p["uvb"] == "required" and a.get("uvb") == "No UVB light":
        f.add("no_uvb", "U3", "No UVB light", "Book a vet visit soon, and add a UVB light now. This kind needs UVB to use calcium; without it, bones and shell grow soft.", ["UVB light: none"], ["RP02", "RP05"])
    if p["uvb"] == "required" and a.get("uvb") == "UVB tube or bulb" and a.get("uvb_glass") == "Yes":
        f.add("uvb_glass", "U3", "UVB blocked by glass or plastic", "Fix this soon: glass and plastic block most UVB. Put the bulb above mesh, or inside the enclosure out of reach.", ["Glass or plastic under the UVB bulb: yes"], ["RP01", "RP05"])
    if a.get("heat") in ("Heat rock", "Heat mat with no thermostat") or a.get("heat_guard") == "Yes":
        f.add("burn_risk", "U3", "Burn risk", "Fix this soon: heat rocks burn reptiles, heat mats need a thermostat, and bulbs and heaters must be out of reach.", [x for x in (("Heat: " + a["heat"].lower()) if a.get("heat") in ("Heat rock", "Heat mat with no thermostat") else None, "Can touch the heater: yes" if a.get("heat_guard") == "Yes" else None) if x], ["RP01"])
    kept = a.get("housing_with")
    if kept == "With another kind of reptile" or (kept == "With others of its kind" and (p["solitary"] == "yes" or a.get("males_together") == "Yes")):
        f.add("together", "U3", "Sharing the enclosure", "Separate them soon. " + ("Never keep different kinds of reptile together." if kept == "With another kind of reptile" else "This kind should live alone." if p["solitary"] == "yes" else "Two males of the same kind often fight."), ["Lives: " + kept.lower()], ["RP06", "RP01", p["care_source"] or "RP30"])
    if a.get("brumation") == "Yes, without a vet check":
        f.add("brumation", "U4", "Brumation without a vet check", "Brumation isn't advised for pets unless you plan to breed them, and a sick reptile should never brumate. Ask a vet to check it.", ["Brumation: without a vet check"], ["RP01"])
    if a.get("origin") == "Caught in the wild":
        f.add("wild", "U4", "Caught in the wild", "Ask a vet to test the droppings for parasites. Wild reptiles often carry them.", ["Origin: caught in the wild"], ["RP03", "RP30"])
    if a.get("new_reptile") == "Yes, in the same room or enclosure":
        f.add("new_reptile", "U4", "New reptile not kept apart", "Keep new reptiles in another room until a vet has checked them.", ["New reptile: same room or enclosure"], ["RP03", "RP30"])
    care = [x for x in (a.get("household") or []) if x != "None of these"]
    if care:
        f.add("family", "U4", "Salmonella risk at home", "The CDC doesn't advise reptiles in homes with children under 5, adults 65 and older, or anyone with a weak immune system. Wash hands every time, and keep young children away from the reptile and its tank.", ["At home: " + ", ".join(x.lower() for x in care)], ["RP07"])
    if a.get("last_vet_visit") in ("1-2 years ago", "Over 2 years ago", "Never / not sure"):
        f.add("checkup", "U5", "Check-up due", "Tip: book a yearly check-up with a vet who treats reptiles. Find one at arav.org.", ["Last check-up: " + a["last_vet_visit"].lower()], ["RP04", "RP08"])
    if a.get("handwash") in ("Sometimes", "Rarely") or a.get("cleaned_where") == "Kitchen sink":
        f.add("hands", "U5", "Germ safety", "Tip: wash your hands with soap every time, and clean the reptile's things in a laundry sink, tub or outdoors, never the kitchen.", [x for x in ("Hand washing: " + a["handwash"].lower() if a.get("handwash") in ("Sometimes", "Rarely") else None, "Cleaned in: kitchen sink" if a.get("cleaned_where") == "Kitchen sink" else None) if x], ["RP07"])
    return f.done()


def gaps(a):
    from . import mapping
    g = mapping.group(a)
    need = [("body_condition", "Body shape (needed for the nutrition score)"), ("thermometer", "How you check the temperature"), ("uvb", "UVB light")]
    if g == "Aquatic turtle":
        need += [("water_gal", "Water in the tank, in gallons (needed for the activity score)"), ("length_in", "Shell length"), ("water_f", "Water temperature")]
    elif g in ("Tortoise", "Box turtle"):
        need += [("land_enclosure", "Floor size (needed for the activity score)")]
    else:
        need += [("enclosure", "Enclosure size (needed for the activity score)")]
    if a.get("thermometer") not in (None, "I don't measure"):
        need += [("warm_f", "Warm spot temperature")] + ([] if g == "Aquatic turtle" else [("cool_f", "Cool end temperature")])
    if mapping.family(a) == "snake":
        need.append(("length_ft", "Snake length (to check it can stretch out)"))
    return core.common_gaps(a, need)
