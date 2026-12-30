"""Ferret advice rules. Ids: FRM medical, FRN nutritional, FRA activity, FRB behavioral, FRH hygiene. FR22 = Spencera proposal, no outside source. All DRAFT.

Titles, conditions and sources: Clinical Review Small Mammals 2 v1.0, section 11. A line is text, or (test, text) when it shows only for some answers.
A line that ends in ^ holds our own wording or number, for the vet to check.
"""
from ..exotic import pocket, small
from ..exotic.pocket import due
from .mapping import LATE

FILL = {"rabies": lambda c: c.a["vac_rabies"].lower() if c.a.get("vac_rabies") != "Never given" else "not on record", "distemper": lambda c: c.a["vac_distemper"].lower() if c.a.get("vac_distemper") != "Never given" else "not on record",
        "hours": lambda c: f"{c.r['out_hours']:g}", "teethword": lambda c: c.a["teeth"].lower(),
        "dogfood": lambda c: "Dog food doesn't have enough meat protein for a ferret." if "Dog food" in c.ate else "Bring in a dry ferret food over several days."}
RULES, add = pocket.rules(FILL)


# ---------------- medical ----------------
add("FRM01", "medical", "Vaccines", "Always", ["FR02", "FR07", "FR14"],
    "**Rabies:** first dose at 16 weeks or older, then every year. **Distemper:** a series when young, then every year. Distemper kills ferrets and has no treatment.",
    "**Never both on the same day.** Stay at the clinic for 30 minutes after a vaccine. Some ferrets have a bad reaction, and it can start hours later.",
    (lambda c: c.a.get("vac_rabies") in LATE, "{name}'s **rabies vaccine** is {rabies}. Book it soon."),
    (lambda c: c.a.get("vac_distemper") in LATE, "{name}'s **distemper vaccine** is {distemper}. Ask your vet which dates to use, on a separate day from rabies."),
    (lambda c: "Vaccine reaction" in (c.a.get("allergies") or []), "**A vaccine reaction is on file.** Tell the vet before any vaccine."))
add("FRM02", "medical", "Check-ups", "Always", ["FR12", "FR13", "FR17", "FR20", "FR22"],
    "**A yearly check-up**, with teeth and a droppings test. **From 3 years of age, every 6 months**, with blood sugar tested once a year.^",
    "A new ferret should see a vet within about a week of coming home.",
    (lambda c: due(c) and c.a["last_vet_visit"].startswith("Never"), "There's no check-up on record for {name}, so book one now."),
    (lambda c: due(c) and not c.a["last_vet_visit"].startswith("Never"), "{name}'s last check-up was over a year ago, so book one now."))
add("FRM03", "medical", "Low blood sugar", "Always; stronger wording from 3 years", ["FR06", "FR15", "FR16", "FR22"],
    "**Low blood sugar (insulinoma)** is very common in ferrets over 3 years. Early signs are easy to miss: staring into space, weak back legs, drooling and pawing at the mouth.",
    "**Collapse, a seizure or dragging the back legs is an emergency.** If your ferret is awake and can swallow, offer a little honey or corn syrup on the way to the vet. Put nothing in the mouth during a seizure.^",
    "Never fast a ferret at home.^",
    (lambda c: c.months >= 36, "**{name} is at the age when this starts.** Ask for a blood sugar test at the next check-up."),
    (lambda c: "Low blood sugar (insulinoma)" in c.conds, "Low blood sugar is on file for {name}. Follow your vet's feeding and medicine plan, and never let {him} go without food.^"))
add("FRM04", "medical", "Adrenal disease", "Always", ["FR06", "FR18", "FR22"],
    "**Signs:** hair loss that starts at the tail and rump, a lot of itching, and in males trouble peeing. It can start at about 1.5 years.",
    (lambda c: not c.male, "In females the vulva can swell, even after spaying."),
    (lambda c: not c.female, "**A male that strains to pee and gets little or nothing out needs a vet now.**"),
    "See a vet soon for hair loss. It can be treated.^")
add("FRM05", "medical", "Swallowed objects", "Always", ["FR05", "FR13", "FR15", "FR22"],
    "**Rubber, foam and erasers are the usual cause**, mostly in young ferrets. Hairballs can block the gut too.",
    "**A sudden stop in eating or pooping, belly pain or great tiredness means a vet now.** Surgery may be needed within hours. Ferrets with a blockage rarely vomit, so don't wait for it.",
    (lambda c: c.r.get("chews_rubber"), "**{name} chews or swallows rubber, foam or fabric.** Put these out of reach today, and check toys every week.^"))
add("FRM06", "medical", "Heartworm prevention", "Always", ["FR07", "FR16", "FR18"],
    "Mosquitoes spread heartworm, and **even one worm can kill a ferret**. Indoor ferrets can get it too, so prevention runs all year.",
    (lambda c: c.r.get("heartworm"), "{name} doesn't have year-round prevention. Ask your vet about it at the next checkup."))
add("FRM07", "medical", "Lumps and tumors", "Always", ["FR08", "FR22"],
    "Most ferrets get a lump or tumor at some time in life. Raised, scabby skin lumps are common after 3 years, and firm lumps can grow on the tail.",
    "Have any lump checked, and measure it until the visit.^")
add("FRM08", "medical", "Spay, heat and anemia", "Female not spayed", ["FR09", "FR17", "FR18", "FR22"],
    "**An unspayed female stays in heat until she is bred, and long heats can cause deadly anemia.** Ask your vet about spaying.",
    "**Signs of heat:** a swollen vulva. **See a vet today** if it lasts 2 weeks or more, and go now if her gums are pale.^",
    (lambda c: c.a.get("in_heat") == "Yes, under 2 weeks", "{name} is in heat now. Write down the day it began, and call your vet this week to plan.^"),
    show=lambda c: c.female and not c.is_fixed)
add("FRM09", "medical", "Pregnancy and kits", "Pregnant or nursing", ["FR13", "FR15", "FR22"],
    "Pregnancy lasts **41-43 days**, usually with 5-10 kits, and kits are weaned at 6-8 weeks.",
    (lambda c: c.expecting == "pregnant", "Plan the birth with your vet now. **Past 43 days, see a vet today.** Straining, bleeding or weakness means go now.^"),
    (lambda c: c.expecting == "nursing", "Keep food and water next to the nest, and keep the room quiet. Call your vet the same day if she stops eating, or a teat is swollen, hot or sore.^"),
    show=lambda c: bool(c.expecting))
add("FRM10", "medical", "Medicines that can harm", "Always", ["FR15"],
    "**Never give human medicine.** Acetaminophen (Tylenol) is poisonous to ferrets, and bismuth stomach medicine isn't recommended.")
add("FRM11", "medical", "Keep your family safe", "Always", ["FR05", "FR07", "FR12", "FR22"],
    "**Don't handle your ferret while you have the flu.** Ferrets catch it from people, and can pass it back.",
    "CDC doesn't recommend ferrets in homes with children under 5. They can also carry rabies, ringworm and Salmonella, so wash your hands after contact.",
    "**Wash any bite at once** with warm, soapy water, and see a doctor. If the rabies vaccine isn't up to date, call a doctor right away.",
    (lambda c: bool(small.real(c.a, "household")), "**You told us someone at home needs extra care around animals.** Let a healthy adult do the cleaning.^"),
    "**The law:** ferrets aren't legal as pets in California and Hawaii, or in some cities such as New York City. Check your local rules.^")
add("FRM12", "medical", "Conditions and medicines on file", "Any entered", ["FR21", "FR22"],
    lambda c: small.on_file(c))
add("FRM13", "medical", "Older ferrets", "3 years or older", ["FR11", "FR13", "FR16", "FR22"],
    "Heart disease mostly appears after 4 years: tiredness, harder breathing, a cough or a swollen belly. Slowing down can be heart disease, sore joints or low blood sugar, so **don't put it down to age**.",
    (lambda c: c.senior, "Make life easier for {name}: a low bed, a low-sided litter box, and food and water close by.^"),
    show=lambda c: c.months >= 36)

# ---------------- nutritional ----------------
add("FRN01", "nutritional", "Main food", "Always", ["FR03", "FR10", "FR14", "FR22"],
    "**Dry, meat-based ferret food, always available.** Look for 35-40% protein and 15-20% fat, with meat first on the label.^",
    (lambda c: "food" in c.s["targets"], "**For {name}:** about half a cup of dry food a day. Weight decides changes."),
    (lambda c: "food" not in c.s["targets"] and bool(c.expecting), "She needs more food now, so keep the bowl full."),
    (lambda c: "food" not in c.s["targets"] and not c.expecting and c.months < 12, "{name} is still growing, so don't limit the food."),
    (lambda c: c.r.get("set_meals"), "{name} gets set meals. Ferrets need to eat many small meals, so leave dry food out all day.^"),
    (lambda c: c.r.get("no_dry"), "**Change this first:** {name} has no complete dry food. {dogfood}^"))
add("FRN02", "nutritional", "Treats, and foods to never give", "Always", ["FR03", "FR14", "FR22"],
    "**Treats: at most 5% of the calories.** A small piece of cooked meat or egg is best.",
    "**No fruit, sweets, dairy or grains.** Sugar is linked to insulinoma.",
    "**No raw meat or whole prey**, because of Salmonella and E. coli.",
    (lambda c: c.r.get("sweets"), "**{name} gets fruit, sweets or dairy. Stop these now.**"),
    (lambda c: c.r.get("raw"), "{name} gets raw meat or whole prey. Swap it for cooked meat or a complete dry food.^"),
    (lambda c: c.r.get("treats"), "{name} gets treats every day. Cut back to a few times a week.^"))
add("FRN03", "nutritional", "Changing food", "Not on a complete dry food", ["FR03", "FR22"],
    "Change food slowly, over several days. Mix a little ferret food into the old food, and add more each day. Check that {name} is really eating it.^",
    show=lambda c: c.r.get("no_dry"))
add("FRN04", "nutritional", "Weight-loss plan", "Overweight or obese", ["FR22"],
    "{name} is carrying too much weight. Give fewer treats and more play. **Never cut meals without a vet**: ferrets need to eat often.^",
    "Weigh {him} every week, and ask your vet for a target weight.^",
    show=lambda c: c.heavy)
add("FRN05", "nutritional", "Thin ferret", "Thin or very thin", ["FR01", "FR22"],
    "{name} is thin. **Have a vet check first**, because weight loss can point to low blood sugar, a blockage or infection. Keep the usual food out all day until then.^",
    show=lambda c: (c.r.get("bcs") or 5) <= 3)
add("FRN06", "nutritional", "Water", "Always", ["FR03", "FR22"],
    "Fresh water all day. Clean the bottle or bowl every day.^",
    (lambda c: c.r.get("water"), "{name}'s water sometimes runs out. Add a second bottle.^"))

# ---------------- activity ----------------
add("FRA01", "activity", "Time out of the cage", "Always, unless on rest or pregnant", ["FR03", "FR17", "FR22"],
    "**At least 2 hours a day out of the cage**, watched, in a ferret-proof room. More is better: 2-4 hours.^",
    (lambda c: c.r.get("out_hours") is not None and c.r["out_hours"] >= 2, "{name} gets **{hours} hours** a day. That's enough."),
    (lambda c: c.r.get("out_hours") is not None and c.r["out_hours"] < 2, "{name} gets **{hours} hours** a day. Add a morning and an evening session.^"),
    show=lambda c: not c.expecting and not c.rest)
add("FRA02", "activity", "Cage size", "Always", ["FR03"],
    "A wire cage at least **3 feet wide, 3 feet deep and 2 feet high**, with a solid or padded floor.",
    (lambda c: c.r.get("small_cage"), "**{name}'s cage is smaller than that.** Move to a bigger one."),
    (lambda c: "cage" in c.r and not c.r.get("small_cage"), "{name}'s cage is big enough."))
add("FRA03", "activity", "Rest plan", "On vet-ordered rest", ["FR22"],
    "{name} is on **vet-ordered rest**. Follow your vet's plan, not the general advice in this report. Use one level, with food, water and the litter box close by.^",
    show=lambda c: c.rest)
add("FRA04", "activity", "Heat", "Always", ["FR10", "FR17", "FR18", "FR22"],
    "**Ferrets can't sweat, so heat is dangerous.** Keep the room at 65-75°F and out of direct sun. Above 80°F there is a risk of heatstroke.",
    "**Heatstroke** (open-mouth breathing, limp, very hot): cool the feet with cool, wet towels or a fan, stop if your ferret shivers, and go to a vet now.",
    (lambda c: c.a.get("room_temp") == "Gets hotter", "**{name}'s room gets too warm.** Use air conditioning or a fan, or move the cage to a cooler room.^"))

# ---------------- behavioral ----------------
add("FRB01", "behavioral", "Ferret-proofing", "Always", ["FR05"],
    "Seal every hole larger than 1 inch. Put away rubber, foam, erasers and rubber bands.",
    "Recliners, box springs, appliances, air ducts and open water are dangers. Check them before each play session.",
    (lambda c: c.r.get("not_proofed"), "**{name}'s play area isn't fully ferret-proof.** Fix this before the next play session."))
add("FRB02", "behavioral", "Company", "Always", ["FR07", "FR10", "FR14", "FR22"],
    "Most ferrets are happier with another ferret, but not all. Keep a new ferret apart for at least **2 weeks** first, so illness doesn't spread.^",
    (lambda c: c.r.get("fights"), "**{name} fights.** Separate them today, and see a vet the same day for any bite. Ask your vet before you try again.^"),
    (lambda c: c.r.get("alone"), "{name} lives alone. That can work well with more play and company from you.^"))
add("FRB03", "behavioral", "Biting", "Always", ["FR05", "FR22"],
    "Nipping is normal in play. Stop the game and use a short time-out. Never hit a ferret.^",
    (lambda c: c.r.get("bites"), "{name} bites hard. New biting can mean pain, so have a vet check {him} if it's new.^"))
add("FRB04", "behavioral", "Sleep and shivering", "Always", ["FR03"],
    "Ferrets sleep **up to 18 hours a day**, very deeply, and shivering for a moment on waking is normal.",
    "**Cold, limp, pale gums or can't be woken is not normal.** Go to a vet now.")
add("FRB05", "behavioral", "Tunnels, hammocks and toys", "Always", ["FR03", "FR17", "FR22"],
    "Give a hammock or sleep sack, tunnels, towels and paper bags. Swap them often.^",
    (lambda c: c.r.get("no_hide"), "{name} has no sleeping place to hide in. Add a hammock or a covered bed today.^"))

# ---------------- hygiene ----------------
add("FRH01", "hygiene", "Litter box", "Always", ["FR03", "FR07"],
    "Paper or pelleted litter only. **No clumping, clay or wood chips.** Clean the box every day.",
    (lambda c: c.r.get("bad_litter"), "**Change {name}'s litter** to paper or pellets."),
    (lambda c: c.r.get("litter_late"), "{name}'s litter box needs cleaning every day."))
add("FRH02", "hygiene", "Bedding and floor", "Always", ["FR02", "FR03", "FR22"],
    "Wash bedding every week. Use a solid or padded floor. No cedar.",
    (lambda c: c.r.get("wire"), "**Cover the wire floor today.** Bare wire hurts the feet.^"),
    (lambda c: c.r.get("wash_late"), "{name}'s bedding needs washing more often."))
add("FRH03", "hygiene", "Nails", "Always", ["FR02", "FR22"],
    "Trim the nails every 1-2 weeks. Ask your vet to show you how.^",
    (lambda c: c.r.get("nails"), "{name}'s nails are due now."))
add("FRH04", "hygiene", "Ears", "Always", ["FR02", "FR07", "FR22"],
    "Look inside the ears every week for mites, and clean the outer ear monthly as your vet advises. A little brown wax is normal.^",
    (lambda c: c.r.get("ears"), "**{name}'s ears are dark or smelly.** Book a vet visit, because ear mites are the most common parasite in ferrets."))
add("FRH05", "hygiene", "Coat and hairballs", "Always", ["FR02"],
    "Brush during the spring and fall shed. Swallowed hair can block the gut.")
add("FRH06", "hygiene", "Teeth", "Always", ["FR02", "FR16", "FR22"],
    "A broken canine tooth is the most common tooth problem. Brush with **pet toothpaste, never human**.",
    (lambda c: c.a.get("teeth") in ("Broken teeth", "Bad breath"), "You told us about {teethword}, so ask for a tooth check.^"))
