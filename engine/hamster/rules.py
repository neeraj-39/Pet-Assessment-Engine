"""Hamster advice rules. Ids: SM medical, SN nutritional, SA activity, SB behavioral, SH hygiene. HS12 = Spencera proposal, no outside source. HS14 = Dr. Anil's review of v1.0."""
from ..exotic import small
from ..exotic.core import R, rule_table

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("SM01", "medical", "Check-ups, and no vaccines", "Always", ["HS02", "HS05", "HS07"])
def sm01(c):
    out = ["Hamsters need **no vaccines**. What helps is a **yearly check-up** with a vet who treats them: teeth, cheek pouches, eyes, skin, feet and belly." + (f" At this age, ask about **twice a year**." if c.senior else ""),
           "Take a fresh dropping along, so the vet can check it for parasites. A new hamster should be seen within a few days of coming home."]
    if c.r.get("exam_months", 0) > 12:
        out.append(f"There's no check-up on record for {c.name}, so book one now." if c.a["last_vet_visit"].startswith("Never") else f"{c.name}'s last check-up was over a year ago, so book one now.")
    return out


@rule("SM02", "medical", "Weigh every week", "Always", ["HS02", "HS09", "HS12"])
def sm02(c):
    out = [f"Weight loss is an early sign of illness, and a few grams matter in an animal this small. Use a kitchen scale in grams **once a week**, with your hamster in a mug or small box. A drop of about 10% means a vet visit.{R}"]
    if c.r.get("weighing_rare"):
        out.append(f"{c.name} is rarely weighed. Link it to cage-cleaning day.")
    if c.p.get("adult_weight_g") and c.months >= 3:
        out.append(f"A healthy adult {c.breed_text} usually weighs {c.p['adult_weight_g']} g.")
    return out


@rule("SM03", "medical", "Wet tail and diarrhea", "Always", ["HS03", "HS04", "HS11"])
def sm03(c):
    return ["**Wet tail** is diarrhea in hamsters. It can kill in as little as 24 hours, so **see a vet the same day**. Go at once if your hamster is weak, cold or not drinking.",
            "**Signs:** wet, dirty fur around the tail, low energy, a hunched back and no appetite. Young hamsters in a new home are hit most often.", "Stress, travel, crowding and sudden food changes make it more likely. Keep the first two weeks calm, and change food slowly." + R]


@rule("SM04", "medical", "Teeth and cheek pouches", "Always", ["HS02", "HS06", "HS09", "HS11"])
def sm04(c):
    out = ["The front teeth grow for life. Pellets and safe wooden chews wear them down.", "**Signs of trouble:** drooling, wet fur around the mouth, dropping food, a swollen jaw or weight loss. See a vet the same day. Never clip teeth at home." + R,
           "**Cheek pouches** stretch back to the shoulders, so a full pouch can look like a lump. A pouch that stays full, smells or hangs out of the mouth needs a vet today." + R]
    if "Overgrown teeth" in c.conds:
        out.append(f"Overgrown teeth are on file for {c.name}, so ask your vet how often to trim them.")
    return out


@rule("SM05", "medical", "Normal things that look worrying", "Always", ["HS01", "HS05", "HS06", "HS09", "HS14", "HS18"])
def sm05(c):
    out = [("**Dark, greasy spot on the belly:** a scent gland, near the belly button in dwarf hamsters." if c.dwarf and c.p["group"] == "Dwarf" else "**Dark spot on each hip:** a scent gland. It is normal, and darker in males."), "**Bulging cheeks for a while:** usually stored food.", "**Yellow or orange front teeth:** the normal color.", "**Sleeping all day:** hamsters are awake at night.", "**Hoarding food:** normal, even when the bowl is full.", "**Creamy, cloudy pee:** normal in Syrian hamsters."]
    if not c.male:
        out.append("**Creamy, strong-smelling discharge in a female every few days:** normal around ovulation. Blood, pus or a swollen belly is not." + R)
    return out + ["**Eating droppings:** normal, and good for the gut."]


@rule("SM06", "medical", "Older hamsters", "12 months or older", ["HS03", "HS05", "HS12"])
def sm06(c):
    if c.months < 12:
        return None
    out = ["From about a year old, kidney, liver and heart disease and lumps become more common. Watch for thirst, a wetter cage, a hunched back, fast breathing, or a coat that looks scruffy."]
    if c.p["group"] == "Syrian":
        out.append("Older Syrian hamsters can get blood clots in the heart. Fast breathing or bluish gums means a vet at once.")
    if c.senior:
        out.append(f"Make life easier for {c.name}: one level, food and water close to the nest, and extra bedding for warmth.{R}")
    return out + ["Have any lump checked promptly. Some can be treated if they are found early."]


@rule("SM07", "medical", "Medicines that can harm", "Always", ["HS02", "HS03"])
def sm07(c):
    return ["**Never use leftover antibiotics or antibiotic creams.** Some kill the good bacteria in the gut and can be deadly.", "Hamsters are easily overdosed. Give only what a vet prescribed for this hamster, at the exact dose."]


@rule("SM08", "medical", "Keep your family safe", "Always", ["HS03", "HS10", "HS11"])
def sm08(c):
    return small.family(c, rodent=True) + ([f"Keep {c.name} and {c.his} food away from wild rodents, which can pass on germs."] if c.a.get("wildlife") in ("Often", "Sometimes") else [])


@rule("SM09", "medical", "Pregnancy, birth and pups", "Female pregnant (or might be) or nursing", ["HS08", "HS12"])
def sm09(c):
    if not c.expecting:
        return None
    if c.expecting == "pregnant":
        return ["Pregnancy is short: **16-22 days**, and 16-17 in Syrian hamsters. Litters usually have 6-8 pups.", "Clean the cage a few days before the due date, then leave it alone. Give plenty of plain tissue for the nest, and take out the wheel if she is heavy." + R,
                "Being restless or bleeding a little just before birth can be normal. **Straining with no pup, heavy bleeding or going limp needs a vet at once.**" + R, "Keep males away: she can get pregnant again soon after the birth." + R]
    return ["**Leave the nest alone for at least 7 days.** Too much stress can make a mother abandon or eat her pups. Put in food and water quietly.", "Pups can have softened food from about 10 days, and are weaned at 21-28 days.",
            "**Separate males and females before 8 weeks of age**, or there will be more litters. Book the pups a check-up at about a month old.", "Call your vet the same day if she stops eating, or a teat is swollen, hot or sore."]


@rule("SM10", "medical", "Conditions and medicines on file", "Any condition, surgery, allergy, medicine or supplement entered", ["HS11", "HS12"])
def sm10(c):
    return small.on_file(c)


@rule("SM11", "medical", "About the conditions you listed", "Any listed condition active", ["HS02", "HS03", "HS06", "HS11", "HS12", "HS14"])
def sm11(c):
    lines = {"Overgrown teeth": "**Overgrown teeth:** need regular trims by a vet, and chews every day.", "Sore nose": "**Sore nose:** often from rubbing on wire bars, or from dusty or damp bedding. Smooth walls and clean paper bedding help. A sore that doesn't heal needs a vet." + R,
             "Lumps or tumors": "**Lumps or tumors:** measure them every two weeks, and go back if one grows or breaks open." + R, "Mites": "**Mites:** common in older males. A vet treats them, and the cage needs frequent cleaning at the same time.",
             "Hair loss": "**Hair loss:** can come from mites, ringworm, rubbing, too little protein, hormones or kidney disease, so a vet should find the cause.",
             "Dental disease": "**Dental disease:** pellets or lab blocks and safe chews every day, a weekly weigh-in, and a vet check as often as your vet advises." + R,
             "Cheek pouch impaction": "**Cheek pouch impaction:** no sticky food and no fluffy bedding. A pouch that stays full needs a vet today; don't try to empty it yourself." + R,
             "Respiratory disease": "**Respiratory disease:** clean, low-dust paper bedding and no drafts. Fast, hard or noisy breathing is an emergency." + R,
             "Foot sores": "**Foot sores:** a solid floor and wheel, soft dry bedding, and a look at the feet every day. Go back to your vet if they get worse." + R,
             "Diabetes": "**Diabetes:** no fruit or sugary treats, water always there, and follow your vet's feeding plan. Report more thirst, a wetter cage or weight loss." + R,
             "Kidney disease": "**Kidney disease:** water always there and a weekly weigh-in. Weight loss, more thirst or a wetter cage means it may be getting worse, so call your vet."}
    return [v for k, v in lines.items() if k in c.conds] or None


@rule("SM12", "medical", "Things to know about this kind of hamster", "The table of kinds has an entry", ["HS03", "HS05", "HS06", "HS09"])
def sm12(c):
    w = c.p.get("watch_for")
    if not w:
        return None
    return [f"{c.breed_text[:1].upper() + c.breed_text[1:]}s usually live **{c.p['lifespan_yr']} years**.", f"Good to know: {w[:1].lower() + w[1:]}."]


# ---------------- nutritional ----------------
@rule("SN01", "nutritional", "Main food", "Always", ["HS01", "HS04", "HS05", "HS07", "HS14", "HS19"])
def sn01(c):
    out = ["**Lab blocks, pellets or a complete hamster food** should be the main food, with 15-20% protein. Every bite is balanced, so your hamster can't pick out only the tasty bits."]
    t = c.s["targets"].get("food")
    if t:
        out.append(f"**For {c.name}:** {t} of dry food a day. Spoons differ, so weigh it on a kitchen scale once." + R)
    elif c.expecting:
        out.append("She needs more food now, so keep the bowl topped up.")
    if c.r.get("bowl_full"):
        out.append("A full bowl hides a poor appetite. Measure the food once a day instead." + R if c.a.get("food_amount") == "More, or the bowl is always full" else f"{c.name} gets more than that, so cut it back over a week.{R}")
    if c.r.get("no_complete"):
        out.append(f"**Change this first:** {c.name} has no complete food. Bring in pellets or a complete hamster food over two weeks.{R}")
    return out


@rule("SN02", "nutritional", "Changing from seeds to pellets", "Eats seeds and no pellets or complete food; not thin, pregnant or nursing", ["HS01", "HS04", "HS05", "HS12"])
def sn02(c):
    if not c.r.get("seeds_only") or c.expecting or (c.r.get("bcs") or 5) <= 3:
        return None
    return [f"**Change this first.** Seeds are high in fat and low in nutrients, and lead to obesity. {c.name} needs a complete food as the main meal.", f"Mix a little of the new food into the old, and add more every two days over about two weeks. Weigh {c.him} twice a week, and check that the pellets are eaten, not just stored.{R}"]


@rule("SN03", "nutritional", "Fresh food and treats", "Always", ["HS01", "HS05", "HS07", "HS12"])
def sn03(c):
    out = ["**Treats: no more than 10% of the food**, counting fruit, nuts and seeds.", f"A piece of vegetable about the size of {c.his} ear is enough at a time. Good choices are cucumber, broccoli, romaine and bell pepper. Start one new food at a time.{R}", "Take out fresh food that isn't eaten the same day."]
    if c.r.get("sugary") or c.r.get("treats_daily"):
        out.append(f"{c.name} gets {'sugary treats' if c.r.get('sugary') else 'treats every day'}. Swap them for a tiny piece of vegetable, a few times a week.")
    if c.r.get("seeds_too"):
        out.append("Seeds and nuts are treats, not a second meal. Keep them inside the 10%.")
    return out


@rule("SN04", "nutritional", "Weight-loss plan", "Overweight or obese, 3 months or older, not pregnant or nursing", ["HS05", "HS12", "HS20"])
def sn04(c):
    if not c.heavy or c.months < 3:
        return None
    return [f"{c.name} is carrying too much weight.", "**How:** no seeds, nuts or fruit, measured pellets, a bigger cage floor and a good wheel. Scatter the food so it has to be found." + R, f"**Never fast a hamster.** Aim for slow loss, and weigh every week.{R}"]


@rule("SN05", "nutritional", "Thin hamster", "Thin or very thin", ["HS02", "HS12", "HS20"])
def sn05(c):
    if (c.r.get("bcs") or 5) > 3:
        return None
    return [f"{c.name} is thin. Have a vet check the teeth, gut and kidneys **before** you change the food.", f"Until then, offer the usual food and fresh water close to the nest, and weigh every day.{R}"]


@rule("SN06", "nutritional", "Water", "Always", ["HS01", "HS06", "HS07"])
def sn06(c):
    out = ["Fresh water every day, from a bottle with a metal spout. Check that it isn't blocked. A Syrian hamster drinks only about 9-12 ml, or two teaspoons, a day."]
    if c.r.get("water_gaps"):
        out.append(f"{c.name}'s water sometimes runs out. Add a second bottle.")
    return out


@rule("SN07", "nutritional", "Food while pregnant or nursing", "Pregnant or nursing", ["HS03", "HS08", "HS12"])
def sn07(c):
    if not c.expecting:
        return None
    return ["Complete food and fresh water all day." + R, "A poor diet, above all too little vitamin E, can lead to weak pups. A complete pelleted food covers it.", "**Don't diet her**, and don't change her food now. We don't show a food limit or a weight-loss plan."]


@rule("SN08", "nutritional", "The food stash", "Always", ["HS01", "HS12"])
def sn08(c):
    return ["Hamsters carry food in their cheeks and hide it. That is normal.", "Look through the stash when you clean. Take out anything fresh or damp, and leave some of the dry food, so your hamster doesn't feel robbed." + R]


# ---------------- activity ----------------
@rule("SA01", "activity", "Room to run, and the right wheel", "Always, unless pregnant, nursing or on vet-ordered rest", ["HS01", "HS03", "HS14", "HS15", "HS16"])
def sa01(c):
    if c.expecting or c.rest:
        return None
    t = c.s["targets"]
    out = [f"Give at least **{t['cage_sqin']} square inches** of unbroken floor on one level, about 39 x 20 inches (100 x 50 cm). Bigger is better. Tubes and shelves don't count."]
    if "cage_sqin" in c.r:
        out.append(f"{c.name}'s floor is about **{c.r['cage_sqin']} square inches**. " + ("That's enough." if c.r["cage_sqin"] >= t["cage_sqin"] else "Move to a larger home, or a big plastic bin with a mesh lid."))
    out.append(f"**Wheel:** solid, not wire, and at least **{t['wheel_in']} inches** across for {c.name}. The back should stay straight while running.")
    w = c.a.get("wheel")
    if w == "Wire or mesh":
        out.append("**Change the wheel this week.** Legs get caught in wire and break.")
    elif w == "Solid, but small":
        out.append(f"{c.name}'s wheel is too small. A curved back while running leads to pain.{R}")
    elif w == "No wheel":
        out.append(f"{c.name} has no wheel. Hamsters run for hours at night, so add one.")
    return out


@rule("SA02", "activity", "Quiet days while pregnant or nursing", "Pregnant or nursing", ["HS08", "HS12"])
def sa02(c):
    if not c.expecting:
        return None
    return [f"Activity isn't scored while {c.name} is {c.expecting_text}. Let her choose when to move. No handling, no ball and no trips.{R}", "Stress is the main danger now, for her and for the pups."]


@rule("SA03", "activity", "Rest plan", "On vet-ordered rest", ["HS12"])
def sa03(c):
    return [f"{c.name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Take out the wheel, keep to one level, and put food and water close to the nest.{R}"] if c.rest else None


@rule("SA04", "activity", "No exercise balls, and time outside the cage", "Always", ["HS02", "HS14", "HS16", "HS17"])
def sa04(c):
    out = ["**Don't use an exercise ball.** It can overheat, trap toes and feet, and crash into furniture, and the hamster can't get out or find its way by smell and touch. A wheel and a big cage are better.", "Outside the cage, use a closed pen on the floor. Block gaps, lift cords, and keep dogs and cats out. Many hamsters are badly hurt after an escape or a fall from a table."]
    if c.r.get("ball") or (c.a.get("ball") or "Never used") != "Never used":
        out.append(f"{c.name} uses a ball now. Put it away, and offer floor time in the pen instead.")
    return out


@rule("SA05", "activity", "Heat, cold and torpor", "Always", ["HS01", "HS06", "HS12", "HS14"])
def sa05(c):
    out = ["Aim for a steady room at about **65-79°F**, out of the sun and away from drafts, vents and radiators. A little outside that range isn't automatically unsafe.", f"**In the cold, a hamster can go into torpor**, a deep sleep that looks like death. It can start below about 41°F. Warm {c.him} slowly in your hands or a warm room, and call a vet. Don't assume the worst.{R}"]
    t = c.a.get("room_temp")
    if t in ("Gets hotter", "Gets colder"):
        out.append(f"**{c.name}'s room gets {'warmer' if t == 'Gets hotter' else 'colder'} than that.** Watch {c.him} closely, and move the cage to a steadier room if you can.")
    if c.a.get("living") in ("Garage, shed or porch", "Outdoors"):
        out.append(f"{c.name} doesn't live in a heated room. Move the cage indoors: sheds, porches and garages get too hot and too cold.{R}")
    return out


# ---------------- behavioral ----------------
@rule("SB01", "behavioral", "One hamster, one home", "Always", ["HS01", "HS05", "HS06", "HS11", "HS14"])
def sb01(c):
    v, out = c.a.get("company"), ["**Hamsters are best kept alone.** Adults fight, even if they grew up together, and the injuries can be serious."]
    if c.p["group"] == "Dwarf":
        out.append("Some dwarf hamsters get along in pairs, but fights can start at any time. Never add a new one to a group.")
    elif c.p["group"] in ("Syrian", "Chinese"):
        out.append(f"{'Syrian' if c.p['group'] == 'Syrian' else 'Chinese'} hamsters are fiercely territorial.")
    if v == "Yes, and they fight":
        out.append(f"**Separate them today, for good.** Check {c.name} for bites under the fur.")
    elif v == "Yes, and they don't fight":
        out.append(f"{c.name} shares a home now. Have a second cage ready, look for wounds every day, and separate them at the first chase or squeak.{R}")
    elif v == "Shares with another kind of animal":
        out.append("**Give them separate homes.** No other animal should share a hamster's cage.")
    elif v == "No, lives alone":
        out.append(f"{c.name} lives alone, which is right for a hamster.")
    return out


@rule("SB02", "behavioral", "Awake at night, asleep by day", "Always", ["HS01", "HS05", "HS07"])
def sb02(c):
    return ["Hamsters are awake at night. Feed, clean and play in the evening, and keep the cage somewhere quiet by day.", "**Don't wake a sleeping hamster suddenly.** It's the most common reason for a bite. Talk softly and let your hamster wake first."]


@rule("SB03", "behavioral", "Handling and bites", "Always", ["HS01", "HS02", "HS04", "HS05", "HS12"])
def sb03(c):
    out = ["Scoop with both hands under the whole body, close to the floor or over a soft surface. Never lift by the scruff or a leg." + R, "Children should sit on the floor, with an adult beside them."]
    if c.r.get("bites"):
        out.append(f"{c.name} bites or lunges. Fear, pain and being woken are the usual causes. Start by offering food from a spoon, then from your hand, for a few minutes each evening. New biting can be a sign of pain, so see a vet.{R}")
    return out


@rule("SB04", "behavioral", "Digging, nests and chewing", "Always", ["HS01", "HS02", "HS07"])
def sb04(c):
    out = ["Hamsters live in burrows. Give **several inches of paper bedding**, a nest box, and plain tissue or paper towel torn into strips.", "**No cotton balls or fluff.** They wrap around toes and legs.", "Offer wooden blocks, cardboard tubes and hiding places, and swap them often."]
    if c.r.get("thin_bedding"):
        out.append(f"{c.name}'s bedding is too thin to dig in. Make it at least 6 inches deep at one end.{R}")
    if c.r.get("no_hide"):
        out.append(f"{c.name} has no nest box. A small cardboard box with a door works tonight.")
    if c.r.get("no_chews"):
        out.append("Add something safe to chew, to keep the front teeth short.")
    return out


@rule("SB05", "behavioral", "Bar chewing and escaping", "Reported", ["HS07", "HS12", "HS02"])
def sb05(c):
    if not c.r.get("bars"):
        return None
    return [f"This usually means the cage is too small or too dull. More floor, deeper bedding, a better wheel and scattered food help most.{R}", "Check the bar spacing: half an inch for Syrian hamsters, a quarter of an inch for dwarfs. Close every door with a clip."]


@rule("SB06", "behavioral", "Not coming out at night", "Reported", ["HS02", "HS12"])
def sb06(c):
    if not c.r.get("quiet_nights"):
        return None
    return [f"A hamster that stays in the nest at night may be ill, cold or scared. Weigh {c.name}, check the food and the droppings, and see a vet if it's new.{R}"]


@rule("SB07", "behavioral", "A calm nest", "Pregnant or nursing", ["HS08", "HS12"])
def sb07(c):
    if not c.expecting:
        return None
    return ["Cover part of the cage, keep the room quiet, and don't touch the pups for the first week.", "She must live alone now. Other hamsters may hurt her or the pups." + R]


# ---------------- hygiene ----------------
@rule("SH01", "hygiene", "Cage cleaning", "Always", ["HS01", "HS07", "HS12"])
def sh01(c):
    out = ["Take out wet bedding and old fresh food **every day**. Change the bedding and wash the cage **every week** with mild, scent-free soap, then rinse and dry.", f"Keep a handful of clean, dry nest material, so the home still smells right.{R}"]
    if c.r.get("spot_late") or c.r.get("clean_late"):
        out.append(f"{c.name}'s cage needs it more often. Damp bedding irritates the skin and the lungs.{R}")
    if c.expecting:
        out.append("**While she has a nest:** only remove wet spots you can reach without touching it.")
    return out


@rule("SH02", "hygiene", "Bedding and floor", "Always", ["HS01", "HS03", "HS04", "HS13"])
def sh02(c):
    out = ["Use low-dust paper bedding on a solid floor. Avoid cedar, pine and corncob."]
    if c.r.get("bad_bedding"):
        out.append(f"**Change the bedding.** {c.name} has {c.a['bedding'].lower()}. " + ("Fluff can wrap around legs, and block the gut or the cheek pouches." if c.a["bedding"].startswith("Fluffy") else "It isn't safe for hamsters."))
    if c.r.get("wire"):
        out.append("**Cover the wire floor today** with a solid board and bedding. Feet and legs get caught in wire.")
    return out


@rule("SH03", "hygiene", "Skin, coat and sand baths", "Always", ["HS03", "HS07", "HS12"])
def sh03(c):
    out = ["**Never bathe a hamster in water.** It strips the coat and chills the body." + R, "Offer a dish of chinchilla-type **sand, not dust**, for 15-20 minutes once or twice a week." + R]
    if c.p["coat"] == "Long":
        out.append(f"{c.name} has a long coat. Comb it gently with a soft toothbrush twice a week, and pick out bedding.{R}")
    return out + ["Dry, scaly skin or hair loss over the back often means mites. Round, crusty patches can be ringworm, which spreads to people."]


@rule("SH04", "hygiene", "Bottom, feet and nails", "Always", ["HS02", "HS07", "HS12"])
def sh04(c):
    out = [f"Look at the bottom every evening while {c.he} is awake. Wet or dirty fur there can be wet tail. Check the feet and nails once a week.{R}"]
    if c.r.get("dirty"):
        out.append(f"{c.name}'s bottom is wet or dirty, so see a vet today.")
    if c.r.get("nails_overdue"):
        out.append(f"{c.name} has a broken or bleeding nail. Press on it gently with a clean cloth, and see a vet today.{R}" if c.a.get("nails") == "Broken or bleeding" else "Overgrown nails catch and twist. Ask your vet to trim them.")
    return out


@rule("SH05", "hygiene", "Eyes, ears and nose", "Always", ["HS02", "HS03"])
def sh05(c):
    return ["Eyes should be bright and dry, and the nose clean. Crusts, discharge or sneezing can come from dust, an infection or a bad tooth, so see a vet."]
