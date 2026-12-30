"""Reptile advice rules. Ids: RM medical, RN nutritional, RA activity (space), RB behavioral, RH hygiene (heat, light and cleaning). RP30 = Spencera proposal, no outside source. All DRAFT."""
from ..exotic.core import R, rule_table
from . import mapping

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("RM01", "medical", "When your reptile seems unwell", "Always", ["RP04", "RP03", "RP01"])
def rm01(c):
    return ["**Check the heat first.** Reptiles depend on their surroundings for warmth, and a reptile kept too cool eats poorly and gets ill more easily.",
            "Reptiles hide illness until they are weak. Watch for less appetite, weight loss, a runny nose, swollen eyes, " + ("a soft or damaged shell" if c.turtle else "stuck shed") + " or a change in the droppings.",
            "While you wait for the vet, keep a sick reptile near the **top** of its usual temperature range, and away from other reptiles."]


@rule("RM02", "medical", "A vet who treats reptiles", "Always", ["RP04", "RP08", "RP03"])
def rm02(c):
    out = ["Book an exam soon after you get a reptile, then **a check-up every year**, even though reptiles need no vaccines.", "Ask for a parasite test on a fresh dropping at the check-up.",
           "Not every vet treats reptiles. The Association of Reptile and Amphibian Veterinarians lists those who do at **arav.org** (Find a Vet)."]
    if c.r.get("exam_months", 0) > 12:
        out.insert(1, f"{c.name}'s check-up is overdue. Book one this month.")
    return out


@rule("RM03", "medical", "Salmonella and your family", "Always", ["RP07"])
def rm03(c):
    care = [x for x in (c.a.get("household") or []) if x != "None of these"]
    out = [f"**You told us someone at home needs extra care around animals.** The CDC doesn't advise reptiles in homes with children under 5, adults 65 and older, or people with weak immune systems. Keep young children away from {c.name} and the enclosure."] if care else []
    out += ["Healthy reptiles often carry Salmonella. **Wash your hands with soap** after touching your reptile, its food, droppings or tank.",
            "Clean its things outdoors or in a laundry sink or tub, never in the kitchen. Pour tank water down the toilet. Don't kiss reptiles or hold them near your face."]
    if c.turtle:
        out.append("Turtles under 4 inches can't legally be sold in the US because of the Salmonella risk to children.")
    return out


@rule("RM04", "medical", "New reptiles: kept apart first", "Always", ["RP03", "RP30"])
def rm04(c):
    out = ["Keep every new reptile in another room, with its own tools, and have a vet check it before it meets your others. Ask your vet how long: many suggest 60 to 90 days." + R]
    if c.r.get("new_mixed"):
        out.append("**A new reptile shares the room or enclosure now.** Move it to another room, and watch both for a runny nose, mites or weight loss.")
    return out


@rule("RM05", "medical", "Caught in the wild", "Caught in the wild", ["RP03", "RP30"])
def rm05(c):
    return [f"Wild reptiles often carry worms and other parasites. Ask a vet to test {c.name}'s droppings.", "Many states protect wild turtles and other reptiles, so never take one from the wild." + R] if c.r.get("wild") else None


@rule("RM06", "medical", "Brumation (winter slow-down)", "Brumating now", ["RP01"])
def rm06(c):
    if not (c.a.get("brumation") or "No").startswith("Yes"):
        return None
    return ["Brumation is natural in the wild, but it **isn't advised for pets** unless you plan to breed them. Reptiles don't eat then, and their defenses drop.", "**A sick reptile should never brumate.** Have a vet check it first, and weigh it every few weeks."] + (["You haven't had a vet check yet. Book one."] if c.r.get("brumate_unchecked") else [])


@rule("RM07", "medical", "Eggs", "Carrying eggs, or laid eggs in the last month", ["RP03", "RP30"])
def rm07(c):
    e = c.a.get("eggs")
    if c.male or e not in ("Carrying eggs, or digging to lay", "Laid eggs in the last month"):
        return None
    return [f"Give {c.name} a quiet box of moist soil deep enough to dig in, and keep calcium on the food." + R, "**Egg binding needs a vet.** See one today if she strains, digs for days without laying, or seems weak. Many egg-bound reptiles need surgery."]


@rule("RM08", "medical", "Conditions and medicines on file", "Any condition or medicine entered", ["RP30", "RP03"])
def rm08(c):
    out, a = [], c.a
    if c.conds:
        out.append(f"On file: {', '.join(c.conds)}. **Your vet's plan comes first**; the advice here is general.")
    if "Inclusion body disease" in c.conds:
        out.append("Inclusion body disease spreads between snakes. Keep this snake away from other boas and pythons, and don't sell or swap it.")
    su = [x for x in (a.get("surgeries") or []) if x not in ("None", "Not sure")]
    if su:
        out.append(f"Past injuries or surgeries: {', '.join(su)}.")
    if a.get("medications"):
        out.append(f"Medicines on file: {', '.join(a['medications'])}. Spencera does not change medicines or doses.")
    return out or None


@rule("RM09", "medical", "Things to watch in this kind of reptile", "The kinds table has an entry", ["RP30", "RP02"])
def rm09(c):
    w = [x for x in c.p.get("watch_for", "").split("; ") if x]
    return [f"{c.kind_plural}: {'; '.join(x[:1].lower() + x[1:] for x in w)}.{R}"] if w else None


# ---------------- nutritional ----------------
DIETS = {
    "Herbivore": ("A plant eater. Feed mostly dark leafy greens and grass hay or other vegetables, with very little fruit.", "**No meat, insects or high-protein foods**: they can harm the kidneys."),
    "Omnivore": ("Eats plants and animal food. Mix leafy greens and vegetables with insects or a pellet made for this kind.", "Keep fruit to a small share."),
    "Insectivore": ("An insect eater. Feed live insects such as crickets, roaches and worms, no bigger than the space between its eyes.", "Fatty worms such as waxworms and superworms are treats only."),
    "Gecko diet": ("Feed a powdered crested gecko diet mixed with water every day, and gut-loaded insects once or twice a week.", "Soft fruit now and then is fine."),
    "Carnivore": ("Eats whole prey: thawed frozen mice or rats.", ""),
    "Insects and meat": ("A meat eater. Feed gut-loaded insects and a commercial carnivore diet, with thawed rodents now and then.", "Rodents are rich: keep them occasional, and watch its weight."),
}


@rule("RN01", "nutritional", "What it eats", "Always", ["RP14", "RP16", "RP10", "RP11", "RP23", "RP26", "RP27", "RP25", "RP09", "RP32", "RP37", "RP38", "RP41"])
def rn01(c):
    main, note = DIETS[c.p["diet"]]
    out = [main] + ([note] if note else [])
    if c.p["group"] == "Aquatic turtle":
        out.append("Young water turtles eat mostly animal food; adults need about half to two-thirds greens and vegetables.")
    if c.a.get("breed") == "Garter snake":
        out = ["Feeds on thawed frozen rodents and earthworms. Fish only as an occasional treat."]
    if c.a.get("breed") == "Red-footed tortoise":
        out.append("Unlike most tortoises, red-footed tortoises need a little animal protein, such as earthworms, about once a week.")
    if c.r.get("protein_for_plant_eater"):
        out.append(f"**Change this first:** {c.name} is a plant eater, so stop the insects, fish or rodents.")
    if c.r.get("greens") in ("Rarely or never", "A few times a week"):
        out.append(f"{c.name} gets greens {c.r['greens'].lower()}. Offer fresh greens every day.")
    return out


@rule("RN02", "nutritional", "Calcium and vitamins", "Not a snake", ["RP10", "RP14", "RP15", "RP23", "RP26", "RP24"])
def rn02(c):
    if c.snake:
        return None
    who = "Turtles and tortoises need **calcium**, as powder on the food or a cuttlebone to nibble," if c.turtle else "Most lizards need **calcium powder** dusted on their food,"
    out = [who + " and a reptile multivitamin once or twice a week. The exact plan depends on the kind, and on whether it gets UVB, so ask your vet." + R,
           "Too much vitamin D is harmful too. Don't add extra unless your vet says so."]
    if c.r.get("no_calcium"):
        out.insert(0, f"**Change this first:** {c.name} rarely gets calcium. Without it, " + ("bones and shell" if c.turtle else "bones") + " grow soft.")
    if c.r.get("no_vitamin"):
        out.append("Add a reptile multivitamin once or twice a week.")
    return out


@rule("RN03", "nutritional", "Feeding a snake safely", "Snake", ["RP09", "RP12", "RP13", "RP01", "RP31", "RP32", "RP33"])
def rn03(c):
    if not c.snake:
        return None
    often = c.p.get("feed_note") or "Young snakes eat about once a week; adults every 1 to 2 weeks."
    out = ["Feed **thawed frozen prey**, warmed to room temperature. Live prey can bite and badly injure a snake.", "Prey should be about as wide as the thickest part of the snake.",
           f"How often: {often[:1].lower() + often[1:]}", "Loose bedding can stick to food. Feed on paper, or in a separate tub."]
    if c.r.get("feed_often"):
        out.append(f"**You feed every few days**, more often than an adult needs. Snakes fed too often get fat. Space meals out.")
    if c.r.get("loose_feed"):
        out.append("**Yours eats on loose bedding.** Move feeding to a separate tub or onto paper.")
    if c.r.get("live_left"):
        out.insert(0, "**Change this first:** a live rodent is left alone with your snake. Never leave live prey unwatched, and switch to thawed frozen prey.")
    elif c.r.get("live_fed"):
        out.insert(0, "You feed live prey. Switch to thawed frozen prey if you can, and never leave a live rodent unwatched.")
    if c.r.get("prey_big"):
        out.append("**Your prey is bigger than that.** Choose a smaller size.")
    return out


@rule("RN04", "nutritional", "Gut-loading insects", "Feeds live insects", ["RP10", "RP15", "RP30"])
def rn04(c):
    if "Live insects" not in (c.a.get("foods") or []):
        return None
    return ["Feed the insects fresh greens or an insect diet for 1 to 3 days before they are eaten. This is called gut-loading, and it passes the goodness on.", "Take out live insects that aren't eaten: they can nibble a resting reptile."] + (["Yours aren't gut-loaded yet. Start with the next batch: a slice of carrot, sweet potato or greens in the insect tub, or a bought insect food, works." + R] if c.r.get("not_gutloaded") else [])


@rule("RN05", "nutritional", "Water", "Always", ["RP01", "RP15", "RP26", "RP35", "RP33"])
def rn05(c):
    if c.p["group"] == "Aquatic turtle":
        return ["Your turtle lives in its water and drinks it, so clean water matters. See the hygiene section for the tank."]
    if "chameleon" in c.p["breed"].lower():
        return ["Chameleons **won't drink from a bowl**. Mist the plants several times a day, or use a dripper."] + (["**Change this first:** yours relies on a bowl or a single misting."] if c.r.get("no_water") or c.r.get("water_late") else [])
    out = ["Every reptile needs clean water at all times. Use a heavy bowl, and clean it if it gets dirty." + (" Tortoises and box turtles need a shallow dish big enough to soak in." if c.turtle else " Snakes like a bowl big enough to soak in." if c.snake else "")]
    if c.r.get("water_small"):
        out.append("Yours is too small to soak in. A bigger, shallow bowl helps with shedding and hydration.")
    if c.r.get("no_water"):
        out.insert(0, "**Change this first:** add a water bowl today.")
    elif c.r.get("water_late"):
        out.append("Yours isn't refreshed daily. Change it every day: many reptiles poop in their water.")
    return out


@rule("RN07", "nutritional", "Shell growth", "Bumpy, pyramid-shaped shell", ["RP40", "RP30"])
def rn07(c):
    if not c.r.get("pyramid"):
        return None
    return [f"{c.name}'s shell plates are growing in bumps (pyramiding). It can't be undone, but new growth can come in smooth." + R,
            "Common causes are dry air, too much protein and too little calcium or UVB. Offer a humid hide, a high-fiber diet of greens and hay, and calcium as your vet advises."]


@rule("RN06", "nutritional", "Thin or heavy", "Thin or overweight", ["RP10", "RP03", "RP30"])
def rn06(c):
    b = c.r.get("bcs")
    if b == 3:
        return [f"{c.name} looks thin. Check the warm spot first, then ask a vet for a parasite test. A reptile that eats well and stays thin may have worms."]
    if (b or 0) >= 7:
        return [f"{c.name} looks heavy. Feed smaller meals, or less often, and cut fatty treats. Ask your vet for a target weight.{R}"]
    return None


# ---------------- activity (space) ----------------
@rule("RA01", "activity", "Room to move", "Always, unless in a hospital enclosure", ["RP16", "RP12", "RP13", "RP18", "RP22", "RP09", "RP10", "RP11", "RP14", "RP15", "RP23", "RP24", "RP26", "RP27", "RP31", "RP32", "RP33", "RP34", "RP35", "RP36", "RP37", "RP38", "RP40", "RP41"])
def ra01(c):
    if c.rest:
        return None
    p, out = c.p, []
    if not c.known:
        return [f"Ask a reptile vet how much space {c.name}'s kind needs as an adult. Buy for the adult size, not today's size."]
    if p["group"] == "Aquatic turtle":
        out.append(f"Water turtles need about **{mapping.GAL_PER_SHELL_INCH} gallons of water for every inch of shell**" + (f", and {p['min_gal_adult']} gallons at least." if p["min_gal_adult"] else "."))
    elif p["group"] in ("Tortoise", "Box turtle"):
        young, grown = p["min_floor_young_sqin"], p["min_floor_adult_sqin"]
        sq = lambda v: f"{float(v) / 144:g} square feet"
        out.append(f"Plan at least **{sq(grown)}** of floor for an adult" + (f" ({sq(young)} can do while it is small)." if young else ".") + " Floor space matters more than height. An outdoor pen in good weather is even better.")
    else:
        young, grown = p["min_gal_young"], p["min_gal_adult"]
        if grown:
            out.append(f"Plan at least **{grown} gallons** for an adult" + (f" ({young} gallons can do while it is young)." if young and young != grown else ".") + " Bigger is always better.")
        if p["min_height_adult_in"]:
            out.append(f"It climbs, so height matters: at least **{p['min_height_adult_in']} inches** tall for an adult" + (f" ({p['min_height_young_in']} inches while young)." if p["min_height_young_in"] else "."))
        elif p["arboreal"] == "yes":
            out.append("It climbs, so a tall enclosure matters more than floor space.")
    if c.snake:
        out.append("A snake must be able to **stretch out fully**: the enclosure should be at least as long as the snake.")
    for w, have, need, unit in c.r.get("space") or []:
        if have < need:
            out.append(f"**Yours is short:** about {have / 144:g} square feet where {need / 144:g} are needed." if w == "floor" else f"**Yours is short:** {have:g} {unit} where {need:g} are needed" + (" for its length." if w == "length" else " for its height." if w == "height" else "."))
    if c.r.get("space") and all(have >= need for _, have, need, _ in c.r["space"]):
        out.append("Your setup gives it enough room.")
    return out


@rule("RA02", "activity", "Hospital enclosure", "In a hospital enclosure or under vet treatment", ["RP30", "RP01"])
def ra02(c):
    return [f"{c.name} is in a **hospital enclosure or under treatment**, so space isn't scored. Use plain paper on the floor, keep it warm and quiet, and follow your vet's plan.{R}"] if c.rest else None


@rule("RA03", "activity", "A dry basking spot", "Water turtle", ["RP16", "RP01"])
def ra03(c):
    if c.p["group"] != "Aquatic turtle":
        return None
    return ["Water turtles need water deep enough to swim and dive, **and a dry spot where they can climb fully out** to bask under the heat and UVB lights. It must be sturdy and easy to climb."] + (["**Change this first:** yours has no dry spot. Add a basking dock this week."] if c.r.get("no_dock") else [])


@rule("RA04", "activity", "Climbing, digging and hiding", "Always", ["RP01"])
def ra04(c):
    if c.p["group"] == "Aquatic turtle":
        return None
    kind = "branches and plants to climb" if c.p["arboreal"] == "yes" else "deep, safe bedding to dig in" if c.tortoise else "rocks, logs and branches to climb on and hide under"
    return [f"Give {c.name} {kind}. Climbing kinds need height; ground kinds need floor space; burrowers need logs, rocks or boxes to hide in."] + (["Yours has nothing to climb or dig in yet."] if c.r.get("no_climb") else [])


@rule("RA05", "activity", "Finding a new home", "Always", ["RP30", "RP07"])
def ra05(c):
    return ["**Never release a pet reptile** outdoors. It can die, spread illness to wild reptiles, or harm local wildlife." + R, "If you can't keep it, ask a reptile rescue, a herp society or your vet to help find a new home." + R]


# ---------------- behavioral ----------------
@rule("RB01", "behavioral", "Living alone or together", "Always", ["RP06", "RP01", "RP12", "RP13", "RP29", "RP15", "RP10", "RP31", "RP33", "RP35", "RP38", "RP40", "RP32"])
def rb01(c):
    sol, out = c.p["solitary"], []
    if sol == "yes":
        out.append(f"{c.kind_plural} should **live alone**." + (" Kingsnakes eat other snakes." if c.a.get("breed") == "Kingsnake or milk snake" else ""))
    elif sol == "males":
        out.append("Never keep two males together: they fight. A single reptile is often the healthiest.")
    else:
        out.append("A single reptile is often the healthiest. If you keep more than one, give each its own hiding place, basking spot and food dish.")
    out.append("**Never mix different kinds of reptile** in one enclosure.")
    if c.r.get("mixed_kinds") or c.r.get("not_alone") or c.r.get("males"):
        out.insert(0, f"**Change this first:** {c.name} shares an enclosure in a way that leads to fights or illness. Separate them.")
    return out


@rule("RB02", "behavioral", "Places to hide", "Always", ["RP01", "RP04", "RP30"])
def rb02(c):
    if c.p["group"] == "Aquatic turtle":
        return ["Give a cave, plants or decor in the water to hide behind, as well as the dry basking spot." + R] + ([f"**Change this first:** {c.name} has nowhere to hide. Add a cave or some plants this week."] if c.r.get("no_hides") else [])
    out = ["Give at least **two hides: one on the warm side and one on the cool side**, so it never has to choose between feeling safe and the right temperature." + R]
    if c.r.get("no_hides"):
        out.insert(0, f"**Change this first:** {c.name} has nowhere to hide. Add two hides this week.")
    elif c.r.get("one_hide"):
        out.append("Yours has one. Add a second at the other end.")
    if not c.turtle:
        out.append("A humid hide, a box with damp moss inside, helps with shedding." + (" **Yours has none yet.**" if c.r.get("no_humid_hide") else ""))
    return out


@rule("RB03", "behavioral", "Day and night", "Always", ["RP01", "RP05", "RP30"])
def rb03(c):
    out = ["Use a timer: lights on for about **10 to 14 hours** by day, then dark at night. The same hours all year are fine for most pets.", "If the room gets cold at night, use a heater that gives no light, such as a ceramic heater on a thermostat." + R]
    if c.r.get("light"):
        out.insert(0, "**Change this first:** your lights stay on day and night. Reptiles need dark to rest.")
    return out


@rule("RB04", "behavioral", "Handling", "Always", ["RP07", "RP15", "RP35", "RP30"])
def rb04(c):
    out = ["Support the whole body, keep sessions short, and put it back if it struggles or hisses." + R, "Don't hold reptiles near your face."]
    if "chameleon" in c.p["breed"].lower():
        out.insert(0, "Chameleons get stressed by handling. **Handle only when you need to.**")
    elif c.p["group"] == "Aquatic turtle":
        out.insert(0, "Water turtles don't enjoy handling, and they can bite. Watch them rather than hold them." + R)
    if "gecko" in c.p["breed"].lower():
        out.append("Never grab a gecko by the tail: it can drop it." + R)
    return out


@rule("RB05", "behavioral", "Behavior to watch", "Any behavior ticked", ["RP01", "RP30"])
def rb05(c):
    out = []
    if c.r.get("glass"):
        out.append("Rubbing, pushing or pacing at the glass often means stress: too little space, wrong temperatures, no hide, or its own reflection. Check those first." + R)
    if c.r.get("hiding"):
        out.append("Hiding all the time can mean the warm spot is wrong, there are too few hides, or it is unwell. Check the heat, then ask a vet if it doesn't change." + R)
    if c.r.get("bites"):
        out.append("Biting, striking, hissing or balling up usually means fear. Move slowly, approach from the side, and keep handling short." + R)
    if c.r.get("eats_bedding"):
        out.append("**Eating bedding can block the gut.** Switch to paper, tile or a bedding safe to swallow, and feed in a dish.")
    return out or None


# ---------------- hygiene (heat, light and cleaning) ----------------
@rule("RH01", "hygiene", "Heat and temperature", "Always", ["RP01", "RP02", "RP19", "RP21", "RP09", "RP10", "RP11", "RP12", "RP13", "RP14", "RP15", "RP16", "RP17", "RP23", "RP26", "RP27", "RP31", "RP32", "RP33", "RP34", "RP35", "RP36", "RP37", "RP38", "RP39", "RP40", "RP41"])
def rh01(c):
    p, h, out = c.p, c.r["h"], []
    if c.known:
        out.append(f"For {c.kind_lower}: warm spot **{p['warm_low_f']}-{p['warm_high_f']}°F**, " + ("air" if p["group"] == "Aquatic turtle" else "cool end") + f" about **{p['cool_low_f']}°F**" + (f", water **{p['water_low_f']}-{p['water_high_f']}°F**." if p["water_low_f"] else ".") + (f" Never over {p['max_f']}°F for long." if p["max_f"] else ""))
    else:
        out.append(f"Ask a reptile vet for the right temperatures for {c.name}'s kind.")
    out.append("Keep a **warm end and a cool end**, so it can move to the temperature it needs. Check both every day with a digital thermometer at each end.")
    out.append("Put lamps and heaters on a **thermostat**, out of reach. **Never use a heat rock**: they burn reptiles. A heat mat should cover no more than a third of the floor.")
    if h["too_hot"]:
        out.insert(0, "**Change this first:** your reading is dangerously hot. Turn the heat down now.")
    elif h["warm_cold"] or h["warm_hot"]:
        out.insert(0, f"**Your warm spot reads {float(c.a['warm_f']):g}°F**, outside the target. Adjust it this week.")
    if c.r.get("no_measure"):
        out.append("You don't measure yet. Buy two digital thermometers this week." )
    elif c.r.get("strip"):
        out.append("Stick-on strips are often wrong. Use a digital thermometer or a temperature gun." + R)
    if c.r.get("no_heat"):
        out.insert(0, "**Change this first:** reptiles can't make their own heat. Add a heat lamp or heater on a thermostat.")
    if c.r.get("no_water_heater"):
        out.append("There's no water heater. Add a submersible heater on a thermostat so the water stays in range.")
    return out


@rule("RH02", "hygiene", "UVB light", "Always", ["RP01", "RP02", "RP05", "RP09", "RP10", "RP15"])
def rh02(c):
    need = c.p["uvb"] == "required"
    out = ["**This kind needs UVB light** to use calcium. Without it, " + ("bones and shell" if c.turtle else "bones") + " grow soft." if need else "This kind can live without UVB, but vets still recommend a low UVB light: it is likely to help its health."]
    out += ["Put the bulb within about **12 to 18 inches** of where it basks. **Glass and plastic block UVB**, and so does a window.", "UVB fades before the bulb stops glowing. Replace it on the maker's schedule, often every 6 to 12 months."]
    if c.r.get("no_uvb"):
        out.insert(0, "**Change this first:** add a UVB light now.")
    if c.r.get("uvb_glass"):
        out.insert(0, "**Your UVB shines through glass or plastic**, so little reaches your reptile. Put it above mesh, or inside out of reach.")
    if c.r.get("uvb_old"):
        out.append("Yours is over a year old. Replace it.")
    if c.r.get("uvb_unknown"):
        out.insert(0, "**You weren't sure if it has UVB.** Check the bulb's box or label: it should say UVB, often with a number such as 5.0 or 10.0. A plain heat bulb or a colored bulb gives no UVB.")
    return out


@rule("RH03", "hygiene", "Humidity", "Kind with a humidity range, not a water turtle", ["RP01", "RP02", "RP04", "RP10", "RP11", "RP09", "RP13", "RP15", "RP26", "RP27"])
def rh03(c):
    p = c.p
    if c.p["group"] == "Aquatic turtle":
        return None
    if not (p["humidity_low"] or p["humidity_high"]):
        return ["Humidity needs differ between types. Ask your vet the right level, and check it with a humidity gauge." + R]
    rng = f"{p['humidity_low']}-{p['humidity_high']}%" if p["humidity_low"] and p["humidity_high"] else f"under {p['humidity_high']}%" if p["humidity_high"] else f"over {p['humidity_low']}%"
    dry = "Too dry and the shell can grow bumpy (pyramiding)" if c.turtle else "Too dry and sheds get stuck"
    out = [f"Target for {c.kind_lower}: **{rng}**, checked with a humidity gauge.", dry + "; too damp and skin and breathing infections follow. Keep good airflow." + ("" if c.turtle else " Raise it a little before a shed, with a humid hide.")]
    h = c.r["h"]
    if h["hum_low"] or h["hum_high"]:
        out.insert(0, f"Your reading of {float(c.a['humidity']):g}% is too {'low' if h['hum_low'] else 'high'}.")
    return out


@rule("RH04", "hygiene", "What covers the floor", "Always", ["RP01", "RP33"])
def rh04(c):
    if c.p["group"] == "Aquatic turtle":
        return ["Leave the floor bare, or use rocks **too big to swallow**. Turtles swallow small gravel, and it can block the gut."] + (["**Change this first:** yours has small gravel or sand."] if c.r.get("swallow_bedding") or c.r.get("sand") else [])
    burrow = " Burrowers such as hognose snakes and sand boas need it deep enough to dig into." if c.a.get("breed") in ("Western hognose snake", "Sand boa (Kenyan or other)") else ""
    out = ["Safe choices include paper, reptile carpet, tile, soil, coco fiber, aspen, cypress mulch or large rocks." + burrow, "**Avoid** sand, gravel, calcium sand, walnut shell and corncob: reptiles swallow them and can block the gut. **Never use pine or cedar**: their oils harm breathing and nerves."]
    if c.r.get("toxic_bedding"):
        out.insert(0, "**Change this first:** pine or cedar bedding. Swap it for a safe one this week.")
    elif c.r.get("swallow_bedding") or c.r.get("sand") or c.r.get("gravel"):
        out.insert(0, "Your bedding can be swallowed. Switch to a safe one, and feed from a dish.")
    return out


@rule("RH05", "hygiene", "Cleaning", "Always", ["RP01", "RP07", "RP16"])
def rh05(c):
    aqua = c.p["group"] == "Aquatic turtle"
    out = ["Remove droppings" + ("" if c.turtle else ", shed skin") + " and leftover food **every day**.", ("Deep-clean the tank every 3 to 4 weeks." if aqua else "Replace all the bedding at least once a month.") + " Take everything apart and disinfect it at least every 3 months.",
           "Clean water dishes at least weekly, sooner if dirty. Use a laundry sink, tub or the outdoors, never the kitchen."]
    if c.r.get("spot_late") or c.r.get("spot_some"):
        out.insert(0, f"Yours is cleaned {c.a['spot_clean'].lower()}. Make it daily: droppings breed germs fast in a warm enclosure.")
    if c.r.get("bedding_late"):
        out.append("Your bedding is replaced less than monthly. Change it fully each month.")
    return out


@rule("RH06", "hygiene", "Water quality", "Water turtle", ["RP16", "RP17"])
def rh06(c):
    if c.p["group"] != "Aquatic turtle":
        return None
    out = ["Turtles eat and poop in the same water. Use a strong filter that moves all the water through at least **4 times an hour**.", "Change **25% of the water every week**, or half every other week, with water at the same temperature. Feeding in a separate tub keeps the tank cleaner.",
           "Use a water heater on a thermostat, and check the water temperature daily."]
    if c.r.get("no_filter"):
        out.insert(0, "**Change this first:** there's no filter. Add one rated for at least 4 times your tank size.")
    if c.r.get("water_change_late"):
        out.append("Yours is changed less than every 2 weeks. Change some every week.")
    return out


@rule("RH07", "hygiene", "Shedding", "Snake or lizard", ["RP03", "RP04", "RP02"])
def rh07(c):
    if c.turtle:
        return None
    out = ["Before a shed the skin turns dull" + (", the eyes look cloudy and snakes often stop eating. This is normal." if c.snake else ". This is normal."), "If a shed gets stuck, raise the humidity, offer a humid hide or a warm soak (77-85°F), then gently ease off the loose skin." + (" **Never pull off stuck eye caps.**" if c.snake else " **Never pull skin that doesn't come away easily**: it can tear the skin underneath.")]
    if c.r.get("stuck_shed"):
        out.insert(0, "**The last shed stuck.** Check the humidity, and ask a vet to remove skin that won't soften" + (" from the eyes or tail tip." if c.snake else " from the toes or tail tip: it can cut off blood flow."))
    return out


@rule("RH08", "hygiene", "Beak and nails", "Overgrown", ["RP24", "RP30"])
def rh08(c):
    return [f"{c.name}'s beak or nails are overgrown. A vet can trim them safely. Rough stones, a mix of hard foods and a varied floor help keep them worn down.{R}"] if c.r.get("beak") else None
