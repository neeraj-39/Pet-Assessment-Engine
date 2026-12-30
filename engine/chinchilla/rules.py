"""Chinchilla advice rules. Ids: CHM medical, CHN nutritional, CHA activity, CHB behavioral, CHH hygiene. CH15 = Spencera proposal, no outside source. All DRAFT.

Titles, conditions and sources: Clinical Review Small Mammals 2 v1.0, section 11. A line is text, or (test, text) when it shows only for some answers.
A line that ends in ^ holds our own wording or number, for the vet to check.
"""
from ..exotic import pocket, small
from ..exotic.pocket import due

FILL = {"minutes": lambda c: f"{c.r['out_minutes']:g}", "pellets": lambda c: c.s["targets"]["pellets"], "expecting": lambda c: c.expecting_text}
RULES, add = pocket.rules(FILL)


# ---------------- medical ----------------
add("CHM01", "medical", "Check-ups, and no vaccines", "Always", ["CH07", "CH09", "CH12"],
    "Chinchillas need **no vaccines**. Book a **yearly check-up** with a tooth check and a droppings test each time.",
    (lambda c: c.senior, "At this age, go **twice a year**."),
    (lambda c: due(c) and c.a["last_vet_visit"].startswith("Never"), "There's no check-up on record for {name}, so book one now."),
    (lambda c: due(c) and not c.a["last_vet_visit"].startswith("Never"), "{name}'s last check-up was over a year ago, so book one now."))
add("CHM02", "medical", "Weigh every week", "Always", ["CH14", "CH15"],
    "Weigh your chinchilla **once a week** on a kitchen scale. **A drop of about 10% means a vet visit.** The thick fur hides weight loss.^",
    (lambda c: c.r.get("weighing"), "{name} is rarely weighed. Link it to cage-cleaning day.^"))
add("CHM03", "medical", "Not eating: act now", "Always", ["CH07", "CH08", "CH14", "CH15"],
    "**A chinchilla that stops eating needs a vet now.** The gut slows down, and that can kill. No droppings, or far fewer than usual, is just as urgent.^",
    "**Eating less, or smaller droppings, means see a vet today.** Don't force food unless a vet tells you to.^",
    (lambda c: "Gut slowdown (stasis)" in c.conds or "Gut slowdown (stasis)" in (c.a.get("past_conditions") or []), "{name} has had a slow gut before, so check the droppings twice a day.^"))
add("CHM04", "medical", "Heatstroke", "Always", ["CH01", "CH06", "CH08"],
    "**Heat above 80°F can kill, and damp air makes it worse.** Signs: panting, hot red ears, lying still.",
    "**Add the temperature in °F to the humidity. A total above 150 is dangerous.** For example, 80°F and 75% humidity makes 155.",
    "**What to do:** move to a cool place, sponge with tepid (not cold) water, use a fan, and go to a vet now.")
add("CHM05", "medical", "Teeth", "Always", ["CH01", "CH06", "CH08", "CH15"],
    "The teeth grow for life, and **hay wears them down**. About a third of chinchillas that look healthy have tooth trouble.",
    "**Drooling, a wet chin, pawing at the mouth or dropping food means see a vet today.** Weight loss and watery eyes can be tooth trouble too.^",
    (lambda c: "Dental disease" in c.conds, "Dental disease is on file for {name}. Ask your vet how often to check the back teeth.^"))
add("CHM06", "medical", "Hair rings", "Males, or sex not known", ["CH06", "CH09", "CH15"],
    "Fur can wrap in a ring around the penis. It hurts, and can stop him peeing. **Check every 3 months**, and ask your vet to show you how.^",
    "**If he can't pee, or the penis is swollen, go to a vet now.** Don't pull the hair off yourself.^",
    (lambda c: c.r.get("ring_late"), "{name} hasn't been checked in the last 3 months. Do it this week, or book a visit.^"),
    show=lambda c: not c.female)
add("CHM07", "medical", "Fur slip and bald patches", "Always", ["CH05", "CH08", "CH11", "CH15"],
    "**Fur slip:** a scared chinchilla can let go of a patch of fur. It's normal, and grows back over months. Never grab the fur.",
    "**Bald, flaky or crusty patches** can be ringworm, which spreads to people, so book a vet visit soon.^")
add("CHM08", "medical", "Medicines that can harm", "Always", ["CH01", "CH11"],
    "**Some common antibiotics can kill chinchillas:** penicillins such as amoxicillin and ampicillin, clindamycin, lincomycin, cephalosporins and erythromycin. Never use leftover medicine.")
add("CHM09", "medical", "Pregnancy and kits", "Pregnant or nursing", ["CH05", "CH06", "CH11", "CH15"],
    "Pregnancy lasts about **111 days** (105-118), usually with 2 kits. They are born with fur and open eyes, and are weaned at 4-8 weeks.",
    (lambda c: c.expecting == "pregnant", "Handle her only when you must. **Past 118 days, see a vet today.** Eating less or weakness while pregnant means go now.^"),
    (lambda c: c.expecting == "nursing", "Take out the dust bath for a week after the birth. Call your vet the same day if she eats less.^"),
    show=lambda c: bool(c.expecting))
add("CHM10", "medical", "Keep your family safe", "Always", ["CH01", "CH08", "CH13", "CH15"],
    lambda c: small.family(c, rodent=True),
    "Ringworm from a chinchilla can spread to people. See a doctor about any round, itchy rash.^")
add("CHM11", "medical", "Older chinchillas", "9 years or older", ["CH12", "CH15"],
    "Tooth trouble and weight loss matter more with age. Make life easier for {name}: lower shelves, soft resting places, and hay and water close by.^",
    show=lambda c: c.senior)
add("CHM12", "medical", "Conditions and medicines on file", "Any entered", ["CH14", "CH15"],
    lambda c: small.on_file(c))

# ---------------- nutritional ----------------
add("CHN01", "nutritional", "Hay first", "Always", ["CH01", "CH03", "CH07", "CH15"],
    "**Unlimited grass hay**, such as timothy, orchard or meadow. It wears down the teeth and keeps the gut moving.",
    (lambda c: c.r.get("hay_none"), "**Change this first: {name} gets little or no hay.** Fill the rack today, and keep it full."),
    (lambda c: c.r.get("hay_short"), "{name}'s hay runs out. Keep the rack full day and night."),
    (lambda c: c.r.get("alfalfa"), "{name} gets alfalfa hay, which is only for chinchillas under 6 months or nursing mothers. Change to grass hay over a week or two.^"),
    (lambda c: c.expecting == "nursing", "Alfalfa hay is fine while she is nursing."))
add("CHN02", "nutritional", "Pellets", "Always", ["CH03", "CH07", "CH10", "CH15"],
    "Plain chinchilla pellets, with no seeds, nuts or dried fruit.",
    (lambda c: "pellets" in c.s["targets"], "**For {name}:** {pellets} a day."),
    (lambda c: "pellets" not in c.s["targets"] and bool(c.expecting), "We show no limit while she is {expecting}. Ask your vet how much to give.^"),
    (lambda c: c.r.get("pellets_many") and not c.expecting, "{name} gets too many pellets, so {he} may eat less hay. Cut back over a week or two.^"),
    (lambda c: c.r.get("pellet_mix"), "**Change to plain pellets.** Seeds, nuts and dried fruit aren't safe for a chinchilla's gut.^"))
add("CHN03", "nutritional", "Greens and treats", "Always", ["CH03", "CH07", "CH15"],
    "A small handful of dark green lettuce a day. Add new foods slowly. **All treats together: at most 1 teaspoon a day.**^",
    (lambda c: c.r.get("treats"), "{name} gets sugary treats every day. Stop them, and offer a safe twig instead.^"))
add("CHN04", "nutritional", "Foods to never give", "Always", ["CH03", "CH07"],
    "**Never give** raisins, dried fruit, nuts, seeds, grains, bread, cereal or yogurt drops.",
    "Skip kale, parsley and dandelion greens. They're high in calcium, which can lead to bladder stones.")
add("CHN05", "nutritional", "Weight-loss plan", "Overweight or obese", ["CH11", "CH15"],
    "{name} is carrying too much weight. Give fewer pellets and no treats, but **never less hay. Never fast a chinchilla.** More room to jump helps.^",
    show=lambda c: c.heavy)
add("CHN06", "nutritional", "Thin chinchilla", "Thin or very thin", ["CH01", "CH15"],
    "{name} is thin. **Tooth trouble is a common cause, so see a vet** before you change the food. Keep hay and the usual pellets there until then.^",
    show=lambda c: (c.r.get("bcs") or 5) <= 3)
add("CHN07", "nutritional", "Water", "Always", ["CH03", "CH07", "CH15"],
    "Fresh water always. Clean the bottle every day.",
    (lambda c: c.r.get("water"), "{name}'s water sometimes runs out. Add a second bottle.^"))

# ---------------- activity ----------------
add("CHA01", "activity", "Room to jump and climb", "Always, unless on rest or pregnant", ["CH01", "CH02", "CH15"],
    "A **large cage with several levels**, with a solid place to rest. Add **at least 1 hour a day** out of the cage, watched, in a cool, chew-proof room.^",
    (lambda c: c.r.get("small_cage"), "**{name}'s cage is too small.** A chinchilla needs room to jump."),
    (lambda c: c.r.get("flat_cage"), "{name}'s cage has only one level. Add solid shelves.^"),
    (lambda c: c.r.get("out_minutes") is not None and c.r["out_minutes"] >= 60, "{name} gets **{minutes} minutes** a day out of the cage. That's enough."),
    (lambda c: c.r.get("out_minutes") is not None and c.r["out_minutes"] < 60, "{name} gets **{minutes} minutes** a day out of the cage. Build up to an hour.^"),
    show=lambda c: not c.expecting and not c.rest)
add("CHA02", "activity", "The right wheel, and no balls", "Always", ["CH02", "CH07", "CH11", "CH15"],
    "A solid, smooth wheel, **15 inches or more**. **Never a plastic exercise ball:** it overheats.^",
    (lambda c: c.rest, "**Leave the wheel out until the rest is over.**^"),
    (lambda c: c.r.get("ball"), "**Put {name}'s ball away today.**"),
    (lambda c: c.r.get("bad_wheel"), "{name}'s wheel is wire or too small. Change it, or take it out.^"))
add("CHA03", "activity", "Rest plan", "On vet-ordered rest", ["CH15"],
    "{name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Take out the wheel, keep to one low level, and put hay and water close by.^",
    show=lambda c: c.rest)
add("CHA04", "activity", "A cool room", "Always", ["CH01", "CH06", "CH08", "CH11", "CH15"],
    "Keep the room at **55-68°F**, dry and out of the sun. **Never above 80°F.** In summer that usually means air conditioning.^",
    (lambda c: c.r.get("hot"), "**{name}'s room gets too warm. Cool it today.**"))

# ---------------- behavioral ----------------
add("CHB01", "behavioral", "Company", "Always", ["CH07", "CH10", "CH15"],
    "Chinchillas can live in pairs or groups. **Never with a rabbit**, which can carry germs that harm chinchillas.",
    (lambda c: c.r.get("alone"), "{name} lives alone. That can work, with company from you every evening.^"),
    (lambda c: c.r.get("mixed"), "**Give them separate homes today.**"))
add("CHB02", "behavioral", "When chinchillas fight", "Reported", ["CH08", "CH15"],
    "**Separate them today, and see a vet now for any bite.** Thick fur hides bite wounds.^",
    show=lambda c: c.r.get("fights"))
add("CHB03", "behavioral", "Fur chewing", "Reported", ["CH11", "CH15"],
    "Fur chewing, or the same movement for hours, can mean stress, boredom or pain. Have a vet look first. Then add space, hiding places, safe wood and quiet days.^",
    show=lambda c: c.r.get("chews_fur") or c.r.get("repeats"))
add("CHB04", "behavioral", "Hiding and safe chewing", "Always", ["CH02", "CH15"],
    "Give a hiding house or pipe, and safe wood to chew: apple, ash, birch, elm, maple or pear. **Not** cedar, cherry, citrus, plum or redwood.",
    (lambda c: c.r.get("no_hide"), "**{name} has no hiding place.** Add one today.^"),
    (lambda c: c.r.get("no_chews"), "{name} has nothing safe to chew. Add a wooden block."))
add("CHB05", "behavioral", "Handling", "Always", ["CH05", "CH09", "CH10"],
    "Hold the base of the tail with one hand and support the body with the other. **Never grab the fur or the scruff.**",
    "Chinchillas are awake at night, so keep the days quiet.")

# ---------------- hygiene ----------------
add("CHH01", "hygiene", "Dust baths", "Always", ["CH02", "CH06", "CH07", "CH10", "CH15"],
    "**Never bathe a chinchilla in water.** Use chinchilla dust **2-3 times a week, for 10-15 minutes**, then take it out.^",
    (lambda c: c.r.get("no_dust"), "{name} rarely gets a dust bath. Start this week."),
    (lambda c: c.r.get("dust_stays"), "Take the dust out after each bath. Dust left in the cage irritates the eyes.^"),
    (lambda c: c.expecting == "nursing", "**Skip dust baths for the first week after the birth.**^"))
add("CHH02", "hygiene", "Cage cleaning", "Always", ["CH01"],
    "Take out wet bedding and old food **every day**, and clean the cage **every week**.",
    (lambda c: c.r.get("spot") or c.r.get("clean_late"), "{name}'s cage needs cleaning more often."))
add("CHH03", "hygiene", "Bedding and floor", "Always", ["CH02", "CH07", "CH15"],
    "Paper bedding or kiln-dried pine. **No cedar or fresh pine.** Floor mesh holes no bigger than half an inch, and a solid place to rest.",
    (lambda c: c.r.get("bad_bedding"), "**Change {name}'s bedding** to paper."),
    (lambda c: c.r.get("wire"), "**Add a solid shelf or floor today.** Wire alone causes sore feet and broken legs.^"))
add("CHH04", "hygiene", "Feet and nails", "Always", ["CH01", "CH07", "CH15"],
    "Look at the feet every week for red or sore skin. Sore feet need a vet today.^",
    (lambda c: c.r.get("nails"), "{name}'s nails look overgrown. Ask your vet to look at them.^"))
add("CHH05", "hygiene", "Eyes, ears and nose", "Always", ["CH01", "CH10", "CH15"],
    "Watery eyes, a runny nose or sneezing means see a vet today. It can be tooth roots, too much dust or an infection.^")
