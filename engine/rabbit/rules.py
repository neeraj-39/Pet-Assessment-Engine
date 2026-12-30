"""Rabbit advice rules. Ids: LM medical, LN nutritional, LA activity, LB behavioral, LH hygiene. RB13 = Spencera proposal, no outside source. RB17 = Dr. Anil's review of v1.0."""
from ..exotic import small
from ..exotic.core import R, cups, rule_table

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("LM01", "medical", "RHDV2 vaccine", "Always", ["RB01", "RB11"])
def lm01(c):
    out = ["**Rabbit hemorrhagic disease (RHDV2)** spreads easily and is often fatal, sometimes with no warning. Insects, hay, shoes and other rabbits can carry it, so indoor rabbits are at risk too.",
           f"It is the **one routine vaccine** for pet rabbits in the US: two doses 3 weeks apart, then a yearly booster.{R}"]
    v = c.a.get("vac_rhd")
    if v == "Up to date":
        out.append(f"{c.name}'s vaccine is up to date. Put the yearly date in your reminders.")
    elif v:
        out.append(f"{c.name}'s vaccine is {'overdue' if v == 'Overdue' else 'not confirmed' if v == 'Not sure' else 'not done yet'}. Ask your vet to {'update' if v == 'Overdue' else 'start'} it" + (", and keep outdoor time off wild-rabbit ground until then." if c.a.get("living") != "Indoors only" else "."))
    if c.a.get("wildlife") in ("Often", "Sometimes"):
        out.append(f"You told us {c.name} has contact with wildlife. Keep {c.him} away from wild rabbits and the places they feed.")
    return out


@rule("LM02", "medical", "Gut stasis: the biggest risk", "Always", ["RB06", "RB04", "RB07", "RB14", "RB17"])
def lm02(c):
    out = ["A rabbit's gut must keep moving all day. When it slows or stops (**gut stasis**), gas and pain build up fast. Low-fiber food, stress, pain and bad teeth are the usual causes.",
           "**Learn what's normal:** many round, dry droppings and a steady appetite. Eating a little less, or a refused treat, means **see a vet the same day**. **Not eating, no droppings, or fewer or smaller droppings than usual is an emergency: go to a vet now.**"]
    if small.ever(c, "Gut slowdown (stasis)"):
        out.append(f"{c.name} has had stasis before, so act at the first small change. Ask your vet for a written plan, including what to keep at home.{R}")
    return out


@rule("LM03", "medical", "Teeth", "Always", ["RB06", "RB01", "RB14"])
def lm03(c):
    out = ["Rabbit teeth grow 4-5 inches a year. Chewing hay wears them down. Without enough hay they get long and sharp, and eating hurts.", "**Signs:** dropping food, choosing soft food, a wet chin, grinding teeth in pain, a runny eye, or weight loss. The back teeth can only be seen with a vet's scope."]
    if "Dental disease" in c.conds:
        out.append(f"Dental disease is on file for {c.name}, so {c.he} may need regular trims by a vet. Never clip teeth at home.{R}")
    return out


@rule("LM04", "medical", "Check-ups", "Always", ["RB01", "RB06", "RB14"])
def lm04(c):
    out = [f"See a vet who treats rabbits **once a year**: teeth, weight, nails and diet." + (f" At {c.age_text}, ask about twice a year and a blood test.{R}" if c.senior else "")]
    if c.r.get("exam_months", 0) > 12:
        out.append(f"There's no check-up on record for {c.name}, so book one now." if c.a["last_vet_visit"].startswith("Never") else f"{c.name}'s last check-up was over a year ago, so book one now.")
    if not c.known:
        out.append(f"We don't know {c.name}'s sex. Ask the vet to check: unspayed females are at risk of womb cancer.")
    return out + ["Take a few fresh droppings along, so the vet can check them for parasites.", "Rabbits hide illness. Weigh yours every 2 weeks on a kitchen or baby scale and write it down." + R]


@rule("LM05", "medical", "Spaying: when, and why", "Female, not spayed or not known", ["RB01", "RB05", "RB08", "RB17"])
def lm05(c):
    if not c.female or c.is_fixed:
        return None
    out = ["**Womb cancer is the most common tumor in pet rabbits**, and it is common and often fatal in unspayed females over 3. Spaying removes that risk. It also prevents surprise litters and makes many females calmer.",
           f"**When:** usually after 5-6 months of age, with a vet who operates on rabbits often. Rabbits must keep eating before and after surgery; ask for the aftercare plan.{R}"]
    if c.expecting:
        out.append(f"**For {c.name}:** talk to your vet about the date once the kits are weaned.")
    elif c.months < 5:
        out.append(f"**For {c.name}:** at {c.age_text}, ask your vet to pencil in a date.")
    elif c.senior:
        out.append(f"**For {c.name}:** at {c.age_text}, spaying is a decision for {c.his} own vet, who will examine {c.him} before planning any surgery. Talk about it at the next checkup, and watch for blood in the litter box: it can come from the womb.")
    else:
        out.append(f"**For {c.name}:** at {c.age_text}, talk to your vet about it at the next checkup. Watch for blood in the litter box: it can come from the womb.")
    return out


@rule("LM06", "medical", "Neutering: when, and why", "Male, not neutered or not known", ["RB01", "RB05"])
def lm06(c):
    if not c.male or c.is_fixed:
        return None
    return ["Neutering lowers spraying, mounting and fighting, and prevents litters. It is a smaller operation than most owners expect.", f"**When:** usually after 5 months of age. Keep him away from unspayed females for several weeks afterwards, because he can still father kits.{R}",
            f"**For {c.name}:** at {c.age_text}, " + ("ask your vet to pencil in a date." if c.months < 5 else "talk to your vet if he sprays, mounts, or you want to find him a friend.")]


@rule("LM07", "medical", "Pregnancy, birth and kits", "Female pregnant (or might be) or nursing", ["RB05", "RB09"])
def lm07(c):
    if not c.expecting:
        return None
    if c.expecting == "pregnant":
        return [f"Pregnancy lasts about **31-32 days**. If you're not sure, have a vet check {c.name}.", "Give a quiet nest box with plenty of hay a week before the due date. She will line it with her own fur.",
                "**Birth** is usually quick, often early in the morning. Straining with no kit needs a vet at once.", f"**If she eats less, go to a vet the same day.** Late in pregnancy that can be toxemia, which kills quickly.{R}", "Ask your vet before giving any medicine or flea product."]
    return ["Does feed their kits only **once or twice a day**, often at night. It can look like neglect, but it's normal. Full, round bellies mean the kits are fed.", f"Check the nest once a day for cold, thin or dead kits, and call your vet if any look weak. Weaning is at about 4-6 weeks.{R}",
            "Watch her for a hot, hard teat, poor appetite or low energy, and call your vet the same day.", "She can get pregnant again right after birth, so keep males away."]


@rule("LM08", "medical", "Conditions and medicines on file", "Any condition, surgery, allergy, medicine or supplement entered", ["RB04", "RB13", "RB14"])
def lm08(c):
    return small.on_file(c)


@rule("LM09", "medical", "Medicines that can kill", "Always", ["RB04", "RB14", "RB17"])
def lm09(c):
    named = (c.a.get("flea_product") or "").lower() if c.a.get("flea_prevention") == "Yes" else ""
    hot = [f"**{c.name}'s flea product may contain fipronil.** Don't give it again, and call your vet today.{R}"] if any(w in named for w in ("fipronil", "frontline")) else []
    return hot + ["**Never use a dog or cat flea product** without a rabbit vet's advice. **Fipronil can kill rabbits.**", "**Several common antibiotics are dangerous by mouth**, including amoxicillin-clavulanate, ampicillin and clindamycin. They wipe out the gut bacteria rabbits need.",
            "Never give leftover medicine from another pet or a person."]


@rule("LM10", "medical", "Things to watch in this breed", "Breed table has an entry (draft)", ["RB13"])
def lm10(c):
    return [f"{c.breed_plural}: {c.p['watch_for'][:1].lower() + c.p['watch_for'][1:]}.{R}"] if c.p.get("watch_for") else None


@rule("LM11", "medical", "Older rabbits", "5 years or older, or arthritis on file", ["RB03", "RB13"])
def lm11(c):
    if not (c.senior or "Arthritis" in c.conds):
        return None
    return [f"Stiff rabbits stop grooming and miss the litter box. Try a low-sided box, rugs on slippery floors and ramps instead of jumps.{R}", "Ask your vet about pain relief made safe for rabbits. Never give human pain medicine."]


@rule("LM12", "medical", "About the conditions you listed", "Sore hocks, weepy eyes, ear mites, or uterine or mammary cancer on file", ["RB06", "RB05", "RB13", "RB14"])
def lm12(c):
    k = c.conds
    lines = {"Sore hocks": "**Sore hocks:** soft, dry, deep bedding every day, and a weekly look at the heels.", "Weepy eyes": "**Weepy eyes:** often come from a bad tooth root, so ask for a check of the back teeth.",
             "Ear mites": "**Ear mites:** a vet treats them. Treat every rabbit in the home, and clean the bedding." + R, "Uterine or mammary cancer": "**Uterine or mammary cancer:** ask your vet how often to recheck, and report any blood, lump or weight loss the same day." + R}
    return [v for x, v in lines.items() if x in k] or None


@rule("LM13", "medical", "Keep your family safe", "Always", ["RB15", "RB14"])
def lm13(c):
    return small.family(c, rodent=False)


# ---------------- nutritional ----------------
@rule("LN01", "nutritional", "Hay first", "Always", ["RB02", "RB05", "RB06"])
def ln01(c):
    h = c.a.get("hay")
    out = ["**Grass hay should be about 85-90% of the diet and always there.** It keeps the gut moving and the teeth short. Timothy, orchard, meadow and oat hay are all good."]
    if h == "Always available":
        out.append(f"{c.name} always has hay. Keep it that way, and top it up twice a day so it stays fresh.")
    elif h:
        out.append(f"**Change this first:** {c.name} {'gets little or no hay' if h == 'Little or none' else 'runs out of hay'}. Offer a pile as big as {c.his} body every day, next to the litter box, where rabbits like to eat.")
    if c.r.get("alfalfa"):
        out.append(f"Alfalfa has too much calcium for an adult and can lead to bladder stones. Mix in grass hay over 2 weeks until the alfalfa is gone.")
    elif c.months < 12:
        out.append("Growing rabbits can have alfalfa. Move slowly to grass hay before the first birthday.")
    return out


@rule("LN02", "nutritional", "Pellets", "Any pellets fed", ["RB02", "RB06"])
def ln02(c):
    if c.a.get("pellet_units") in (None, "None fed"):
        return None
    t = c.s["targets"].get("pellet_tbsp")
    out = ["Pellets are a small extra, not the main meal. Choose plain, timothy-based pellets with no seeds, corn or colored bits."]
    if t:
        out.append(f"**Limit for {c.name}:** about **{t} level tablespoon{'s' if t != 1 else ''} a day** (1/4 cup per 5 lb).")
    elif c.expecting:
        out.append("While she is pregnant or nursing she needs more food. Ask your vet how many pellets to give.")
    elif c.months < 12:
        out.append(f"Young rabbits can have more pellets while they grow. Cut down slowly from about 7 months.{R}")
    if t and c.a.get("pellet_units") == "grams a day":
        out.append(f"You weigh the pellets in grams. Pour {c.name}'s daily portion into a tablespoon once, and compare it with the limit.{R}")
    if c.r.get("pellets_high"):
        out.append(f"{c.name} gets more than that. Cut back a little every few days while hay goes up.")
    if c.r.get("pellet_mix"):
        out.append("Muesli-type mixes let rabbits pick out the sugary bits. Change to a plain pellet over 2 weeks.")
    return out


@rule("LN03", "nutritional", "Leafy greens", "Always", ["RB02", "RB05", "RB06"])
def ln03(c):
    t = c.s["targets"].get("greens_cups")
    out = []
    if c.months < 3:
        out.append(f"Very young rabbits have delicate guts. Ask your vet when to start greens, then add one kind at a time in tiny amounts.{R}")
    elif t:
        out.append(f"**Aim for {c.name}:** about **{cups(t)} a day**, packed, with at least three kinds.")
    out.append("**Good every day:** romaine, red or green leaf lettuce, carrot tops, bell pepper, endive. **Smaller amounts:** kale, parsley, collards, dandelion, because they are high in calcium.")
    if c.r.get("greens") != "Every day":
        out.append(f"{c.name} doesn't get greens daily. Start with one leaf a day of one kind and add slowly over a few weeks. Soft droppings mean slow down.")
    return out


@rule("LN04", "nutritional", "Weight-loss plan", "Overweight or obese, 1 year or older, not pregnant or nursing", ["RB06", "RB13", "RB17", "RB18"])
def ln04(c):
    if not c.heavy or c.months < 12:
        return None
    return [f"{c.name} is carrying too much weight. That leads to sore heels, a dirty bottom and gut stasis.", "**How:** cut the pellets back first, but don't stop them altogether unless your vet says so. No fruit or starchy treats, unlimited grass hay, daily greens and more room to run.",
            f"**Never fast a rabbit or cut food suddenly.** The gut can stop within hours. Aim for slow loss over months, and weigh every 2 weeks with your vet's target in mind.{R}"]


@rule("LN05", "nutritional", "Thin rabbit", "Thin or very thin", ["RB04", "RB06", "RB18"])
def ln05(c):
    if (c.r.get("bcs") or 5) > 3:
        return None
    return [f"{c.name} is thin. Have a vet check the teeth and gut **before** you feed more pellets.", f"Until then, offer unlimited fresh hay and favorite greens, and weigh every few days.{R}"]


@rule("LN06", "nutritional", "Water", "Always", ["RB02", "RB13"])
def ln06(c):
    return [f"Fresh water all day. Most rabbits drink more from a heavy bowl than from a bottle.{R}"] + ([f"{c.name}'s water sometimes runs out. Add a second bowl or bottle, because a dry gut slows down."] if c.r.get("water_gaps") else []) + ["Wash the bowl or bottle every day."]


@rule("LN07", "nutritional", "Food while pregnant or nursing", "Pregnant or nursing", ["RB02", "RB09"])
def ln07(c):
    if not c.expecting:
        return None
    return [f"Unlimited hay, and alfalfa hay is fine now because she needs the extra calcium and calories.{R}", "**Don't diet her**, even if she looks round. We don't show a pellet limit or a weight-loss plan.", "Check that she eats at every meal. A missed meal means a call to your vet."]


@rule("LN08", "nutritional", "Night droppings are food", "Always", ["RB05", "RB13"])
def ln08(c):
    return ["Rabbits eat their own soft, shiny night droppings straight from the bottom. It's normal, and they need the vitamins."] + ([] if c.expecting else ["If you often find soft clumps left behind, the diet is usually too rich: cut pellets and treats, and add hay." + R])


# ---------------- activity ----------------
@rule("LA01", "activity", "Room to run", "Always, unless pregnant, nursing or on vet-ordered rest", ["RB03", "RB05", "RB17"])
def la01(c):
    if c.expecting or c.rest:
        return None
    v = c.a.get("run_space")
    out = ["Give your rabbit **enough space all the time** to hop, run, stretch out and stand upright."]
    if v == "Yes, all day":
        out.append(f"{c.name} has that. Keep it that way.")
    elif v:
        out.append(f"{c.name} {'only has that for part of the day' if v.startswith('Only') else 'rarely has that'}. " + "Join the cage to a pen, or make one room safe. Rabbits are most active at dawn and dusk.")
    if c.r.get("caged"):
        out.append("A cage or hutch alone is too small a life. Your rabbit should be able to choose when to come out.")
    return out


@rule("LA02", "activity", "Gentle movement while pregnant or nursing", "Pregnant or nursing", ["RB13"])
def la02(c):
    if not c.expecting:
        return None
    return [f"Activity isn't scored while {c.name} is {c.expecting_text}. Give her free choice: a safe pen, no chasing, no jumping games.{R}", "Avoid lifting her in the last week." if c.expecting == "pregnant" else "Let her leave the nest to rest. Kits don't need her there all day."]


@rule("LA03", "activity", "Exercise for weight loss", "Overweight and 1 year or older", ["RB06", "RB13"])
def la03(c):
    if not c.heavy or c.rest or c.months < 12:
        return None
    return [f"Scatter {c.his} pellets, or hide them in cardboard tubes, so {c.he} works for every bite. Put hay, water and litter at opposite ends of the pen.{R}", f"Check {c.his} heels weekly. Heavy rabbits get sores on hard floors."]


@rule("LA04", "activity", "Heat and safety", "Always", ["RB03", "RB05"])
def la04(c):
    out = ["Rabbits cope badly with heat. Long spells above 80°F can make them ill. Give shade, a fan nearby, cool tiles and extra water, and stay indoors on hot days.", "Lift every cord, block gaps behind furniture, and keep dogs, cats and ferrets out."]
    if c.a.get("living") == "Outdoors":
        out.append(f"{c.name} lives outdoors: check the hutch temperature twice a day in summer, and give a dry, draft-free shelter below 50°F.")
    return out


@rule("LA05", "activity", "Rest plan", "On vet-ordered rest", ["RB13"])
def la05(c):
    return [f"{c.name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Keep hay, water and litter within a few hops, and watch the droppings closely.{R}"] if c.rest else None


# ---------------- behavioral ----------------
@rule("LB01", "behavioral", "Company", "Always", ["RB03", "RB12"])
def lb01(c):
    v = c.a.get("company")
    out = ["Rabbits live in groups in the wild, and most are happiest with a bonded rabbit friend."]
    if v == "Bonded rabbit friend":
        out.append(f"{c.name} has a friend. Keep the pair together even for vet visits, so they don't need to re-bond.{R}")
    elif v == "Shares with a guinea pig":
        out.append("**Give them separate homes.** Rabbits can pass on illness to guinea pigs and injure them with a kick. They also need different food.")
    elif v:
        out.append(f"If you'd like a friend for {c.him}: both rabbits should be {'spayed or neutered' } first. House them side by side, then meet on neutral ground for short, watched visits. Adults can fight badly if rushed.")
        out.append(f"No second rabbit? Then {c.he} needs several hours of your company every day.{R}")
    return out


@rule("LB02", "behavioral", "Biting, lunging or growling", "Reported", ["RB01", "RB04", "RB13"])
def lb02(c):
    if not c.r.get("aggressive"):
        return None
    return ["Pain, fear and hormones are the usual causes. Start with a vet check" + ("." if c.is_fixed else f", and ask about {c.fix}ing."), f"Sit on the floor and let {c.him} come to you. Don't reach into the cage from above or in front of the nose, where rabbits can't see well.{R}"]


@rule("LB03", "behavioral", "Hiding, thumping and panic", "Reported", ["RB13", "RB04"])
def lb03(c):
    if not c.r.get("fearful"):
        return None
    return [f"{c.name} seems worried a lot of the time. Look for noise, other pets, new smells or too much handling.", f"Give a box with two exits, a steady routine and quiet company. If this is new, see a vet: hiding is also a sign of pain.{R}"]


@rule("LB04", "behavioral", "Chewing", "Always", ["RB03"])
def lb04(c):
    return ["Chewing is a need, not bad behavior. Offer hay, cardboard, untreated wicker, apple sticks and dried pine cones, and swap them often."] + ([f"{c.name} chews wires or furniture. Cover cords with hard tubing today: a bite can electrocute a rabbit or start a fire."] if c.r.get("wires") else [])


@rule("LB05", "behavioral", "Spraying, mounting and litter habits", "Sprays, mounts or toilets outside the box", ["RB01", "RB05", "RB13"])
def lb05(c):
    if not (c.r.get("sprays") or c.r.get("outside_box")):
        return None
    out = [f"{c.fix.capitalize()}ing helps most."] if not c.is_fixed else [f"In a {c.fixed} rabbit, new accidents can mean bladder trouble or sore joints, so see a vet."]
    return out + [f"Use a big box with hay at one end, put a few droppings in it, and place it in the corner {c.he} already uses. Clean accidents with white vinegar and water.{R}"]


@rule("LB06", "behavioral", "Handling", "Always", ["RB03", "RB05", "RB13"])
def lb06(c):
    return ["**Always support the back legs.** One hand goes under the chest and one under the bottom, held close to you. A kick in mid-air can break the spine.", "Never lift by the ears or scruff, and never turn a rabbit on its back to calm it." + R, "Children should sit on the floor and stroke, not carry."]


@rule("LB07", "behavioral", "A calm nest", "Pregnant or nursing", ["RB09", "RB13"])
def lb07(c):
    if not c.expecting:
        return None
    return ["She may dig, pull fur and guard her space. That is normal.", f"Keep visitors, other pets and loud noise away, and wash your hands before touching the nest.{R}"]


# ---------------- hygiene ----------------
@rule("LH01", "hygiene", "Bottom check and flystrike", "Always", ["RB10", "RB06", "RB13"])
def lh01(c):
    out = ["**Look at the bottom every day, twice a day in warm weather.** Flies lay eggs on damp or dirty fur, and a rabbit can go into shock from maggots within 24 hours.", "Clean a messy bottom with a damp cloth and dry it fully. Don't bathe the whole rabbit: the shock can be dangerous." + R]
    if c.r.get("bottom_never"):
        out.append(f"{c.name}'s bottom is rarely checked. Make it part of the evening feed.")
    return out


@rule("LH02", "hygiene", "Brushing", "Always", ["RB01"])
def lh02(c):
    long = c.p["coat"] == "Long"
    out = [f"{'Brush a long coat **every day**' if long else 'Brush a short coat **twice a week**'}, and more when shedding. Swallowed fur can add to gut trouble."]
    if "brushing" in c.r and c.r["brushing"] < c.r["brush_target"]:
        out.append(f"{c.name} is brushed about {c.r['brushing']:g} time{'s' if c.r['brushing'] != 1 else ''} a week, so add a few short sessions.")
    return out + ["Rabbit skin tears easily. Use a soft brush, and cut mats out with great care or let a vet or groomer do it." + R]


@rule("LH03", "hygiene", "Nails", "Always", ["RB01"])
def lh03(c):
    return ["Trim every 1-2 months. Clip only the clear tip, and shine a light through dark nails to see the pink part. Never declaw."] + ([f"{c.name}'s nails {'are overgrown' if c.a.get('nails') == 'Overgrown' else 'are overdue'}. Ask your vet to show you once."] if c.r.get("nails_overdue") and c.a.get("nails") != "Broken or bleeding" else [f"{c.name} has a broken or bleeding nail. Press on it with a clean cloth, and see a vet today.{R}"] if c.a.get("nails") == "Broken or bleeding" else [])


@rule("LH04", "hygiene", "Feet and floor", "Always", ["RB06", "RB13", "RB17"])
def lh04(c):
    out = ["Rabbits have fur, not pads, under their feet. Hard, wet or wire floors rub the heels raw."]
    if c.r.get("wire"):
        out.append(f"**Cover the wire floor today** with a solid board, a grass mat or thick hay.{R}")
    if c.r.get("heels"):
        out.append(f"{c.name} has sore or bare heels. Add deep, soft bedding now and see a vet today.")
    return out + ["Rugs, foam mats under a towel, or deep hay all work. Check the heels weekly."]


@rule("LH05", "hygiene", "Litter box and cage", "Always", ["RB01", "RB03"])
def lh05(c):
    out = ["Scoop the box **every day** and clean the whole cage once a week. Ammonia from old pee irritates the lungs."]
    if c.r.get("litter_unsafe"):
        out.append(f"**Change the litter.** {c.name} has {c.a['litter_type'].lower()}. Use paper pellets or hay: other litters can block the gut if eaten.")
    else:
        out.append("Use paper pellets or hay. Avoid clay, clumping, corncob and wood shavings.")
    return out


@rule("LH06", "hygiene", "Ears and eyes", "Always", ["RB05", "RB06"])
def lh06(c):
    return ["Look weekly. Crusts deep in the ear often mean mites. A runny eye can come from a bad tooth." + (" Lop ears trap wax, so lift them and look inside." if "Lop" in c.p["breed"] else ""), "Don't put cotton swabs or oils in the ear."]
