"""Fish advice rules. Ids: FM medical, FN nutritional, FA activity (space), FB behavioral, FH hygiene (water and tank care). FS26 = Spencera proposal, no outside source. All DRAFT."""
from ..shared.core import R, rule_table
from . import mapping

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("FM01", "medical", "When a fish looks sick", "Always", ["FS05", "FS03", "FS21", "FS20", "FS08"])
def fm01(c):
    return ["**Test the water first.** Poor water is behind much of the illness in home tanks, and medicine won't fix it.", "Move a sick fish to its own tank if you can, with water from the same tank and gentle air. Watch the others: many fish illnesses spread.", "**Don't mix medicines on a guess.** Some kill the good filter bacteria. Ask a vet first." + R]


@rule("FM02", "medical", "New fish: 30 days apart", "Always", ["FS01", "FS11", "FS12"])
def fm02(c):
    out = ["Keep every new fish in a separate tank for **at least 30 days**, with its own net. Vets suggest 30 to 60 days for valued fish."]
    if c.r.get("no_quarantine") or c.r.get("short_quarantine"):
        out.append("**Change this first:** set up a small spare tank with a filter and heater before you buy the next fish." if c.r["no_quarantine"] else "Yours get less than that. Make it a full month next time.")
    if c.r.get("new_mixed"):
        out.append("**A new fish went straight into this tank.** Check every fish daily for a month for spots, rubbing or fast breathing.")
    return out


@rule("FM03", "medical", "A vet for fish", "Always", ["FS11", "FS12"])
def fm03(c):
    return ["Some vets treat fish, by video, at your home or at a clinic. The American Association of Fish Veterinarians lists them at **fishvets.org**." + R] + ([f"You don't have one yet. Find one now, before {c.name} needs help."] if c.r.get("no_vet") else []) + ["Bring or send photos, a short video, your water test numbers, and a sample of the tank water." + R]


@rule("FM04", "medical", "Store antibiotics", "Always", ["FS10", "FS20"])
def fm04(c):
    return ["Antibiotics sold in stores or online for fish are **not approved by the FDA**. Nobody has checked if they work, are safe, or hold what the label says. Never take them yourself."] + (["You've used them before. Tell your vet which one and when, and stop using them on a guess."] if c.r.get("otc") else [])


@rule("FM05", "medical", "Germs and your family", "Always", ["FS08", "FS03"])
def fm05(c):
    care = [x for x in (c.a.get("household") or []) if x != "None of these"]
    out = [f"**You told us someone at home needs extra care around animals.** Let a healthy adult clean the tank.{R}"] if care else []
    out += ["Tank water can carry germs that cause skin infections and stomach illness. Wash your hands after you touch the water, food or fish, and **wear gloves if you have cuts**.", "Empty tank water into a laundry sink, tub or toilet, not the kitchen sink. Children under 5 shouldn't clean the tank.", "See a doctor if a cut turns red, warm, swollen or slow to heal, and say you keep fish."]
    return out


@rule("FM06", "medical", "Button polyp corals", "Saltwater tank with zoanthid corals, or not sure", ["FS09", "FS26"])
def fm06(c):
    if not c.salt or c.a.get("zoanthids") not in ("Yes", "Not sure"):
        return None
    return ["Some zoanthid (button polyp) corals hold **palytoxin, a strong poison**. People and pets have become very ill after the corals were cut, scrubbed or rinsed with hot water.", "Never boil, scrape or scrub rock that carries them, and keep other people and pets out of the room while you work." + R, "A metal taste, fever, cough, weakness or shaking after handling coral is an emergency. Get medical help."]


@rule("FM07", "medical", "Two or more deaths", "Two or more fish died in the last 30 days", ["FS05", "FS03", "FS26"])
def fm07(c):
    return ["Several deaths in a month mean something in the tank is wrong. Test ammonia, nitrite, pH and temperature today.", "**Don't add new fish** until you know the cause and a month has passed with no deaths." + R, "Take out dead fish at once. A vet can examine a fish that died in the last few hours: keep it cold in a bag in the fridge, not frozen." + R] if c.r.get("deaths") else None


@rule("FM08", "medical", "Conditions and medicines on file", "Any illness or medicine entered", ["FS26", "FS03"])
def fm08(c):
    out = []
    if c.conds:
        out.append(f"On file for this tank: {', '.join(c.conds)}. **Your vet's plan comes first**; the advice here is general.")
    if any(x.startswith("Fish tuberculosis") for x in c.conds):
        out.append("**Fish tuberculosis can infect people.** Wear gloves, and keep anyone with a weak immune system away from the tank.")
    if any(x.startswith("Koi herpes") for x in c.conds):
        out.append("Fish that survive koi herpesvirus can still carry it. Don't sell, swap or give away fish from this pond.")
    m = c.a.get("medications") or []
    if m:
        out.append(f"Medicines and treatments on file: {', '.join(m)}. Spencera does not change medicines or doses.")
    return out or None


@rule("FM09", "medical", "Things to watch in this kind of fish", "The species table has an entry", ["FS26", "FS13", "FS11", "FS02"])
def fm09(c):
    w = [x for x in c.p.get("watch_for", "").split("; ") if x]
    return [f"{c.kind_plural}: {'; '.join(x[:1].lower() + x[1:] for x in w)}.{R}"] if w else None


# ---------------- nutritional ----------------
@rule("FN01", "nutritional", "How much and how often", "Always", ["FS15", "FS16", "FS17", "FS18", "FS02"])
def fn01(c):
    out = ["Feed only what the fish finish in **1 to 2 minutes**, " + c.feeding + ". Take out what's left.", "Too much food makes fish fat and fouls the water. It's one of the most common mistakes."]
    if c.r.get("leftovers") or c.r.get("often"):
        out.append(f"**Change this first:** {'food is often left over' if c.r['leftovers'] else 'four or more meals a day is a lot'}, so give smaller amounts{' and fewer meals' if c.r['often'] else ''}.")
    return out


@rule("FN02", "nutritional", "The right food", "Always", ["FS02", "FS13", "FS15", "FS24"])
def fn02(c):
    g = c.p["group"]
    kind = {"Goldfish": "Goldfish eat both plants and animals. **Sinking pellets** help stop them gulping air.", "Betta": "Bettas are meat eaters. Use a pellet made for bettas, with frozen food now and then." + R, "Tang": "Tangs graze all day. Keep **algae or dried seaweed on a clip** at all times.", "Koi (pond)": "Koi eat both plants and animals. Use a floating koi pellet, so you can see who is eating." + R,
            "Catfish": "Bottom fish miss food that floats. Drop in sinking wafers after the lights go off." + R}.get(g, "Choose a food made for this kind of fish, and small enough for its mouth.")
    out = [kind, "Rotate two or three foods, such as pellets, flakes and frozen food. Live food can carry parasites."]
    if c.r.get("one_food"):
        out.append("Yours always get the same food. Add one more kind this week.")
    return out


@rule("FN03", "nutritional", "Keep food fresh", "Always", ["FS02"])
def fn03(c):
    return ["Buy small packs and use dry food within **2 months** of opening. Keep it dry and cool."] + (["Your pack has been open longer than that. Replace it."] if c.r.get("old_food") else [])


@rule("FN04", "nutritional", "Thin or round fish", "Thin, or very round", ["FS12", "FS07", "FS26"])
def fn04(c):
    b = c.r.get("bcs")
    if b == 3:
        return [f"{c.name} looks thin. Watch a whole meal: is it eating, or do others get there first? Target feeding, with food placed right in front of it, can help.", "Fish that eat well and still get thin may have parasites, so book a fish vet."]
    if (b or 0) >= 7:
        return [f"{c.name} looks very round. Feed smaller amounts, and give more room to swim.{R}", "A belly that swells quickly, or scales that stick out, is illness, not fat. See a vet today."]
    return None


@rule("FN05", "nutritional", "Feeding koi by temperature", "Koi", ["FS19"])
def fn05(c):
    return ["Koi digest slowly in cold water. **Under 55°F** feed every few days, at 55-70°F once a day, and over 70°F twice a day. Go by the water, not the air."] if c.p["breed"] == "Koi" else None


# ---------------- activity (space to swim) ----------------
@rule("FA01", "activity", "Room to swim", "Always, unless in a hospital tank", ["FS02", "FS15", "FS17", "FS18", "FS19", "FS27"])
def fa01(c):
    if c.rest:
        return None
    need, have, per = c.r.get("need"), c.r.get("gallons"), mapping.OWN_GAL_PER_INCH.get(c.p["breed"], mapping.GAL_PER_INCH[c.p["water"]])
    out = [f"For this kind, plan about **{per} gallon{'s' if per > 1 else ''} for every inch of fish**" + (f", and never under {c.p['min_tank_gal']} gallons." if c.p["min_tank_gal"] else ".") + " Count adult size, not today's size."]
    if have and need:
        out.append(f"Your {have:g} gallons " + (f"are enough for the fish you listed." if have >= need else f"are too few: these fish need about **{need:g}**. Plan a bigger tank, or find a new home for some fish."))
    return out + ["Small tanks and bowls go bad faster, because waste builds up quickly."]


@rule("FA02", "activity", "Hospital tank", "In a hospital tank or under vet treatment", ["FS26", "FS08"])
def fa02(c):
    return [f"{c.name} is in a **hospital tank or under treatment**, so space isn't scored. Follow your vet's plan. Keep it bare, warm, quiet and well aired, and test the water every day.{R}"] if c.rest else None


@rule("FA03", "activity", "Flow, air and layout", "Always", ["FS02", "FS05", "FS15"])
def fa03(c):
    slow = c.p["group"] in ("Betta", "Goldfish")
    return ["Fish breathe oxygen from the water. The surface should always ripple a little. Warm water holds less oxygen, so add air in hot weather.", ("This kind likes slow, calm water, so turn the flow down or aim it at the glass." if slow else "Leave open water in the middle to swim, with plants and rocks at the back and sides.") + R]


@rule("FA04", "activity", "Finding a new home", "Always", ["FS08", "FS11"])
def fa04(c):
    return ["**Never release a fish** into a pond, river, lake or the sea, and never flush a live one. It can die slowly, or harm wildlife.", "If you can't keep it, ask a store, a fish club, a school or your vet to help find it a home."]


# ---------------- behavioral ----------------
@rule("FB01", "behavioral", "Tank mates", "Always", ["FS02", "FS16", "FS17", "FS24", "FS27", "FS28"])
def fb01(c):
    g, out = c.p["group"], []
    if c.p["school"] == "yes":
        out.append("This is a schooling fish. Keep **5 or more** of the same kind, or it lives in fear.")
        if c.r.get("small_school"):
            out.append(f"{c.name} has too few of its own kind. Add more only if the tank has room.")
    elif g == "Betta":
        out.append("Bettas often do best alone. **Never keep two males together**, and avoid fin nippers such as tiger barbs.")
    elif c.salt:
        out.append("Many saltwater fish guard a territory. Add the calmest fish first and the boldest last, one or two at a time." + R)
    else:
        out.append("Mix only fish that like the same water and temperature, and that can't fit in each other's mouths." + R)
    if c.r.get("bullied"):
        out.append(f"**{c.name} is being chased or nipped.** Move the bully or {c.name}, add hiding places, and check the fins for damage.")
    return out


@rule("FB02", "behavioral", "Places to hide", "Always", ["FS02", "FS12"])
def fb02(c):
    return ["Plants, caves and rocks break up the view and let shy fish rest. Aim for one hiding place for each fish." + R] + ([f"{c.name} has nowhere to hide. Add a cave or some plants this week."] if c.r.get("no_hiding") else []) + ["A fish that suddenly hides all day may be ill."]


@rule("FB03", "behavioral", "Day and night", "Always", ["FS02"])
def fb03(c):
    return ["Fish need dark nights. Use a timer for **8 to 10 hours of light** a day, and keep the tank out of direct sun." + R] + (["**Change this first:** your lights stay on all day and night, and that stresses fish."] if c.r.get("light") else []) + (["Sun falls on your tank. It can overheat the water and grow algae, so move the tank or use a blind."] if c.r.get("sun") else [])


@rule("FB04", "behavioral", "Pacing the glass", "Reported", ["FS26"])
def fb04(c):
    return [f"Swimming up and down the glass for hours can mean poor water, too little room, a bully, or its own reflection. Test the water first.{R}"] if c.r.get("pacing") else None


# ---------------- hygiene (water and tank care) ----------------
@rule("FH01", "hygiene", "Water changes", "Always", ["FS01", "FS15", "FS16", "FS18", "FS02"])
def fh01(c):
    out = ["Change **10-25% of the water every 2 weeks**, at the same temperature. Small tanks need it every week."]
    if c.r.get("change_never"):
        out.append("**Change this first:** topping up isn't a water change. Waste stays behind, and the pH can crash. Test the pH before you start. If it is under 6, ask a fish vet first.")
    elif c.r.get("change_late"):
        out.append("Yours is changed less than once a month. Start with small, regular changes.")
    if c.r.get("change_all"):
        out.append("**Never change all the water at once.** It shocks the fish and upsets the good bacteria.")
    return out


@rule("FH02", "hygiene", "Tap water", "Always", ["FS02", "FS05"])
def fh02(c):
    return ["City water holds chlorine or chloramine, and both are **toxic to fish**. Treat every drop with water conditioner before it goes in."] + (["**Change this first:** use conditioner every time, even for a small top-up."] if c.r.get("no_conditioner") or c.r.get("sometimes_conditioner") else [])


@rule("FH03", "hygiene", "Testing the water", "Always", ["FS06", "FS04", "FS12"])
def fh03(c):
    out = ["Test **ammonia, nitrite, nitrate and pH every week**. In a new tank, or when ammonia or nitrite shows, test every day. Clear water can still be harmful."]
    if c.r["w"]["ammonia"] or c.r["w"]["nitrite"]:
        out.append("**Your last test showed ammonia or nitrite.** Both should be 0. Feed less, change some water, and test daily until both are 0.")
    elif c.r.get("test_never") or c.r.get("test_late"):
        out.append("Buy a liquid test kit, or ask a fish store to test a sample this week." + R)
    return out


@rule("FH04", "hygiene", "A new tank", "Tank or pond running under 6 weeks", ["FS02", "FS03", "FS06"])
def fh04(c):
    return ["Good filter bacteria need about **4 to 6 weeks** to grow. Until then ammonia can climb to deadly levels, most often in weeks 1 to 3.", "Add only one or two fish at a time, feed lightly, and test every day. Don't replace the filter material yet."] if c.r.get("new_tank") else None


@rule("FH05", "hygiene", "Filter and equipment", "Always", ["FS01", "FS02", "FS05"])
def fh05(c):
    out = ["Run the filter day and night. **Rinse the filter sponge in old tank water, never under the tap**, so the good bacteria live." + R, "Check the heater, filter and air every day. Keep a battery air pump for power cuts." + R]
    if c.r.get("nofilter"):
        out.insert(0, "**Change this first:** there's no filter, so waste builds up fast. Add a filter made for this tank size.")
    elif c.r.get("filter_off"):
        out.insert(0, "Yours is switched off at times. The good bacteria start to die without flow, so leave it on.")
    return out


@rule("FH06", "hygiene", "Temperature", "Always", ["FS02", "FS15", "FS17", "FS18"])
def fh06(c):
    lo, hi = c.p["temp"]
    if c.a.get("housing") == "Outdoor pond":
        return ["Pond water follows the season, so don't heat it quickly. Check the temperature before you feed, and add shade and air in hot weather." + R] + ([f"Yours is {float(c.a['temp_f']):g}°F, which is too warm."] if c.r["w"]["temp"] else [])
    out = [f"Target for this kind: **{lo}-{hi}°F**, with no more than 2 degrees of change in a day. Check a thermometer daily."]
    if c.r["w"]["temp"]:
        out.append(f"Yours is {float(c.a['temp_f']):g}°F, which is too {'cold' if c.r['w']['cold'] else 'warm'}. Correct it slowly.")
    if c.a.get("heater") == "No" and c.p["breed"] not in ("Goldfish", "Koi"):
        out.append("This kind needs a heater with a thermostat.")
    return out


@rule("FH07", "hygiene", "Salt level", "Saltwater kind", ["FS18", "FS24", "FS02", "FS06"])
def fh07(c):
    if not c.salt:
        return None
    return ["Keep specific gravity at **1.020-1.025**, and check it daily. It shouldn't move more than 0.001 in a day.", "Water evaporates but salt stays. **Top up with treated fresh water**, and use mixed salt water only for water changes." + R] + ([f"Yours is {float(c.a['gravity']):.3f}. Correct it slowly."] if c.r["w"]["gravity"] else [])
