"""Rat advice rules. Ids: RTM medical, RTN nutritional, RTA activity, RTB behavioral, RTH hygiene. RT22 = Spencera proposal, no outside source. All DRAFT.

Titles, conditions and sources: Clinical Review Small Mammals 2 v1.0, section 11. A line is text, or (test, text) when it shows only for some answers.
A line that ends in ^ holds our own wording or number, for the vet to check.
"""
from ..exotic import pocket, small
from ..exotic.pocket import due

FILL = {"weight": lambda c: c.p["adult_weight"], "minutes": lambda c: f"{c.r['out_minutes']:g}", "treatword": lambda c: "sugary or fatty treats" if c.r.get("sugary") else "treats every day",
        "spayage": lambda c: "Ask your vet about it before 6 months of age." if c.months < 6 else "Ask your vet if it still makes sense at this age."}
RULES, add = pocket.rules(FILL)


# ---------------- medical ----------------
add("RTM01", "medical", "Check-ups, and no vaccines", "Always", ["RT01", "RT14", "RT15"],
    "Rats need **no vaccines**. Book a yearly check-up with a droppings test. A new rat should be seen within a few days.",
    (lambda c: c.senior, "At this age, go **twice a year**."),
    (lambda c: due(c) and c.a["last_vet_visit"].startswith("Never"), "There's no check-up on record for {name}, so book one now."),
    (lambda c: due(c) and not c.a["last_vet_visit"].startswith("Never"), "{name}'s last check-up was over a year ago, so book one now."))
add("RTM02", "medical", "Weigh every week", "Always", ["RT12", "RT21", "RT22"],
    "Weigh your rat **once a week** on a kitchen scale. **A drop of about 10% means a vet visit.**^",
    (lambda c: c.r.get("weighing"), "{name} is rarely weighed. Link it to cage-cleaning day.^"),
    (lambda c: bool(c.p.get("adult_weight")) and c.months >= 3, "A healthy adult usually weighs {weight}. Females can be lighter."))
add("RTM03", "medical", "Lungs and sneezing", "Always", ["RT03", "RT07", "RT13", "RT22"],
    "**Lung disease is the most common killer of pet rats.** It can't be cured, but treatment eases it, so early care matters.",
    "**Sneezing or sniffling that keeps going means see a vet today.** Fast, hard or noisy breathing means go now.^",
    "Ammonia from pee makes it worse. Clean often, use paper bedding and an airy cage.",
    (lambda c: c.r.get("smoke"), "**Smoke or sprays reach {name}'s cage.** Keep them out of that room.^"),
    (lambda c: "Lung disease or mycoplasma" in c.conds, "Lung disease is on file for {name}. Ask your vet what change should bring you back the same day.^"))
add("RTM04", "medical", "Red tears", "Always", ["RT01", "RT03", "RT22"],
    "A red-brown stain around the eyes or nose is a normal fluid from a gland. **It isn't blood.**",
    "A lot of it means stress or illness, so book a vet visit. See a vet today if your rat also sneezes or is tired.^")
add("RTM05", "medical", "Lumps, and why spaying helps", "Always; spay part for unspayed females", ["RT04", "RT07", "RT14", "RT22"],
    "Mammary lumps are common in rats, and most are benign, so many can be removed. **Have any new lump checked soon**, and go sooner if it grows or breaks open.^",
    (lambda c: c.female and not c.is_fixed, "Spaying young lowers the risk of these lumps. {spayage}^"),
    (lambda c: c.is_fixed and c.female, "{name} is spayed, which lowers the risk."))
add("RTM06", "medical", "Diarrhea", "Always", ["RT04", "RT09", "RT22"],
    "**Diarrhea needs a vet the same day.** Go now if your rat is weak, cold or not drinking. Some gut infections can spread to people, so wash your hands.^")
add("RTM07", "medical", "Older rats", "18 months or older", ["RT08", "RT16", "RT22"],
    "Watch for **more thirst, more pee and weight loss** (kidney disease), and for **weak back legs or a dragging tail**.",
    (lambda c: c.senior, "Make life easier for {name}: a low cage, soft bedding, and food and water close to the nest.^"),
    show=lambda c: c.months >= 18)
add("RTM08", "medical", "Pregnancy and pups", "Pregnant or nursing", ["RT06", "RT22"],
    "Pregnancy lasts **21-23 days**, with 8-18 pups, weaned at about 21 days.",
    (lambda c: c.expecting == "pregnant", "**Past 23 days, see a vet today.** Straining, bleeding or going limp means go now.^"),
    (lambda c: c.expecting == "nursing", "**Leave the nest alone for at least 7 days.** Put in food and water quietly."),
    "**Separate males and females by 5 weeks of age.** Males can breed from 6 weeks.^",
    show=lambda c: bool(c.expecting))
add("RTM09", "medical", "Medicines that can harm", "Always", ["RT22"],
    "Give only what a vet prescribed for this rat, at the exact dose. Never use leftover or human medicine.^")
add("RTM10", "medical", "Keep your family safe", "Always", ["RT07", "RT13", "RT18", "RT19"],
    lambda c: small.family(c, rodent=True),
    "**Rat-bite fever:** rats can carry it and look healthy. Fever, rash or joint pain after a bite or scratch: see a doctor right away and mention the rat.",
    "Rats aren't a good fit for children under 5.")
add("RTM11", "medical", "Conditions and medicines on file", "Any entered", ["RT21", "RT22"],
    lambda c: small.on_file(c))

# ---------------- nutritional ----------------
add("RTN01", "nutritional", "Main food", "Always", ["RT02", "RT13", "RT20", "RT22"],
    "**Rat pellets or lab blocks**, not seed mixes. Rats pick out the seeds and leave the rest.",
    (lambda c: "food" in c.s["targets"], "**For {name}:** about 15-20 g of pellets a day.^"),
    (lambda c: "food" not in c.s["targets"] and bool(c.expecting), "She needs more food now, so keep the bowl topped up.^"),
    (lambda c: c.r.get("bowl"), "A full bowl leads to weight gain and hides a poor appetite. Measure the food once a day instead.^"),
    (lambda c: c.r.get("no_pellets") and not c.r.get("seeds_only"), "**Change this first:** {name} has no pellets. Bring them in over two weeks.^"))
add("RTN02", "nutritional", "Changing from seeds to pellets", "Eats seeds and no pellets", ["RT02", "RT22"],
    "**Change this first.** Seed mixes lead to picky eating and obesity. Mix in pellets over about two weeks, and weigh {him} twice a week.^",
    show=lambda c: c.r.get("seeds_only") and not c.expecting and (c.r.get("bcs") or 5) > 3)
add("RTN03", "nutritional", "Fresh food and treats", "Always", ["RT02", "RT11", "RT22"],
    "**Extras: at most 10% of the food.** Small amounts of vegetables and a little fruit.",
    "**Never give** chocolate, caffeine, alcohol, garlic, onion, raw beans, potato, citrus, rhubarb or fruit seeds.",
    (lambda c: c.r.get("sugary") or c.r.get("treats"), "{name} gets {treatword}. Swap them for a small piece of vegetable, a few times a week.^"),
    (lambda c: c.r.get("seeds_too"), "Seeds are a treat, not a second meal. Keep them inside the 10%.^"))
add("RTN04", "nutritional", "Weight-loss plan", "Overweight or obese", ["RT12", "RT13", "RT22"],
    "{name} is carrying too much weight. **Obesity shortens a rat's life.** Stop seeds and table food, measure the pellets, and add time out of the cage. **Never fast a rat.**^",
    show=lambda c: c.heavy)
add("RTN05", "nutritional", "Thin rat", "Thin or very thin", ["RT01", "RT22"],
    "{name} is thin. Have a vet check the teeth, lungs and kidneys **before** you change the food. Until then, offer the usual food close to the nest.^",
    show=lambda c: (c.r.get("bcs") or 5) <= 3)
add("RTN06", "nutritional", "Food for older kidneys", "Senior, or kidney disease on file", ["RT07", "RT08", "RT22"],
    "Lower-protein food with fewer calories helps older rats' kidneys. **Ask your vet which food to use** before you change it.^",
    show=lambda c: c.senior or "Kidney disease" in c.conds)
add("RTN07", "nutritional", "Water", "Always", ["RT02", "RT20", "RT22"],
    "Fresh water every day. An adult drinks about 22-33 ml a day. Check that the spout isn't blocked.^",
    (lambda c: c.r.get("water"), "{name}'s water sometimes runs out. Add a second bottle.^"))

# ---------------- activity ----------------
add("RTA01", "activity", "Time out of the cage", "Always, unless on rest or pregnant", ["RT11", "RT12", "RT22"],
    "**At least 30 minutes a day out of the cage**, watched, in a rat-proof room. No exercise balls.",
    (lambda c: c.r.get("out_minutes") is not None and c.r["out_minutes"] >= 30, "{name} gets **{minutes} minutes** a day. That's enough."),
    (lambda c: c.r.get("out_minutes") is not None and c.r["out_minutes"] < 30, "{name} gets **{minutes} minutes** a day. Add an evening session.^"),
    show=lambda c: not c.expecting and not c.rest)
add("RTA02", "activity", "Cage size and climbing", "Always", ["RT02", "RT11", "RT22"],
    "**At least 24 x 24 x 24 inches**, plus 2 square feet of floor for each rat after the second. Bars half an inch apart or less. Add shelves, ropes and hammocks to climb.^",
    (lambda c: "cage_sqin" in c.r and c.r["cage_share"] >= 1, "{name}'s cage is big enough."),
    (lambda c: "cage_sqin" in c.r and c.r["cage_share"] < 1, "**{name}'s cage is too small.** Move to a bigger one."))
add("RTA03", "activity", "The right wheel", "Has a wheel", ["RT02", "RT11", "RT22"],
    "A smooth, solid wheel at least **12-14 inches** across.",
    (lambda c: c.rest, "**Leave the wheel out until the rest is over.**^"),
    (lambda c: c.r.get("wire_wheel"), "**Change {name}'s wheel this week.** Feet and tails get caught in wire.^"),
    (lambda c: c.r.get("small_wheel"), "{name}'s wheel is too small, and bends the back.^"),
    show=lambda c: (c.a.get("wheel") or "No wheel") != "No wheel")
add("RTA04", "activity", "Rest plan", "On vet-ordered rest", ["RT22"],
    "{name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Take out the wheel, keep to one level, and put food and water close to the nest.^",
    show=lambda c: c.rest)
add("RTA05", "activity", "Heat and dry air", "Always", ["RT05", "RT07", "RT22"],
    "Keep the room at **64-79°F** with **30-70% humidity**. Dry air can cause ringtail, a tight ring that can cut off part of the tail.",
    (lambda c: c.a.get("room_temp") in ("Gets hotter", "Gets colder"), "{name}'s room goes outside that range. Move the cage somewhere steadier.^"))

# ---------------- behavioral ----------------
add("RTB01", "behavioral", "Rats need rats", "Always", ["RT02", "RT11", "RT13", "RT22"],
    "**Keep at least two rats**, same sex or neutered. Males do best if raised together.",
    (lambda c: c.r.get("alone"), "**{name} lives alone.** Rats need other rats. Ask your vet how to add a friend safely.^"),
    (lambda c: c.r.get("mixed"), "**Give them separate homes.** No other kind of animal should share a rat's cage.^"))
add("RTB02", "behavioral", "When rats fight", "Reported", ["RT02", "RT05", "RT22"],
    "**Separate them today.** Look for bites under the fur, because they can turn into abscesses. Ask your vet about neutering males that fight.^",
    show=lambda c: c.r.get("fights"))
add("RTB03", "behavioral", "Fur chewing", "Reported", ["RT05", "RT22"],
    "Shaved-looking patches on healthy skin usually mean a rat is chewing its own or a cage mate's fur. More space and more to do can help. Scabs or itching point to mites, so see a vet.^",
    show=lambda c: c.r.get("pulls_fur"))
add("RTB04", "behavioral", "Handling", "Always", ["RT11", "RT22"],
    "Pick up with both hands around the chest and under the back feet. **Never grab or hold the tail.**^",
    (lambda c: "Bites" in c.beh, "{name} bites. New biting can mean pain, so see a vet if it's new.^"))
add("RTB05", "behavioral", "Games and chews", "Always", ["RT01", "RT02", "RT11", "RT22"],
    "Rats are clever. Hide food, teach small tricks, and give boxes, tubes and safe wood to chew. The front teeth grow for life.^",
    (lambda c: c.r.get("no_hide"), "{name} has no hiding place. A cardboard box works tonight.^"),
    (lambda c: c.r.get("no_chews"), "Add something safe to chew."))

# ---------------- hygiene ----------------
add("RTH01", "hygiene", "Cage cleaning and ammonia", "Always", ["RT02", "RT03", "RT11", "RT22"],
    "Take out wet bedding and old food **every day**. Change bedding twice a week, and clean the whole cage **every week**.",
    "**If you can smell ammonia, your rat's lungs can feel it.**^",
    (lambda c: c.r.get("spot") or c.r.get("clean_late"), "{name}'s cage needs cleaning more often."),
    (lambda c: c.r.get("glass"), "**Move {name} out of the tank or bin.** It traps ammonia. Use an airy wire cage with a solid floor.^"),
    (lambda c: bool(c.expecting), "**While she has a nest:** only remove wet spots you can reach without touching it.^"))
add("RTH02", "hygiene", "Bedding and floor", "Always", ["RT02", "RT11", "RT13", "RT22"],
    "Recycled paper bedding on a solid floor. **No cedar, pine or other wood shavings.**",
    (lambda c: c.r.get("bad_bedding"), "**Change {name}'s bedding** to paper. Wood oils irritate the lungs.^"),
    (lambda c: c.r.get("wire"), "**Cover the wire floor.** It hurts the feet.^"))
add("RTH03", "hygiene", "Skin and mites", "Always", ["RT05", "RT22"],
    "Scabs and strong itching on the shoulders, neck and face often mean mites. A vet can treat them. Round, bald patches can be ringworm, which spreads to people.^")
add("RTH04", "hygiene", "Tail and nails", "Always", ["RT05", "RT11", "RT22"],
    "Look at the tail and feet every week. A tight ring or swelling on the tail means see a vet today.^",
    (lambda c: c.r.get("nails"), "{name}'s nails look overgrown. Ask your vet to trim them.^"))
add("RTH05", "hygiene", "Teeth, eyes, ears and nose", "Always", ["RT01", "RT22"],
    "The front teeth grow for life. Drooling or dropping food means see a vet today. A head tilt is most often an inner ear infection, and needs a vet today too.^")
