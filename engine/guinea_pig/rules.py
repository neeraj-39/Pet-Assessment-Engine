"""Guinea pig advice rules. Ids: GM medical, GN nutritional, GA activity, GB behavioral, GH hygiene. GP12 = Spencera proposal, no outside source. GP16 = Dr. Anil's review of v1.0."""
from ..exotic import small
from ..exotic.core import R, cups, rule_table

RULES, rule = rule_table()


# ---------------- medical ----------------
@rule("GM01", "medical", "Check-ups, and no vaccines", "Always", ["GP01", "GP03"])
def gm01(c):
    out = ["Guinea pigs need **no routine vaccines**. What helps is a **yearly check-up** with a vet who treats them: teeth, heart and lungs, belly, skin and feet." + (f" At {c.age_text}, ask about a visit every 6 months.{R}" if c.senior else "")]
    if c.r.get("exam_months", 0) > 12:
        out.append(f"There's no check-up on record for {c.name}, so book one now." if c.a["last_vet_visit"].startswith("Never") else f"{c.name}'s last check-up was over a year ago, so book one now.")
    return out + ["Ask the clinic how many guinea pigs they see. They need different medicines from dogs and cats."]


@rule("GM02", "medical", "Weigh every week", "Always", ["GP01", "GP04", "GP12", "GP15"])
def gm02(c):
    out = [f"Guinea pigs hide illness, and weight is the first thing to change. Use a kitchen scale **once a week** and write it down. A drop of about 10% means a vet visit.{R}"]
    if c.r.get("weighing_rare"):
        out.append(f"{c.name} is rarely weighed. Link it to cage-cleaning day.")
    return out + ["A healthy adult usually weighs 750-1,200 g."] if c.months >= 6 else out + ["Young guinea pigs should gain weight every week."]


@rule("GM03", "medical", "Teeth", "Always", ["GP04", "GP06", "GP13"])
def gm03(c):
    return ["All guinea pig teeth keep growing. Hay wears them down. Back teeth that grow too long can trap the tongue.", "**Signs:** drooling, dropping food, wanting food but not chewing it, or weight loss. Only a vet can see the back teeth."] + ([f"Dental disease is on file for {c.name}. Regular trims by a vet may be needed; never clip teeth at home.{R}"] if "Dental disease" in c.conds else [])


@rule("GM04", "medical", "Breathing infections", "Always", ["GP06", "GP04", "GP08"])
def gm04(c):
    return ["Pneumonia is one of the most serious illnesses in guinea pigs. Watch for sneezing, crusty eyes, less appetite and fast breathing.", "Keep the cage out of drafts, clean out wet bedding, avoid dusty hay, and don't house guinea pigs with rabbits, who can carry the germ without looking sick."]


@rule("GM05", "medical", "Medicines that can kill", "Always", ["GP05", "GP06", "GP16"])
def gm05(c):
    return ["**Guinea pigs are especially prone to gut trouble from antibiotics**, which can upset the good bacteria they need.", "**Never use pet-store or leftover antibiotics.** Penicillin types, erythromycin, clindamycin and some others can kill a guinea pig by upsetting the gut.", "Ask a vet before any flea, mite or pain medicine, even one that is safe for another pet."]


@rule("GM06", "medical", "Bladder stones", "Always", ["GP05", "GP06"])
def gm06(c):
    return ["Stones are common in guinea pigs. Signs are blood in the pee, squeaking while peeing, or a hunched back. Not being able to pee is an emergency" + (", and males block most easily." if c.male else "."), "Feed grass hay instead of alfalfa, plenty of fresh greens, and keep water topped up." + R] + ([f"{c.name} has had bladder trouble, so ask your vet how often to recheck."] if small.ever(c, "Bladder stones, sludge or urinary disease") else [])


@rule("GM07", "medical", "Ovarian cysts", "Female, 1 year or older, not spayed or not known", ["GP05"])
def gm07(c):
    if not c.female or c.is_fixed or c.months < 12:
        return None
    return ["Cysts on the ovaries were found in about 3 in 4 females between 1.5 and 5 years old in one report.", "**Signs:** hair loss on both sides, a bigger belly, crusty nipples or a grumpy mood. Ask your vet to feel for cysts at every check-up. Spaying treats them.", f"**For {c.name}:** at {c.age_text}, " + ("talk about it at the next check-up." if not c.expecting else "raise it once the pups are weaned.")]


@rule("GM08", "medical", "Neutering: when it helps", "Male, not neutered or not known", ["GP05", "GP08", "GP11", "GP16"])
def gm08(c):
    if not c.male or c.is_fixed:
        return None
    return ["Neutering is mostly for males who will live with females. Your vet may suggest it for other reasons too. He can still father pups for several weeks afterwards, so ask your vet when it's safe." + R, f"**For {c.name}:** " + ("he lives with females now. **Separate them today**, then talk to your vet." if c.r.get("unsafe_mix") else "keep him with males he already knows, or neuter him before he meets a female.")]


@rule("GM09", "medical", "Pregnancy, birth and pups", "Female pregnant (or might be) or nursing", ["GP04", "GP05", "GP06", "GP03"])
def gm09(c):
    if not c.expecting:
        return None
    if c.expecting == "pregnant":
        out = ["Pregnancy lasts **59-72 days**, usually about 68. **See a vet early**: birth is risky in guinea pigs."]
        if c.months >= 6 and c.a.get("had_litter") != "Yes":
            out.append("**This may be her first litter after 6 months of age.** The pelvis stiffens by then, and most of these sows need a cesarean. Plan it with your vet now, not on the day.")
        return out + ["**Go to a vet at once** if she eats less, is weak, strains with no pup, or passes 70 days.", f"In the last 2 weeks keep her calm, don't lift her more than you must, and never let her miss a meal.{R}", "Keep males away: she can get pregnant again within hours of giving birth." + R]
    return ["Pups are born with fur, open eyes and teeth, and nibble hay within days. They still need her milk for about 3 weeks." + R, "Weigh pups daily. One that doesn't gain needs a vet.", "Take male pups out at about 3 weeks, before they can father a litter." + R, "Call your vet the same day if she stops eating or a teat is hot, hard or sore."]


@rule("GM10", "medical", "Conditions and medicines on file", "Any condition, surgery, allergy, medicine or supplement entered", ["GP12", "GP13"])
def gm10(c):
    return small.on_file(c)


@rule("GM11", "medical", "Things to watch in this breed", "Breed table has an entry (draft)", ["GP12"])
def gm11(c):
    return [f"{c.breed_plural}: {c.p['watch_for'][:1].lower() + c.p['watch_for'][1:]}.{R}"] if c.p.get("watch_for") else None


@rule("GM12", "medical", "Keep your family safe", "Always", ["GP03", "GP06", "GP13", "GP14"])
def gm12(c):
    return ["**Ringworm** spreads from guinea pigs to people. Look for round, crusty bald patches, often on the face, and see a vet."] + small.family(c, rodent=True) + ([f"Keep {c.name} and {c.his} food away from wild rodents, which can pass on germs."] if c.a.get("wildlife") in ("Often", "Sometimes") else [])


@rule("GM13", "medical", "About the conditions you listed", "Scurvy, foot sores, ringworm, lumps, heat stroke, eye or nasal discharge, dental disease, or urinary disease on file", ["GP02", "GP03", "GP05", "GP06", "GP09", "GP12", "GP13", "GP16"])
def gm13(c):
    lines = {"Vitamin C deficiency (scurvy)": "**Vitamin C deficiency:** a daily source for life. Ask your vet whether a tablet is needed as well.",
             "Foot sores (bumblefoot)": "**Foot sores:** clean, dry, soft bedding, no wire, and a look at the soles every day." + R,
             "Ringworm": "**Ringworm:** it spreads to people and other pets. Wash your hands, and wash bedding hot until your vet says it has cleared." + R,
             "Lumps or tumors": "**Lumps or tumors:** measure them once a month, and book a visit if one grows, breaks open or is near a nipple." + R,
             "Heat stroke": "**Heat stroke before:** keep the room at 75°F or below, with shade and extra water on warm days.",
             "Eye or nasal discharge": "**Eye or nasal discharge:** it can be the first sign of pneumonia, so see a vet the same day if it comes back.",
             "Dental disease": "**Dental disease:** hay all day, a weekly weigh-in, and a vet check of the back teeth as often as your vet advises." + R,
             "Bladder stones, sludge or urinary disease": "**Bladder stones or urinary disease:** grass hay instead of alfalfa, and water always topped up. Blood in the pee or squeaking while peeing means a vet the same day. No pee at all is an emergency."}
    lasting = ("Vitamin C deficiency (scurvy)", "Heat stroke")                # these can come back, so the advice stays after they are resolved
    return [v for k, v in lines.items() if k in c.conds or (k in lasting and small.ever(c, k))] or None


# ---------------- nutritional ----------------
@rule("GN01", "nutritional", "Vitamin C, every day", "Always", ["GP02", "GP03", "GP04", "GP16", "GP17"])
def gn01(c):
    t = c.s["targets"].get("vitamin_c_mg")
    out = ["Like people, guinea pigs **can't make their own vitamin C**. Without it they get scurvy: a rough coat, sore joints, bleeding and infections."]
    if t:
        top, ill = c.s["targets"].get("vitamin_c_max_mg"), c.s["targets"]["vitamin_c_ill_mg"]
        out.append(f"**For {c.name}:** " + (f"**{t}-{top} mg a day**, and {ill} mg or more when ill" if top else f"at least **{t} mg a day**") + (" while she is " + c.expecting_text if c.expecting else " while still growing" if not top else "") + (f". Give the full two tablespoons of chopped bell pepper plus one other good source a day, and ask your vet if she needs a tablet.{R}" if c.expecting else f". One to two tablespoons of chopped bell pepper a day covers most guinea pigs.{R}"))
    if c.r.get("no_c"):
        out.append(f"**Change this first:** {c.name} has no reliable source. Vitamin C in pellets fades within about 3 months, and drops in the water lose strength and can put a guinea pig off drinking.")
    elif "Drops in the water" in (c.a.get("vitamin_c") or []):
        out.append("Stop the drops in the water. They lose strength quickly and can put a guinea pig off drinking.")
    return out


@rule("GN02", "nutritional", "Hay first", "Always", ["GP03", "GP01", "GP02"])
def gn02(c):
    h = c.a.get("hay")
    out = ["**Grass hay should be about 80% of the diet and always there.** It keeps the gut moving and the teeth short."]
    if h == "Always available":
        out.append(f"{c.name} always has hay. Keep it fresh and top it up twice a day.")
    else:
        out.append(f"{c.name} {'gets little or no hay' if h == 'Little or none' else 'runs out of hay'}. Too little fiber causes gas and fast decline, so fill the rack morning and evening.")
    if c.r.get("alfalfa"):
        out.append("Alfalfa has too much calcium for an adult. Change to timothy hay and timothy-based pellets over 2 weeks.")
    elif c.months < 6:
        out.append("Under 6 months, alfalfa is fine as well. Move to grass hay after that.")
    return out


@rule("GN03", "nutritional", "Pellets", "Any pellets fed", ["GP03", "GP04", "GP07"])
def gn03(c):
    if c.a.get("pellet_units") in (None, "None fed"):
        return None
    t = c.s["targets"].get("pellet_tbsp")
    out = ["Use plain guinea pig pellets with stabilized vitamin C, no seeds or colored bits. Check the milling date and use them within 90 days."]
    if t:
        out.append(f"**Limit for {c.name}:** {t} level tablespoon{'s' if t != '1' else ''} a day.")
    elif c.expecting:
        out.append("She needs more food now. Ask your vet how many pellets to give.")
    if c.r.get("pellets_high"):
        out.append(f"{c.name} gets more than that. Cut back a little every few days while hay goes up.")
    if c.r.get("pellet_wrong"):
        out.append(f"{'Rabbit pellets have no added vitamin C' if c.a['pellet_type'] == 'Rabbit pellets' else 'Mixes let guinea pigs pick out the sugary and fatty bits'}. Change to plain guinea pig pellets over 2 weeks.")
    return out


@rule("GN04", "nutritional", "Greens and vegetables", "Always", ["GP03", "GP02"])
def gn04(c):
    t = c.s["targets"].get("greens_cups")
    out = [f"**Aim for {c.name}:** about **{cups(t)} a day** of leafy greens." if t else "**Aim:** about 1/2 cup of leafy greens per 2 lb a day."]
    out.append("**Good every day:** romaine, green or red leaf lettuce, cilantro, bell pepper. **Smaller amounts:** kale, parsley, broccoli. Skip iceberg lettuce: it is mostly water." + R)
    if c.r.get("greens") != "Every day":
        out.append(f"{c.name} doesn't get greens daily. Add one new kind at a time over a week or two, and slow down if droppings go soft.")
    return out


@rule("GN05", "nutritional", "Weight-loss plan", "Overweight or obese, 6 months or older, not pregnant or nursing", ["GP06", "GP12", "GP19"])
def gn05(c):
    if not c.heavy or c.months < 6:
        return None
    return [f"{c.name} is carrying too much weight, which leads to sore feet.", "**How:** pellets down to 1 tablespoon a day, no fruit or carrot, unlimited grass hay, daily greens and more floor time.", f"**Never fast a guinea pig.** Missing meals can cause liver failure. Aim for slow loss, checked on the scale each week.{R}"]


@rule("GN06", "nutritional", "Thin guinea pig", "Thin or very thin", ["GP06", "GP12", "GP19"])
def gn06(c):
    if (c.r.get("bcs") or 5) > 3:
        return None
    return [f"{c.name} is thin. Have a vet check the teeth and lungs **before** you change the food.", f"Until then, offer unlimited hay and favorite greens, and weigh every day.{R}"]


@rule("GN07", "nutritional", "Water", "Always", ["GP01", "GP04"])
def gn07(c):
    return ["Fresh water every day, from a bottle with a metal spout or a heavy bowl. Check the bottle isn't blocked: guinea pigs push food into the spout." + R] + ([f"{c.name}'s water sometimes runs out. Add a second bottle."] if c.r.get("water_gaps") else [])


@rule("GN08", "nutritional", "Food while pregnant or nursing", "Pregnant or nursing", ["GP03", "GP05", "GP16", "GP17"])
def gn08(c):
    if not c.expecting:
        return None
    return ["Unlimited hay, more pellets, greens daily, and at least 30 mg of vitamin C per kg of body weight a day.", "Alfalfa hay is fine while nursing. Ask your vet about it before the birth.", "**Never diet a pregnant guinea pig.** Not eating late in pregnancy can bring on toxemia, which kills quickly. We don't show a pellet limit or weight-loss plan."]


# ---------------- activity ----------------
@rule("GA01", "activity", "Room to run", "Always, unless pregnant, nursing or on vet-ordered rest", ["GP07", "GP08", "GP16", "GP18"])
def ga01(c):
    if c.expecting or c.rest:
        return None
    out = [f"Guinea pigs don't climb or jump, so **floor space** is what counts. The least is 7.5 square feet (30 x 36 inches) for one or two, 10.5 for three and 13 for four. **Better:** 10.5 for two, 13 for three and 16 or more for four."]
    if "cage_sqft" in c.r:
        out.append(f"{c.name}'s cage is about **{c.r['cage_sqft']:g} square feet**; at least **{c.r['cage_need']:g}** is needed for {c.pigs} guinea pig{'s' if c.pigs != 1 else ''}. " + (("That's a good size." if c.r["cage_sqft"] >= c.better else f"That's enough, and {c.better:g} or more is better.") if c.r["cage_sqft"] >= c.r["cage_need"] else "Join on a second pen or move to a larger one."))
    ft = c.a.get("floor_time")
    return out + ["Add supervised floor time every day in a safe, closed-off area." + ("" if ft == "Every day" else f" {c.name} gets it {ft.lower()}, so start with 15-20 minutes in the evening.{R}")]


@rule("GA02", "activity", "Quiet movement while pregnant or nursing", "Pregnant or nursing", ["GP05", "GP12"])
def ga02(c):
    if not c.expecting:
        return None
    return [f"Activity isn't scored while {c.name} is {c.expecting_text}. Keep her on one level with food, water and a hide close together.{R}", "Stress can bring on illness late in pregnancy: no baths, no new cage mates, no travel unless it's to the vet."]


@rule("GA03", "activity", "Rest plan", "On vet-ordered rest", ["GP12"])
def ga03(c):
    return [f"{c.name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Keep hay, water and a hide within a few steps, and check that {c.he} eats.{R}"] if c.rest else None


@rule("GA04", "activity", "Heat, cold and safety", "Always", ["GP08", "GP09", "GP10", "GP05", "GP16"])
def ga04(c):
    out = ["Keep the room at **65-75°F**. Above about 85°F guinea pigs can get heatstroke: lying stretched out, panting and drooling.", "Lift cords, block gaps behind furniture, and keep dogs, cats and ferrets out."]
    if c.a.get("room_temp") == "Gets hotter":
        out.append(f"**{c.name}'s room gets too warm.** Move the cage to the coolest room, out of the sun, and run a fan nearby, not straight at the cage.")
    if c.a.get("living") == "Outdoors":
        out.append(f"{c.name} lives outdoors. Bring {c.him} in when it's above 75°F or below 65°F.")
    return out


@rule("GA05", "activity", "No wheels or balls", "Always", ["GP12"])
def ga05(c):
    return [f"Exercise wheels, balls, leashes and harnesses can injure a guinea pig's back. Use tunnels, boxes and food trails instead.{R}"]


# ---------------- behavioral ----------------
@rule("GB01", "behavioral", "Company", "Always", ["GP04", "GP08", "GP11", "GP09"])
def gb01(c):
    v = c.a.get("company")
    out = ["Guinea pigs are herd animals and are happiest with at least one other guinea pig."]
    if v == "Lives alone":
        out.append(f"{c.name} lives alone. Think about a friend: two females, a neutered male with females, or two males who grew up together. Swap bedding first, then meet on neutral ground with two of everything.{R}")
        out.append(f"Until then, {c.he} needs your company several times a day.")
    elif v == "Shares with a rabbit":
        out.append("**Give them separate homes.** Rabbits can pass on lung infections and injure a guinea pig with a kick, and their food has no vitamin C.")
    elif v == "Males and females, not neutered":
        out.append("**Separate males and females today.** Females can get pregnant from about 6 weeks old, and again right after giving birth.")
    elif v:
        out.append("Give each guinea pig its own hide, bowl and hay pile, so nobody gets pushed away from food.")
    return out


@rule("GB02", "behavioral", "Hiding a lot", "Reported", ["GP01", "GP12"])
def gb02(c):
    if not c.r.get("fearful"):
        return None
    return [f"Guinea pigs are prey animals, so some hiding is normal. If {c.name} hides most of the day, look for noise, other pets or too much handling, and see a vet if it's new.", f"Sit nearby, talk softly and hand-feed greens at the same time every day.{R}"]


@rule("GB03", "behavioral", "Biting, chattering or fighting", "Reported", ["GP12", "GP09"])
def gb03(c):
    if not (c.r.get("bites") or c.r.get("fights")):
        return None
    return ["Teeth chattering means \"back off\". Pain, fear, crowding or two males near a female are the usual reasons.", "If blood is drawn, separate them side by side with mesh between, and see a vet for the wounds." if c.r.get("fights") else f"Stop what you're doing, let {c.him} settle, and try again later with food.", f"More space and two of everything often ends the arguments.{R}"]


@rule("GB04", "behavioral", "Chewing fur or bars", "Reported", ["GP12"])
def gb04(c):
    if not (c.r.get("barbers") or c.r.get("bars")):
        return None
    return [f"This usually means boredom, too little hay or too little space. Add more hay, cardboard tubes stuffed with hay, and floor time. A vet should check any bald or sore skin.{R}"]


@rule("GB05", "behavioral", "Handling", "Always", ["GP12", "GP04"])
def gb05(c):
    return [f"Slide one hand under the chest and one under the bottom, and hold {c.him} against you. A fall from a child's arms can break bones.{R}", "Children should sit on the floor and hold a guinea pig on a towel in the lap.", "Two or three short, calm sessions a day build trust faster than one long one."]


@rule("GB06", "behavioral", "A calm place for pups", "Pregnant or nursing", ["GP05", "GP12"])
def gb06(c):
    if not c.expecting:
        return None
    return [f"Keep her routine the same, with a large hide and extra bedding. Females she already knows can stay; males must go.{R}", "Handle pups gently for a few minutes a day from the first days, with clean hands." + R]


# ---------------- hygiene ----------------
@rule("GH01", "hygiene", "Cage cleaning", "Always", ["GP01", "GP04", "GP06"])
def gh01(c):
    out = ["Take out wet bedding, droppings and old greens **every day**. Clean the whole cage **every week** with mild soap or white vinegar, then rinse and dry."]
    if c.r.get("spot_late") or c.r.get("clean_late"):
        out.append(f"{c.name}'s cage needs it more often. Wet bedding burns feet and irritates the lungs.")
    out.append(f"**Change the bedding.** Pine and cedar give off oils that irritate the lungs. Use paper bedding or washable fleece." if c.r.get("bad_bedding") else "Paper bedding, 2-3 inches deep, works well. Avoid pine and cedar.")
    return out


@rule("GH02", "hygiene", "Feet", "Always", ["GP05", "GP06"])
def gh02(c):
    out = ["Check the soles **every week**. Red, swollen or scabby feet (bumblefoot) come from wire floors, dirty bedding and extra weight, and can infect the bone."]
    if c.r.get("wire"):
        out.append("**Cover the wire floor today** with a solid board and soft bedding.")
    if c.r.get("sore_feet"):
        out.append(f"{c.name} has sore feet. See a vet today and use clean fleece or towels until then.")
    elif c.r.get("feet_never"):
        out.append(f"{c.name}'s feet are rarely checked. Do it while you weigh {c.him}.")
    return out


@rule("GH03", "hygiene", "Brushing and coat", "Always", ["GP01", "GP12"])
def gh03(c):
    if c.p["coat"] == "Hairless":
        return [f"No brushing needed. Hairless guinea pigs get dry skin, sunburn and chills. Keep the room at the warmer end of 65-75°F, give fleece to hide in, and ask your vet which skin oil is safe.{R}"]
    out = ["**Brush every day** and keep the hair around the bottom trimmed short." + R if c.p["coat"] == "Long" else "Brush **once a week** with a soft brush."]
    if "brushing" in c.r and c.r["brushing"] < c.r["brush_target"]:
        out.append(f"{c.name} is brushed about {c.r['brushing']:g} time{'s' if c.r['brushing'] != 1 else ''} a week, so add a few short sessions.")
    return out


@rule("GH04", "hygiene", "Nails", "Always", ["GP01"])
def gh04(c):
    return ["Trim every few weeks, taking only the clear tip. Keep styptic powder or cornstarch ready in case one bleeds."] + ([f"{c.name}'s nails are overdue. Long nails twist the feet. Ask your vet to show you once."] if c.r.get("nails_overdue") else [])


@rule("GH05", "hygiene", "Baths and the grease gland", "Always", ["GP01", "GP11"])
def gh05(c):
    return ["Only bathe when something sticky or dirty won't brush out. Use a guinea pig shampoo, warm water, and dry fully."] + (["Males have a scent gland at the base of the back that gets greasy. Clean it gently every few weeks. Check the private area for trapped bedding or hair too." + R] if c.male else ["Check the private area weekly and wipe away anything stuck." + R])


@rule("GH06", "hygiene", "Eyes, ears and nose", "Always", ["GP01", "GP06"])
def gh06(c):
    return ["Look every day. A little milky fluid while washing the face is normal; crusts or a constant runny eye are not." + R, "Ears should be clean and dry. Itchy, crusty ears need a vet."]
