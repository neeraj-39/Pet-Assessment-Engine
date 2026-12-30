"""Gerbil advice rules. Ids: GBM medical, GBN nutritional, GBA activity, GBB behavioral, GBH hygiene. GB17 = Spencera proposal, no outside source. All DRAFT.

Titles, conditions and sources: Clinical Review Small Mammals 2 v1.0, section 11. A line is text, or (test, text) when it shows only for some answers.
A line that ends in ^ holds our own wording or number, for the vet to check.
"""
from ..exotic import pocket, small
from ..exotic.pocket import due

FILL = {"weight": lambda c: c.p["adult_weight"], "tank": lambda c: f"{c.r['tank']:g}", "need": lambda c: c.r["tank_need"], "treatword": lambda c: "sugary treats" if c.r.get("sugary") else "treats every day"}
RULES, add = pocket.rules(FILL)


# ---------------- medical ----------------
add("GBM01", "medical", "Check-ups, and no vaccines", "Always", ["GB08", "GB09", "GB10"],
    "Gerbils need **no vaccines**. A yearly check-up with a droppings test finds problems early. A new gerbil should be seen within 2-3 days.",
    (lambda c: c.senior, "At this age, go **twice a year**."),
    (lambda c: due(c) and c.a["last_vet_visit"].startswith("Never"), "There's no check-up on record for {name}, so book one now."),
    (lambda c: due(c) and not c.a["last_vet_visit"].startswith("Never"), "{name}'s last check-up was over a year ago, so book one now."))
add("GBM02", "medical", "Weigh every week", "Always", ["GB16", "GB17"],
    "Use a kitchen scale in grams **once a week**, with your gerbil in a mug or small box. **A drop of about 10% means a vet visit.**^",
    (lambda c: c.r.get("weighing"), "{name} is rarely weighed. Link it to cleaning day.^"),
    (lambda c: bool(c.p.get("adult_weight")) and c.months >= 3, "A healthy adult usually weighs {weight}. Males can be heavier."))
add("GBM03", "medical", "Fits: what to do", "Always", ["GB01", "GB07", "GB17"],
    "Some gerbil families have seizures. They often start at 2-3 months of age, last a few minutes and rarely do harm.",
    "**What to do:** keep the cage dark and quiet, don't hold your gerbil, and time it. A first short seizure means see a vet today. **Over 5 minutes, or a second one the same day, means go now.**^",
    "Gentle handling in the first weeks of life may lower the risk.",
    (lambda c: "Seizures" in c.conds, "Seizures are on file for {name}. Write down the date and length of each one for your vet.^"))
add("GBM04", "medical", "The tail", "Always", ["GB01", "GB06"],
    "**Never lift or hold a gerbil by the tail.** The skin can come off, and the bare tail needs a vet today.",
    (lambda c: c.r.get("tail_lift"), "**{name} is picked up by the tail. Stop this today.** Scoop with both hands instead."))
add("GBM05", "medical", "Sore nose", "Always", ["GB01", "GB07", "GB17"],
    "A red, sore or bald nose usually comes from damp air, stress, or rubbing on bars and metal feeders. Keep humidity **under 50%**.",
    (lambda c: "Sore nose" in c.conds or c.r.get("damp"), "Check {name}'s humidity, and swap metal feeders and bars for smooth ones. A sore that doesn't heal needs a vet.^"))
add("GBM06", "medical", "Diarrhea", "Always", ["GB01", "GB17"],
    "**Diarrhea needs a vet the same day.** The most common gerbil infection causes watery diarrhea, a rough coat and a hunched back. Go now if your gerbil is weak, cold or not drinking.^")
add("GBM07", "medical", "Normal things that look worrying", "Always", ["GB03", "GB05", "GB17"],
    "**Orange-tan, bald oval on the belly:** the scent gland. It's larger in males. See a vet if it is sore or growing.",
    "**Food hidden in the bedding:** normal storing.",
    "**Loud foot drumming:** an alarm or excitement.^")
add("GBM08", "medical", "Older gerbils", "12 months or older", ["GB01", "GB07", "GB11", "GB17"],
    "Kidney disease becomes common after 1 year: watch for more thirst, more pee and tiredness. After 1.5 to 2 years, growths in the ear and on the belly gland are common.",
    (lambda c: not c.male, "Females can get ovary cysts: a swollen belly, or hair loss on both sides."),
    (lambda c: c.senior, "Make life easier for {name}: one level, with food and water close to the nest.^"),
    show=lambda c: c.months >= 12)
add("GBM09", "medical", "Medicines that can harm", "Always", ["GB07", "GB17"],
    "**Never use leftover antibiotics.** Streptomycin can kill gerbils, and some antibiotic mixes have too. Give only what a vet prescribed for this gerbil.^")
add("GBM10", "medical", "Lead and other poisons", "Always", ["GB01", "GB08", "GB17"],
    "Lead poisoning needs a vet at once. Keep gerbils away from old paint and metal parts.^",
    "Also keep away chocolate, caffeine, alcohol, cleaning products and rat bait.^")
add("GBM11", "medical", "Pregnancy and pups", "Pregnant or nursing", ["GB04", "GB07", "GB17"],
    "Pregnancy lasts about **24-26 days**, longer if she is still nursing. Litters have 1-8 pups, weaned at about 25 days.",
    (lambda c: c.expecting == "pregnant", "Take out the wheel and toys that could trap pups. **Past 26 days, see a vet today**, unless she is nursing a litter.^"),
    (lambda c: c.expecting == "nursing", "**Leave the nest alone for the first few days.** Don't touch the pups or clean the tank."),
    "**Separate males and females by 8 weeks of age.** They can breed from about 3 months.^",
    show=lambda c: bool(c.expecting))
add("GBM12", "medical", "Keep your family safe", "Always", ["GB01", "GB12", "GB13", "GB14", "GB17"],
    lambda c: small.family(c, rodent=True),
    "Gerbils can carry rat-bite fever and look healthy. Fever, rash or joint pain after a bite or scratch: see a doctor and mention the gerbil.",
    "**The law:** California restricts gerbils as pets. Check your state's rules.^")
add("GBM13", "medical", "Conditions and medicines on file", "Any entered", ["GB16", "GB17"],
    lambda c: small.on_file(c))

# ---------------- nutritional ----------------
add("GBN01", "nutritional", "Main food", "Always", ["GB03", "GB07", "GB09", "GB17"],
    "**Gerbil pellets or lab blocks with 18-20% protein.** Skip seed mixes: gerbils pick out the seeds and leave the rest.",
    (lambda c: "food" in c.s["targets"], "**For {name}:** 5-8 g of dry food a day. Weigh it once on a kitchen scale.^"),
    (lambda c: "food" not in c.s["targets"] and bool(c.expecting), "She needs more food now, so keep the bowl topped up.^"),
    (lambda c: c.r.get("mix"), "{name} eats a seed and pellet mix. Move to plain pellets over two weeks.^"),
    (lambda c: c.r.get("bowl"), "A full bowl hides a poor appetite. Measure the food once a day instead.^"))
add("GBN02", "nutritional", "Changing from seeds to pellets", "Eats seeds only", ["GB03", "GB17"],
    "**Change this first.** Seeds are high in fat, and a seed-only diet leads to obesity. Mix in pellets over about two weeks, and weigh {him} twice a week.^",
    show=lambda c: c.r.get("seeds_only") and not c.expecting and (c.r.get("bcs") or 5) > 3)
add("GBN03", "nutritional", "Fresh food and treats", "Always", ["GB08", "GB09", "GB17"],
    "**Extras: at most 10% of the food.** Small amounts of washed vegetables, and very little fruit.",
    "**Never give** chocolate, caffeine, alcohol, or sugary and fatty snacks.",
    (lambda c: c.r.get("sugary") or c.r.get("treats"), "{name} gets {treatword}. Swap them for a tiny piece of vegetable, a few times a week.^"))
add("GBN04", "nutritional", "Weight-loss plan", "Overweight or obese", ["GB09", "GB17"],
    "{name} is carrying too much weight. Stop seeds and fruit, measure the pellets, and give more room to dig and run. **Never fast a gerbil.**^",
    show=lambda c: c.heavy)
add("GBN05", "nutritional", "Thin gerbil", "Thin or very thin", ["GB02", "GB17"],
    "{name} is thin. Have a vet check the teeth, gut and kidneys **before** you change the food. Until then, offer the usual food close to the nest.^",
    show=lambda c: (c.r.get("bcs") or 5) <= 3)
add("GBN06", "nutritional", "Water", "Always", ["GB03", "GB17"],
    "Fresh water every day. An adult drinks only about 4 ml a day, so check that the spout isn't blocked.^",
    (lambda c: c.r.get("water"), "{name}'s water sometimes runs out. Add a second bottle.^"))

# ---------------- activity ----------------
add("GBA01", "activity", "Room to run and dig", "Always, unless on rest or pregnant", ["GB03", "GB08", "GB17"],
    "**At least 20 gallons for up to two gerbils**, and 5 gallons more for each extra one.^",
    (lambda c: "tank" in c.r and c.r["tank"] >= c.r["tank_need"], "{name}'s tank is about **{tank} gallons**. That's enough."),
    (lambda c: "tank" in c.r and c.r["tank"] < c.r["tank_need"], "{name}'s tank is about **{tank} gallons**, and this group needs {need}. Move to a bigger one."),
    show=lambda c: not c.expecting and not c.rest)
add("GBA02", "activity", "The right wheel", "Always", ["GB01", "GB03", "GB08", "GB17"],
    "One **solid** wheel for each gerbil. Slats and mesh catch feet and tails.",
    (lambda c: c.r.get("wire_wheel"), "**Change {name}'s wheel this week** to a solid one."),
    (lambda c: c.rest or c.expecting, "**Leave the wheel out for now.** Put it back when your vet says so, or when the pups are weaned.^"),
    (lambda c: c.r.get("no_wheel") and not c.rest and not c.expecting, "{name} has no wheel. Add a solid one."))
add("GBA03", "activity", "Rest plan", "On vet-ordered rest", ["GB17"],
    "{name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Take out the wheel, keep to one level, and put food and water close to the nest.^",
    show=lambda c: c.rest)
add("GBA04", "activity", "Heat and damp air", "Always", ["GB01", "GB03", "GB08", "GB17"],
    "Keep the room at **60-70°F** and under **50% humidity**, and never above 80°F. A cheap humidity meter helps.",
    (lambda c: c.r.get("damp"), "**The air is too damp for {name}.** Move the tank away from kitchens and bathrooms, or use a dehumidifier.^"),
    (lambda c: c.a.get("room_temp") in ("Gets hotter", "Gets colder"), "{name}'s room goes outside that range. Move the tank somewhere steadier.^"))

# ---------------- behavioral ----------------
add("GBB01", "behavioral", "Two gerbils are better than one", "Always", ["GB03", "GB09", "GB17"],
    "Gerbils are social. **A same-sex pair, best from the same litter, does well.** Some vets advise keeping males alone, because they can fight.^",
    (lambda c: c.r.get("alone"), "{name} lives alone. Ask your vet before adding a friend: strange gerbils can fight badly.^"),
    (lambda c: c.r.get("alone_fights"), "{name} lives alone because of fighting. That's the right choice, and costs no points.^"),
    (lambda c: c.r.get("mixed"), "**Give them separate homes.** No other kind of animal should share a gerbil's tank.^"))
add("GBB02", "behavioral", "When gerbils fight", "Reported", ["GB01", "GB03", "GB17"],
    "**Separate them today.** Look for bites on the tail and rump, and book a vet visit for any bite or scab. Don't put them back together without advice.^",
    show=lambda c: c.r.get("fights"))
add("GBB03", "behavioral", "Digging, tunnels and chewing", "Always", ["GB02", "GB03", "GB17"],
    "**Digging is the main need.** Fill about a third of the tank with paper bedding. Add tubes, cardboard boxes and safe wood to chew.",
    (lambda c: c.r.get("thin_bedding"), "{name}'s bedding is too thin to dig in. Make it deeper today."),
    (lambda c: c.r.get("no_hide"), "{name} has no nest box. A small cardboard box works tonight.^"),
    (lambda c: c.r.get("no_chews"), "Add safe wood or cardboard to chew. It keeps the front teeth short."),
    (lambda c: c.r.get("bars"), "Bar chewing or digging in one corner for hours often means too little to do. Deeper bedding and tunnels help most.^"))
add("GBB04", "behavioral", "Handling", "Always", ["GB06", "GB17"],
    "**Scoop with both hands under the belly**, and hold your gerbil low, over the tank or your lap.",
    "Gerbils aren't suitable for very young children.",
    (lambda c: c.r.get("bites"), "{name} bites. Fear is the usual cause. New biting can be pain, so see a vet if it's new.^"))

# ---------------- hygiene ----------------
add("GBH01", "hygiene", "Cleaning", "Always", ["GB03", "GB08", "GB17"],
    "Take out wet bedding and old food **every day**. Clean the whole tank about **every 2 weeks**, and keep a handful of dry bedding so it smells like home.^",
    (lambda c: c.r.get("clean_late"), "{name}'s tank needs a full clean at least every 3 weeks."),
    (lambda c: c.r.get("spot"), "Remove wet spots daily. Damp bedding harms the nose and skin.^"),
    (lambda c: bool(c.expecting), "**While she has a nest:** only remove wet spots you can reach without touching it.^"))
add("GBH02", "hygiene", "Bedding and floor", "Always", ["GB01", "GB03", "GB08"],
    "Recycled paper bedding on a solid floor. **No cedar or untreated pine.**",
    (lambda c: c.r.get("bad_bedding"), "**Change {name}'s bedding** to paper."),
    (lambda c: c.r.get("wire"), "**Cover the mesh floor.** Feet get caught and legs break."))
add("GBH03", "hygiene", "Sand baths", "Always", ["GB03", "GB07", "GB08", "GB17"],
    "Offer a dish of chinchilla **sand** at least once a week. It keeps the coat clean and dry.^",
    (lambda c: c.r.get("no_sand"), "{name} has no sand bath. Start this week."))
add("GBH04", "hygiene", "Teeth and nails", "Always", ["GB02", "GB08", "GB17"],
    "The front teeth grow for life. Overgrown teeth cause poor appetite and weight loss. **Never clip teeth at home.**^",
    (lambda c: c.r.get("nails"), "{name}'s nails look overgrown. Ask your vet to trim them.^"))
add("GBH05", "hygiene", "Eyes, ears and nose", "Always", ["GB01", "GB02", "GB17"],
    "Eyes, ears and nose should be clean and dry. Discharge needs a vet. A head tilt means see a vet today.^")
