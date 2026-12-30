"""Bird advice rules. Ids: VM medical, VN nutritional, VA activity, VB behavioral, VH hygiene. BD18 = Spencera proposal, no outside source. BD31 = Dr. Anil's review of v1.1."""
from ..exotic.core import R, rule_table

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("VM01", "medical", "Fumes: the hidden danger", "Always", ["BD02", "BD13", "BD05", "BD08"])
def vm01(c):
    out = ["**Overheated nonstick coating (PTFE, such as Teflon) gives off a gas that kills birds within minutes.** You can't see or smell it. It comes from pans, air fryers, oven liners, self-cleaning ovens, irons, hair dryers and some space heaters.",
           "Smoke, candles, aerosol sprays, bleach and paint fumes harm birds too. Keep the cage out of the kitchen."]
    if c.r.get("nonstick"):
        out.append(f"**Change this first:** your home {'has' if c.a['nonstick'] == 'Yes' else 'may have'} nonstick items. Use stainless steel or cast iron, and check labels for \"PTFE\".")
    if c.r.get("kitchen"):
        out.append(f"**Move {c.name}'s cage** away from the kitchen this week.")
    if c.r.get("smoke"):
        out.append("Smoke outdoors only, wash your hands before touching your bird, and use unscented, spray-free cleaners.")
    return out


@rule("VM02", "medical", "Check-ups", "Always", ["BD10", "BD15", "BD01", "BD31", "BD35"])
def vm02(c):
    out = ["Birds hide illness, so a **yearly check-up** matters even when all looks well. Ask for a vet who treats birds often." + (f" At {c.age_text}, ask about twice a year.{R}" if c.senior else "")]
    if c.r.get("exam_months", 0) > 12:
        out.append(f"There's no check-up on record for {c.name}, so book one now." if c.a["last_vet_visit"].startswith("Never") else f"{c.name}'s last check-up was over a year ago, so book one now.")
    if c.a.get("sex") == "Not known":
        out.append("Ask for a DNA test to find out the sex. It helps you spot egg trouble early." + R)
    return out + [f"Most pet birds need no routine vaccine. There is one for polyomavirus, meant for birds that travel or mix with other birds. **Ask your avian vet** if {c.name} needs it."]


@rule("VM03", "medical", "Weigh every week", "Always", ["BD11"])
def vm03(c):
    out = ["Feathers hide weight loss. Use a **gram scale with a perch, once a week**, before breakfast, and write it down.", "**A drop of about 10% means see a vet today.** For a 100 g cockatiel that's only 10 g."]
    if c.r.get("not_weighed"):
        out.append(f"{c.name} is rarely weighed, so a slow loss could be missed. Start this week.")
    return out


@rule("VM04", "medical", "Bird germs and your family", "Always", ["BD09", "BD14", "BD31"])
def vm04(c):
    care = [x for x in (c.a.get("household") or []) if x != "None of these"]
    return ([f"**You told us someone at home needs extra care around animals.** Let a healthy adult clean {c.name}'s cage.{R}"] if care else []) + ["**Psittacosis (parrot fever)** spreads to people through dust from droppings. In people it feels like flu: fever, chills, headache and a dry cough, 5-14 days later. If you get sick, tell your doctor you have a bird. **If someone has trouble breathing, call 911.**", "Wet droppings before you clean them, don't sweep or vacuum them dry, and wash your hands. Anyone pregnant, elderly or with a weak immune system should let someone else clean the cage." + R]


@rule("VM05", "medical", "New birds: 30 days apart", "Always", ["BD14", "BD05"])
def vm05(c):
    return ["Keep any new bird in a separate room for **30 days**, with its own dishes, and have a vet check it before they meet. Feed and clean your own bird first."] + ([f"**There's a new bird in {c.name}'s room now.** Move it today."] if c.r.get("new_bird") else [])


@rule("VM06", "medical", "Egg laying and egg binding", "Female or sex not known, 4 months or older", ["BD07", "BD03"])
def vm06(c):
    if c.male or c.months < 4 or c.expecting:
        return None
    out = ["Hens can lay eggs **without a male**. Repeated laying drains calcium, and an egg can get stuck (**egg binding**). Small birds can die of that within hours.", "**Prevent it:** pelleted food, a cuttlebone, a healthy weight, no nest boxes or dark corners, no mirrors, and stroke only the head. If she starts nesting, cut light to 8 hours a day and call your vet."]
    if c.a.get("sex") == "Not known":
        out.append(f"We don't know {c.name}'s sex, so keep this in mind.")
    return out


@rule("VM07", "medical", "Laying, sitting or raising chicks now", "Laying eggs, sitting on eggs or feeding chicks", ["BD07", "BD03", "BD18", "BD31"])
def vm07(c):
    if not c.expecting:
        return None
    if c.expecting == "laying":
        return ["Most small birds lay one egg every 1-2 days. **Straining, sitting low, a swollen belly or fluffed feathers mean go to a vet now.**" + R, "Leave the eggs, or swap them for dummy eggs. If you take them away, she may lay more.", "Cut light to 8 hours a day, remove nest boxes if you're not breeding, and stop stroking her back.", "Offer calcium: a cuttlebone or mineral block, dark greens and pellets. Ask your vet before giving calcium drops."]
    return [f"Let the parents do the feeding. Look in once or twice a day, quietly.{R}", "Call a bird vet the same day if a chick has an empty crop, feels cold or is pushed out of the nest.", "Hand-feeding is risky without training: food can go into the lungs."]


@rule("VM08", "medical", "Lead, zinc and other metals", "Always", ["BD02"])
def vm08(c):
    return ["Birds chew everything. **Lead** hides in old paint, curtain weights, stained glass, solder and fishing sinkers. **Zinc** is in galvanized wire, some cages, coins, and cheap toy clips.", "Buy stainless steel or powder-coated cages, and stainless steel clips and bowls. Signs of poisoning are weakness, throwing up, odd droppings and seizures: go to a vet now."]


@rule("VM09", "medical", "Conditions and medicines on file", "Any condition, surgery, allergy, medicine or supplement entered", ["BD18", "BD19"])
def vm09(c):
    out = []
    if c.conds:
        out.append(f"Conditions on file: {', '.join(c.conds)}. **Your vet's plan comes first**; the advice here is general.")
    al, su = ([x for x in (c.a.get(k) or []) if x not in ("None", "Not sure")] for k in ("allergies", "surgeries"))
    if su:
        out.append(f"Past injuries or surgeries on file: {', '.join(su)}.")
    if al:
        out.append(f"Allergies or bad reactions on file: {', '.join(al)}. " + ("Mention them at every visit." if c.a.get("allergy_confirmed") == "Yes" else "Ask your vet to confirm them, and mention them at every visit."))
    m = (c.a.get("medications") or []) + (c.a.get("supplements") or [])
    if m:
        out.append(f"Medicines and supplements on file: {', '.join(m)}. Spencera does not change medicines or doses. Never add pet-store antibiotics to the water.")
    return out or None


@rule("VM10", "medical", "Things to watch in this kind of bird", "The species table has an entry", ["BD22", "BD28", "BD17"])
def vm10(c):
    w = [x for x in c.p.get("watch_for", "").split("; ") if x and not (c.male and "egg" in x.lower())]
    return [f"{c.breed_plural}: {'; '.join(x[:1].lower() + x[1:] for x in w)}.{R}"] if w else None


@rule("VM11", "medical", "About the conditions you listed", "Scaly mites, beak and feather disease or vitamin A deficiency on file", ["BD16", "BD28"])
def vm11(c):
    out = []
    if "Scaly face or leg mites" in c.conds:
        out.append(f"**Scaly face or leg mites** leave white, flaky crusts on the beak, face and legs. A vet can check a skin scraping and treat it. Clean the cage well too, and don't leave crusts untreated: they can bend the beak for good.{R}")
    if "Beak and feather disease" in c.conds:
        out.append(f"**Beak and feather disease** is a virus with no cure. It spreads through touch, feather dust and dried droppings, so keep {c.name} away from other birds and ask your vet about testing and care.{R}")
    if "Vitamin A deficiency" in c.conds:
        out.append(f"**Vitamin A deficiency** comes mostly from diets of seeds and nuts. Sneezing, swelling around the eyes, sore feet or poor feathers mean {c.he} needs a vet. A slow change to pellets is the long-term fix.{R}")
    return out or None


# ---------------- nutritional ----------------
@rule("VN01", "nutritional", "The food bowl", "Always", ["BD03", "BD04", "BD10", "BD17", "BD24", "BD25", "BD26", "BD27", "BD32", "BD33"])
def vn01(c):
    g, s = c.p["group"], c.p["breed"]
    if g == "Nectar parrot":
        return ["Lories and lorikeets need a **special powdered or liquid (nectar) diet made for them**, plus fresh fruit every day." + R, "Nectar spoils fast. Give fresh nectar twice a day and wash the dish each time." + R] + ([f"**Change this first:** {c.name} isn't on a nectar diet. Talk to a bird vet this week."] if c.r.get("wrong_lory") else [])
    if g in ("Finch or canary", "Dove or pigeon"):
        out = [f"**Small-size pellets should be {'the main food' if g.startswith('Finch') else 'about half of the food'}**, with greens or other vegetables and only a small part seeds. Seed alone lacks vitamin A and calcium.{R}"]
        if c.r.get("seed_small"):
            out.append(f"{c.name} gets few or no pellets. Ask your vet how to change over slowly. It can take weeks or months, because many birds don't see pellets as food at first.{R}")
        if g == "Dove or pigeon":
            out.append(f"Doves and pigeons swallow seeds whole. Vets differ on grit for them; if you give any, use only a little oyster shell.{R}")
        return out
    out = ["**Pellets should be the main food**, with vegetables every day and a little fruit. Birds fed only seeds get fat, short of vitamin A and calcium, and sick." + " Keep seeds and nuts for treats and training."]
    if c.r.get("seed_only") or c.r.get("half_seed"):
        out.append(f"**Change this first:** {c.name} eats too much seed. " + ("Any change waits until the vet has seen this thin bird." if (c.r.get("bcs") or 5) <= 3 else "Any change waits until she has finished with the nest." if c.expecting else "Ask your vet to name the species first." if g == "Other" else "See the plan below.") if c.r.get("seed_only") else f"{c.name} gets about half pellets. " + ("Keep it that way until the vet has seen this thin bird." if (c.r.get("bcs") or 5) <= 3 else "Raise the share later, not now." if c.expecting else "Raise the share a little each week."))
    return out


@rule("VN02", "nutritional", "Changing from seeds to pellets", "Parrot on little or no pellets; not thin, laying or raising chicks", ["BD10", "BD03"])
def vn02(c):
    if not c.r.get("seed_only") or c.expecting or c.p["group"] == "Other" or (c.r.get("bcs") or 5) <= 3:
        return None
    return ["Go slowly: it can take months, up to a year. **Never starve a bird onto pellets.** It may not see them as food at all.", "**Week by week:** offer pellets in the morning when hunger is highest, seeds later; mix a few more pellets in each week; eat a pellet near your bird, or crush some over wet vegetables." + R, "**Weigh every day while you change over.** Stop and call your vet if weight falls by more than 1-2% a week, or droppings get small and dark."]


@rule("VN03", "nutritional", "Vegetables and fruit", "Always", ["BD04", "BD10"])
def vn03(c):
    out = ["Offer vegetables **every day**. Best picks are dark green or orange: kale, romaine, broccoli, carrot, sweet potato, bell pepper and squash. They give vitamin A.", "Fruit is a treat: a little berry, melon, mango or apple without seeds. Take fresh food out after 2-4 hours." + R]
    if c.r.get("veg") != "Every day":
        out.append(f"{c.name} doesn't get vegetables daily. Try them chopped, whole, clipped to the bars or warm. Birds may need to see a food many times first.")
    return out


@rule("VN04", "nutritional", "Weight-loss plan", "Overweight or obese, not laying or raising chicks", ["BD03", "BD10", "BD18"])
def vn04(c):
    if not c.heavy:
        return None
    return [f"{c.name} is carrying too much weight. That strains the heart and liver" + (" and raises the risk of egg binding." if not c.male else "."), "**How:** fewer seeds and nuts, more vegetables, food hidden in toys, and more time to fly, climb and flap.", f"**Never cut food suddenly.** Lose no more than 1-2% of body weight a week, checked on a gram scale, with your vet's target in mind.{R}"]


@rule("VN05", "nutritional", "Thin bird", "Thin or very thin", ["BD01", "BD11", "BD18"])
def vn05(c):
    if (c.r.get("bcs") or 5) > 3:
        return None
    return [f"{c.name} is thin. See a vet **before** you change the food. This is not the time to switch to pellets.", f"Until then, keep every food {c.he} likes in reach, keep {c.him} warm, and weigh daily.{R}"]


@rule("VN06", "nutritional", "Calcium, grit and vitamins", "Always", ["BD04", "BD03", "BD25", "BD26"])
def vn06(c):
    return [f"Give a **cuttlebone** (small birds) or **mineral block** (larger parrots).{' ' + c.name + ' has none, so add one.' if c.r.get('no_calcium') else ''} No salt blocks.", "Most pet birds don't need grit. Don't add vitamins to the water: they spoil it, and pellets already contain them."]


@rule("VN07", "nutritional", "Water", "Always", ["BD04", "BD08"])
def vn07(c):
    return ["Change water at least **once a day**, and wash the dish with hot, soapy water. Offer two sources, such as a dish and a bottle, in case one blocks."] + ([f"{c.name}'s water isn't changed daily. Germs grow in it within hours."] if c.r.get("water_old") else [])


@rule("VN08", "nutritional", "Food while laying or raising chicks", "Laying eggs, sitting on eggs or feeding chicks", ["BD03", "BD07", "BD18"])
def vn08(c):
    if not c.expecting:
        return None
    return ["Keep pellets, greens and a cuttlebone or mineral block always in reach. She needs the calcium.", f"**No weight-loss plan and no change of diet now.** Weigh her every day if she lets you.{R}", "Cut back on warm, soft and high-fat food if you don't want more eggs: it signals breeding season." if c.expecting == "laying" else f"Parents feeding chicks eat much more. Refill dishes several times a day.{R}"]


# ---------------- activity ----------------
@rule("VA01", "activity", "Room to move and fly", "Always, unless laying, raising chicks or on vet-ordered rest", ["BD05", "BD08", "BD18", "BD31"])
def va01(c):
    if c.expecting or c.rest:
        return None
    out = [f"The cage should be at least **1.5 to 2 times the wingspan** in every direction, wider rather than taller, with bars too narrow for the head to fit through."]
    if c.r.get("room") != "Yes, with room to spare":
        out.append(f"{c.name}'s cage is {'too small' if c.r.get('room') == 'No' else 'only just big enough'}. Plan for a bigger one.")
    if c.p["group"] == "Finch or canary":
        return out + [f"Finches and canaries like to fly, not to be handled. A long flight cage does more for them than time outside it.{R}"]
    h, t = float(c.a.get("out_hours") or 0), c.s["targets"]["out_hours"]
    return out + [f"Aim for **at least {t} hours a day** out of the cage, with someone watching.", f"{c.name} gets about {h:g} hour{'s' if h != 1 else ''}. " + ("That's a good amount." if h >= t else "Add short sessions, morning and evening.")]


@rule("VA02", "activity", "Quiet days while laying or raising chicks", "Laying eggs, sitting on eggs or feeding chicks", ["BD07", "BD18"])
def va02(c):
    if not c.expecting:
        return None
    return [f"Activity isn't scored while {c.name} is {c.expecting_text}. Let her choose when to come out.{R}", "Keep the room calm, and don't move the cage or add new toys near the nest."]


@rule("VA03", "activity", "Rest plan", "On vet-ordered rest", ["BD18"])
def va03(c):
    return [f"{c.name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Use low perches, with food and water close by.{R}"] if c.rest else None


@rule("VA04", "activity", "Safe time out of the cage", "Always", ["BD05", "BD02", "BD18"])
def va04(c):
    return ["**Before the door opens:** close windows, doors and toilet lids; cover mirrors and big windows; switch off ceiling fans and the stove; put dogs and cats in another room.", "Stay in the room the whole time. Most accidents happen in seconds." + R]


@rule("VA05", "activity", "Wings", "Always", ["BD06"])
def va05(c):
    out = ["Flying is the best exercise there is. If you choose to trim, have a **professional** do it: a bad trim makes a bird crash. A few millimeters of new feather can bring flight back, so never take a trimmed bird outside loose."]
    if c.r.get("home_trim"):
        out.append(f"{c.name}'s wings are trimmed at home. Ask your vet to do the next one, or to talk through leaving them long.")
    return out + ["A microchip helps you get a lost bird back" + (f". {c.name} has no microchip or leg band, so ask about one." if c.a.get("chip") == "No" else ".")]


# ---------------- behavioral ----------------
@rule("VB01", "behavioral", "Company", "Always", ["BD05", "BD12", "BD18"])
def vb01(c):
    v = c.a.get("company")
    out = ["Birds are flock animals. Without company they get bored, loud and stressed." + R]
    if v == "No other bird, and often home alone":
        out.append(f"{c.name} is often alone. Plan steady times each day to talk, train and eat near {c.him}, and leave a radio on low. A second bird can help, but ask a bird vet first which kinds can live together.")
    elif v:
        out.append(f"{c.name} has company. Keep the daily routine steady: birds love knowing what comes next.")
    return out


@rule("VB02", "behavioral", "Feather plucking", "Reported", ["BD12", "BD16"])
def vb02(c):
    if not c.r.get("plucks"):
        return None
    return ["**Start with a vet.** Infection, parasites, toxins, other illness or a poor diet can all cause plucking, so rule those out first.", "Then look at sleep, boredom, dry air, smoke and changes at home.", f"Don't react when {c.he} plucks, and never punish. Offer things to shred: paper, palm leaves, soft wood.{R}"]


@rule("VB03", "behavioral", "Screaming, biting and pacing", "Reported", ["BD18", "BD12"])
def vb03(c):
    if not any(c.r.get(k) for k in ("screams", "bites", "pacing", "afraid")):
        return None
    out = ["Calling at dawn and dusk is normal. Long screaming, new biting or the same movement over and over means something is wrong: pain, fear, boredom or too little sleep."]
    if c.r.get("screams"):
        out.append("Answer the calls you like with a word or whistle, and don't rush in when the screaming starts." + R)
    if c.r.get("bites") or c.r.get("afraid"):
        out.append(f"Watch for pinned eyes, a raised neck or flared tail, and back off before the bite. Build trust with treats through the bars, a few minutes a day.{R}")
    return out


@rule("VB04", "behavioral", "Sleep", "Always", ["BD12", "BD18"])
def vb04(c):
    out = ["Birds need **10-12 hours** of dark, quiet sleep. Too little brings biting, screaming, plucking and extra hormones."]
    if c.r.get("short_sleep"):
        out.append(f"{c.name} gets about {float(c.a['sleep_hours']):g} hours. Move bedtime earlier, or use a small sleep cage in a quiet room.")
    return out + ["Covering the cage is a choice: some vets advise it, others don't. If you cover it, leave air gaps, and stop if your bird panics." + R]


@rule("VB05", "behavioral", "Toys and food puzzles", "Always", ["BD05", "BD08"])
def vb05(c):
    return ["Wild birds spend most of the day looking for food. Hide food in paper cups, cardboard and foraging toys. Swap toys every week or two."] + ([f"{c.name} has no toys. Start with paper to shred and one soft wood toy."] if c.r.get("no_toys") else []) + ["Skip mirrors, frayed rope, small bells, and clips that can trap a toe."]


@rule("VB06", "behavioral", "Hormones and nesting", "Nesting, or feeding a toy or mirror; not laying or raising chicks", ["BD07", "BD18"])
def vb06(c):
    if "Nesting, or feeding a toy or mirror" not in c.beh or c.expecting:
        return None
    return [f"{c.name} is acting as if it's breeding season. Take away mirrors, huts, boxes and any toy {c.he} feeds. Stroke only the head and neck.", "Cut light to about 8 hours a day for a few weeks, and offer less soft, warm and fatty food."]


@rule("VB07", "behavioral", "A calm nest", "Laying eggs, sitting on eggs or feeding chicks", ["BD18"])
def vb07(c):
    return [f"She may guard the nest and bite. That is normal. Keep visitors and other pets away, and move slowly around the cage.{R}"] if c.expecting else None


# ---------------- hygiene ----------------
@rule("VH01", "hygiene", "Cage cleaning", "Always", ["BD08", "BD10", "BD14"])
def vh01(c):
    out = ["Change the liner **every day** and look at the droppings as you do. Wash dishes daily. Scrub the whole cage at least once a month, with your bird in another room, then rinse and dry."]
    if c.r.get("liner_late") or c.r.get("dishes_late") or c.r.get("scrub_late"):
        out.append(f"{c.name}'s cage needs it more often. Old droppings and food grow mold and germs that settle in the lungs.")
    return out + (["**Change the liner to plain paper.** Corncob and wood chips grow mold and can block the gut if eaten, and they hide the droppings."] if c.r.get("bad_liner") else ["Newspaper or plain paper is best."])


@rule("VH02", "hygiene", "Droppings: what's normal", "Always", ["BD01", "BD18", "BD19"])
def vh02(c):
    return [f"A normal dropping has three parts: a green or brown solid part, white paste, and a little clear liquid. Learn what's normal for {c.name}.{R}", "**Go to a vet now** if there are no droppings, no white part, or droppings that are black or very bloody. See a vet today for a little blood, watery droppings or straining." + R]


@rule("VH03", "hygiene", "Baths", "Always", ["BD08"])
def vh03(c):
    return ["Offer a shallow dish or a light mist of plain lukewarm water **most days**, in the morning so the feathers dry before night. No soap or bird sprays."] + ([f"{c.name} rarely gets the chance. Try a wet lettuce leaf first: many small birds love rolling in it." + R] if c.r.get("bath_rare") else [])


@rule("VH04", "hygiene", "Perches and feet", "Always", ["BD08", "BD10", "BD06"])
def vh04(c):
    out = ["Use several perches of **different widths**, with natural wood among them, so the feet don't press on the same spot. One cement perch helps nails, but never as the main perch."]
    if c.r.get("bad_perch"):
        out.append("**Take off the sandpaper covers today.** They rub the feet raw and don't trim nails.")
    if c.r.get("same_perch"):
        out.append(f"{c.name}'s perches are all the same. Add two natural branches of different widths, from a safe tree such as apple or willow, unsprayed.{R}")
    return out


@rule("VH05", "hygiene", "Nails and beak", "Always", ["BD06", "BD11"])
def vh05(c):
    return ["Nails need a trim when they curl or catch. Take only the tip, and keep styptic powder or cornstarch ready. A vet or groomer can show you.", "Healthy beaks rarely need trimming. An overgrown or flaky beak needs a vet, not a file."] + ([f"{c.name}'s nails may be too long. Have them checked at the next visit."] if c.r.get("nails_long") else [])


@rule("VH06", "hygiene", "Air and light", "Always", ["BD10", "BD08", "BD18"])
def vh06(c):
    return ["Keep the room at **70-80°F**, away from drafts, heaters and air-conditioning vents.", "Glass blocks the UV light birds need. Offer safe outdoor time in a cage with shade, or ask your vet about a full-spectrum lamp.", "An air purifier with a HEPA filter helps with feather dust. Never use one that makes ozone." + R]
