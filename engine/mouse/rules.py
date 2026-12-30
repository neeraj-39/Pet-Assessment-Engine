"""Mouse advice rules. Ids: MSM medical, MSN nutritional, MSA activity, MSB behavioral, MSH hygiene. MS15 = Spencera proposal, no outside source. All DRAFT.

Titles, conditions and sources: Clinical Review Small Mammals 2 v1.0, section 11. A line is text, or (test, text) when it shows only for some answers.
A line that ends in ^ holds our own wording or number, for the vet to check.
"""
from ..shared import pocket, small
from ..shared.pocket import due

FILL = {"weight": lambda c: c.p["adult_weight"], "sqin": lambda c: c.r["cage_sqin"], "need": lambda c: c.r["floor_need"], "treatword": lambda c: "sugary or fatty treats" if c.r.get("sugary") else "treats every day"}
RULES, add = pocket.rules(FILL)


# ---------------- medical ----------------
add("MSM01", "medical", "Check-ups, and no vaccines", "Always", ["MS07", "MS08", "MS09"],
    "Mice need **no vaccines**. Book a check-up at least once a year.",
    (lambda c: c.senior, "At this age, go **twice a year**."),
    (lambda c: due(c) and c.a["last_vet_visit"].startswith("Never"), "There's no check-up on record for {name}, so book one now."),
    (lambda c: due(c) and not c.a["last_vet_visit"].startswith("Never"), "{name}'s last check-up was over a year ago, so book one now."))
add("MSM02", "medical", "Weigh every week", "Always", ["MS14", "MS15"],
    "Weigh your mouse **once a week** in a cup on a gram scale. **A drop of about 10%, only 2-4 g, means a vet visit.**^",
    (lambda c: c.r.get("weighing"), "{name} is rarely weighed. Link it to cage-cleaning day.^"),
    (lambda c: bool(c.p.get("adult_weight")) and c.months >= 3, "A healthy adult usually weighs {weight}."))
add("MSM03", "medical", "Sneezing and chattering", "Always", ["MS01", "MS02", "MS15"],
    "**Sneezing, sniffling or a chattering noise means see a vet today.** Lung infections are serious in mice. Treatment eases the signs, but rarely clears the germ.^",
    "Fast or hard breathing means go now. Handle your mouse as little as you can.^")
add("MSM04", "medical", "Lumps", "Always", ["MS01", "MS06", "MS15"],
    "**Lumps in mice are nearly always cancer.** Early removal gives the best chance, so book a visit within the week.^",
    (lambda c: "Mammary or other lump" in c.conds, "A lump is on file for {name}. Go back sooner if it grows or breaks open.^"))
add("MSM05", "medical", "Diarrhea", "Always", ["MS01", "MS15"],
    "**Diarrhea needs a vet the same day.** Go now if your mouse is weak, cold or not drinking. Some infections spread to people, so wash your hands.^")
add("MSM06", "medical", "Older mice", "15 months or older", ["MS01", "MS10", "MS15"],
    "Older mice get stiff joints, cloudy eyes, and clots in the heart. **Fast breathing with bluish feet or gums is an emergency.** Weight loss can mean kidney disease.",
    (lambda c: c.senior, "Make life easier for {name}: one level, soft nesting, and food and water close to the nest.^"),
    show=lambda c: c.months >= 15)
add("MSM07", "medical", "Pregnancy and pups", "Pregnant or nursing", ["MS04", "MS05", "MS15"],
    "Pregnancy lasts **19-21 days**, with 10-12 pups, weaned at 21-28 days.",
    (lambda c: c.expecting == "pregnant", "**Past 21 days, see a vet today.** Move the male out now: she can get pregnant again within a day of giving birth.^"),
    (lambda c: c.expecting == "nursing", "**Leave the nest alone for at least 7 days.** Put in food and water quietly."),
    "**Separate males and females by 5 weeks of age.** Mice can breed from 6 weeks.^",
    show=lambda c: bool(c.expecting))
add("MSM08", "medical", "Medicines that can harm", "Always", ["MS15"],
    "Mice are tiny and easily overdosed. Give only what a vet prescribed for this mouse, at the exact dose.^")
add("MSM09", "medical", "Keep your family safe", "Always", ["MS01", "MS12", "MS13"],
    lambda c: small.family(c, rodent=True),
    "Mice can carry rat-bite fever and look healthy. Fever, rash or joint pain after a bite or scratch: see a doctor and mention the mouse.")
add("MSM10", "medical", "Conditions and medicines on file", "Any entered", ["MS14", "MS15"],
    lambda c: small.on_file(c))

# ---------------- nutritional ----------------
add("MSN01", "nutritional", "Main food", "Always", ["MS03", "MS07", "MS15"],
    "**Mouse pellets or lab blocks**, with small amounts of vegetables.",
    (lambda c: "food" in c.s["targets"], "**For {name}:** about 3-5 g of dry food a day."),
    (lambda c: "food" not in c.s["targets"] and bool(c.expecting), "She needs more food now, so keep the bowl topped up.^"),
    (lambda c: c.r.get("bowl"), "A heaped bowl hides a poor appetite. Put in one day's food at a time.^"),
    (lambda c: c.r.get("no_pellets") and not c.r.get("seeds_only"), "**Change this first:** {name} has no pellets. Bring them in over two weeks.^"))
add("MSN02", "nutritional", "Changing from seeds to pellets", "Eats seeds and no pellets", ["MS03", "MS15"],
    "**Change this first.** Mix pellets into the seeds, and add more over about two weeks. Weigh {him} twice a week, and check that the pellets are eaten.^",
    show=lambda c: c.r.get("seeds_only") and not c.expecting and (c.r.get("bcs") or 5) > 3)
add("MSN03", "nutritional", "Fresh food and treats", "Always", ["MS03", "MS07", "MS15"],
    "**Extras: at most 10% of the food.** Take out fresh food the same day.",
    "**Never give** chocolate, caffeine, alcohol, garlic, onion, raw beans, potato, citrus, rhubarb or fruit seeds.",
    (lambda c: c.r.get("sugary") or c.r.get("treats"), "{name} gets {treatword}. Swap them for a tiny piece of vegetable, a few times a week.^"),
    (lambda c: c.r.get("seeds_too"), "Seeds are a treat, not a second meal. Keep them inside the 10%.^"))
add("MSN04", "nutritional", "Weight-loss plan", "Overweight or obese", ["MS15"],
    "{name} is carrying too much weight. Stop seeds, measure the pellets, and give more floor and a good wheel. **Never fast a mouse.**^",
    show=lambda c: c.heavy)
add("MSN05", "nutritional", "Thin mouse", "Thin or very thin", ["MS02", "MS15"],
    "{name} is thin. Have a vet check first, **before** you change the food. Until then, offer the usual food close to the nest.^",
    show=lambda c: (c.r.get("bcs") or 5) <= 3)
add("MSN06", "nutritional", "Water, every day", "Always", ["MS03", "MS06", "MS15"],
    "**Check the bottle every day.** A mouse can die within hours without water in the heat. An adult drinks about 3-5 ml a day.",
    (lambda c: c.r.get("water"), "**{name}'s water sometimes runs out. Add a second bottle today.**^"))

# ---------------- activity ----------------
add("MSA01", "activity", "Room to run", "Always, unless on rest or pregnant", ["MS03", "MS07", "MS15"],
    "**At least 18 x 18 inches of floor and 10 inches high for up to three mice**, plus 100 square inches for each extra one. Bars or mesh a quarter inch or less.^",
    (lambda c: "cage_sqin" in c.r and c.r["cage_sqin"] >= c.r["floor_need"], "{name}'s floor is about **{sqin} square inches**. That's enough."),
    (lambda c: "cage_sqin" in c.r and c.r["cage_sqin"] < c.r["floor_need"], "{name}'s floor is about **{sqin} square inches**, and this group needs {need}. Move to a bigger one."),
    show=lambda c: not c.expecting and not c.rest)
add("MSA02", "activity", "The right wheel", "Always", ["MS03", "MS07", "MS15"],
    "A smooth, solid wheel. Wire catches feet and tails.^",
    (lambda c: c.r.get("wire_wheel"), "**Change {name}'s wheel this week.**"),
    (lambda c: c.rest, "**Leave the wheel out until the rest is over.**^"),
    (lambda c: c.r.get("no_wheel") and not c.rest, "{name} has no wheel. Add one."))
add("MSA03", "activity", "Rest plan", "On vet-ordered rest", ["MS15"],
    "{name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Take out the wheel, keep to one level, and put food and water close to the nest.^",
    show=lambda c: c.rest)
add("MSA04", "activity", "Heat, cold and drafts", "Always", ["MS01", "MS02", "MS06", "MS15"],
    "Keep the room at **64-79°F** with **30-70% humidity**, away from drafts, damp and dust.",
    (lambda c: c.a.get("room_temp") in ("Gets hotter", "Gets colder"), "{name}'s room goes outside that range. Move the cage somewhere steadier.^"))

# ---------------- behavioral ----------------
add("MSB01", "behavioral", "Company: females, males and mixed groups", "Always", ["MS03", "MS04", "MS15"],
    "**Females do well together.** Males often fight unless they were raised together, so many live better alone.",
    (lambda c: c.r.get("alone"), "{name} is a female living alone. Ask your vet how to add a female friend safely.^"),
    (lambda c: c.r.get("male_alone"), "{name} is a male living alone. That's fine, with plenty to do and time with you.^"),
    (lambda c: c.r.get("both_sexes"), "**Males and females live together here.** Separate them today: mice breed from 6 weeks of age, and a female can get pregnant again within a day of giving birth."),
    (lambda c: c.r.get("mixed"), "**Give them separate homes.** No other kind of animal should share a mouse's cage.^"))
add("MSB02", "behavioral", "When mice fight", "Reported", ["MS01", "MS03", "MS15"],
    "**Separate them today, and see a vet the same day for any bite.** Bite wounds are serious in mice.^",
    show=lambda c: c.r.get("fights"))
add("MSB03", "behavioral", "Fur chewing", "Reported", ["MS01", "MS15"],
    "A bossy mouse can chew the fur off its cage mates, leaving bald patches on healthy skin. Move that mouse out. Scabs or itching point to mites, so see a vet.^",
    show=lambda c: c.r.get("pulls_fur"))
add("MSB04", "behavioral", "Nests, tunnels and chewing", "Always", ["MS02", "MS03", "MS15"],
    "Give a nest box, tissue or paper to shred, tubes, ladders and safe wood to chew. Mice are awake at night.",
    (lambda c: c.r.get("no_nest"), "{name} is missing a nest box or nesting material. Add both tonight.^"),
    (lambda c: c.r.get("no_chews"), "Add something safe to chew. The front teeth grow for life."),
    (lambda c: c.r.get("quiet_nights"), "{name} barely comes out at night. Check the food and weight, and see a vet if it's new.^"))
add("MSB05", "behavioral", "Handling", "Always", ["MS15"],
    "**Scoop with both hands, or let your mouse walk into a tube.** Don't lift by the tail. Stay close to the floor or a table.^")

# ---------------- hygiene ----------------
add("MSH01", "hygiene", "Cage cleaning", "Always", ["MS03", "MS07", "MS15"],
    "Take out wet bedding and old food **every day**, change bedding twice a week, and clean the whole cage **every week**.",
    (lambda c: c.r.get("spot") or c.r.get("clean_late"), "{name}'s cage needs cleaning more often."),
    (lambda c: bool(c.expecting), "**While she has a nest:** only remove wet spots you can reach without touching it.^"))
add("MSH02", "hygiene", "Bedding and floor", "Always", ["MS03", "MS15"],
    "Paper bedding on a solid floor. **No cedar or pine.**",
    (lambda c: c.r.get("bad_bedding"), "**Change {name}'s bedding** to paper."),
    (lambda c: c.r.get("wire"), "**Cover the wire floor today.** Feet get caught in it.^"))
add("MSH03", "hygiene", "Skin and mites", "Always", ["MS01", "MS02", "MS15"],
    "Scabs and heavy scratching often mean mites, and need a vet. Round, bald patches can be ringworm, which spreads to people.^")
add("MSH04", "hygiene", "Tail and nails", "Always", ["MS01", "MS15"],
    "A tight ring or swelling on the tail means see a vet today. Air that is too dry can cause it.^",
    (lambda c: c.r.get("nails"), "{name}'s nails look overgrown. Ask your vet to trim them.^"))
add("MSH05", "hygiene", "Teeth, eyes, ears and nose", "Always", ["MS02", "MS15"],
    "The front teeth grow for life, and a vet should trim them if they get too long. Closed eyes, discharge or tilting to one side means see a vet today.^")
