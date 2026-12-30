"""Urgency signs and findings for cage birds. Bands and page wording are shared with dogs and cats.

The signs and levels marked BD19 were decided by Dr. Anil Chougule in his options review (21 November 2026), and those marked BD31 in his review of Bird v1.1 (30 December 2026).
"""
from ..dog import urgency as dog
from ..shared import core

BANDS, EMERGENCY_HEADLINE, EMERGENCY_MESSAGE, RESUME_NOTE = dog.BANDS, dog.EMERGENCY_HEADLINE, dog.EMERGENCY_MESSAGE, dog.RESUME_NOTE
ON_THE_WAY = [
    "Call ahead and ask for a vet who treats birds. Not every emergency clinic does.",
    "Put {name} in a small carrier or box lined with a towel, keep it dark and quiet, and warm it to about 80-85°F unless {he} is overheated.",
    "Hold {name} as little as you can, and never press on the chest: birds can't breathe if it's squeezed.",
]
AIR, FLOOR, BLEED, FUME, TOXIC, HURT = ("Breathing fast, hard or noisy, with an open beak or a bobbing tail", "Very weak or wobbly, can't perch, or sitting on the cage floor", "Bleeding that won't stop, or a deep wound", "Breathed in fumes: nonstick pan, smoke, gas or spray", "Ate something poisonous, or chewed metal", "Flew into something, fell, got caught in a door, or was attacked by a cat or dog")
FIT, VENT, HEAT, EGG = "Seizure, collapse or can't be woken", "Tissue hanging out of the vent", "Overheated: open beak, wings held away from the body, or very weak", "Straining to lay an egg, or swollen belly while laying"
NODROP, BLACK, EYEOUT = "No droppings, or droppings without the usual white part", "Black, tarry droppings, or a lot of blood in them", "Eye badly hurt, or suddenly bulging out"
FLUFF, QUIET, DROP, VOMIT, EYE, NOSE, LIMP, LESS, THIRST = ("Fluffed up for a long time, or sleeping more than usual", "Unusually quiet, inactive or slow to respond", "Watery droppings, or a big change in them", "Bringing food or liquid back up again and again", "Eye red, swollen, cloudy, gunky or squinting", "Sneezing or runny nose", "Limping, or not using one leg", "Eating less", "Drinking more than usual")
FASTING, SPOT, STRAIN, WOUND, RETCH, COUGH, LOSS, WING = ("Not eating", "A little fresh blood, or red color, in the droppings", "Straining to pass droppings", "Small wound, or bleeding that has stopped", "Retching with a swollen belly", "Repeated coughing, or unusual breathing noises", "Losing weight", "Holding up a wing, or not using it")
CHOKE, FLY, BELLY, LEGS, BULGE = "Choking or gagging", "Maggots or flies on the skin", "Belly looks swollen or tight", "Dragging the legs", "Eye that has slowly started to bulge"
PLUCK, BEAK, LUMP, FEET, VOICE = "Feather loss, bald patches, plucking, or scratching a lot", "Beak overgrown, broken or hard to use", "New lump", "Red or sore feet", "Voice has changed"

SIGNS = core.Signs(
    [("fume_u1", (FUME,), "Breathed in fumes", "Go to a vet now, even if your bird looks fine. Overheated nonstick coating can kill a bird in minutes.", "Get {name} into fresh air first. Pet Poison Helpline: 1-800-213-6680 (a fee applies).", ["BD02", "BD13", "BD19", "BD31"]),
     ("air_u1", (AIR,), "Trouble breathing", "Go to a vet now. Birds hide illness, so breathing you can see is already serious.", "Keep the carrier still and upright, and don't cover the air holes.", ["BD01", "BD11", "BD19"]),
     ("floor_u1", (FLOOR,), "Very weak or can't perch", "Go to a vet now. A weak or wobbly bird, or one on the cage floor, is very ill.", "Lay {name} on a folded towel with no perch to fall from.", ["BD01", "BD11", "BD19", "BD31"]),
     ("bleed_u1", (BLEED,), "Bleeding or a deep wound", "Go to a vet now. Birds are small and can't lose much blood.", "Press cornstarch or styptic powder on a bleeding nail or beak tip. Use only gentle pressure and clean gauze elsewhere, with no styptic on skin.", ["BD08", "BD11", "BD19"]),
     ("toxic_u1", (TOXIC,), "Poison or metal", "Go to a vet now. Avocado, chocolate, lead and zinc can all kill a bird.", "Take the food, plant, toy or packaging, or a photo of it. Pet Poison Helpline: 1-800-213-6680 (a fee applies).", ["BD02", "BD04", "BD13", "BD19"]),
     ("hurt_u1", (HURT,), "Accident or animal attack", "Go to a vet now, even if your bird seems fine: injuries can be worse than they look. Germs from a cat's mouth can kill a bird within a day or two.", None, ["BD11", "BD19"]),
     ("fit_u1", (FIT,), "Seizure or collapse", "Go to a vet now.", "Pad the carrier with towels and take out perches and toys.", ["BD11", "BD19"]),
     ("vent_u1", (VENT,), "Tissue out of the vent", "Go to a vet now. The tissue dries out and dies quickly.", "Keep it moist with clean water or plain lubricating jelly. Don't push it back.", ["BD07", "BD18"]),
     ("nodrop_u1", (NODROP,), "No droppings", "Go to a vet now. A bird that stops passing droppings can be very ill.", None, ["BD19", "BD31"]),
     ("black_u1", (BLACK,), "Black or bloody droppings", "Go to a vet now. Dark or bloody droppings can mean bleeding inside.", "Take a fresh dropping on plain paper, or a photo of it.", ["BD19"]),
     ("eye_u1", (EYEOUT,), "Badly hurt or bulging eye", "Go to a vet now.", "Don't touch the eye or put anything in it.", ["BD19", "BD31"]),
     ("choke_u1", (CHOKE,), "Choking or gagging", "Go to a vet now: choking can quickly become life-threatening.", "Don't put your fingers or water in the beak.", ["BD18", "BD19", "BD31"]),
     ("flystrike_u1", (FLY,), "Maggots or flies on the skin", "Go to a vet now: maggots can badly harm a small pet within hours.", "Don't bathe {name}, use insecticides, or delay the trip to remove maggots.", ["BD18", "BD19", "BD31"]),
     ("heat_u1", (HEAT,), "Overheated", "Go to a vet now.", "Move {name} somewhere cool and mist the feet and wings with cool, not icy, water.", ["BD18", "BD19"]),
     ("egg_u1", (EGG,), "Egg may be stuck", "Go to a vet now. Small birds can die within hours when an egg is stuck.", "Never press on the belly or try to pull the egg out.", ["BD07", "BD19"])],
    [FASTING, LESS, FLUFF, QUIET, DROP, SPOT, STRAIN, WOUND, VOMIT, RETCH, BELLY, LEGS, COUGH, VOICE, EYE, BULGE, BEAK, LOSS, WING, NOSE, LIMP, THIRST, PLUCK, LUMP, FEET],
    [(AIR, ["can't breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "gasping", "open mouth breathing", "[tail bobbing]", "not breathing", "tail is bobbing"]),
     (FLOOR, ["bottom of the cage", "on the cage floor", "can't perch", "falling off the perch", "fell off the perch", "falling off his perch", "falling off her perch"]), (BLEED, ["[bleeding]", "blood on", "blood in", "blood from"]),
     (FUME, ["burnt pan", "burned pan", "nonstick pan overheated", "teflon fumes", "[fumes]"]), (TOXIC, ["[poison]", "[poisoned]", "chewed lead", "chewed metal", "swallowed metal"]), (HURT, ["cat got", "bitten by a cat", "bitten by a dog", "attacked by", "cat bite", "flew into a window", "flew into the window", "flew into a wall", "flew into the wall", "caught in the door", "caught in a door"]),
     (FIT, ["[seizure]", "[seizures]", "[collapsed]", "[unconscious]", "[unresponsive]", "won't wake up"]), (VENT, ["[prolapse]", "hanging out of the vent"]), (FASTING, ["hasn't eaten today", "not eating at all", "stopped eating", "won't eat anything"]),
     (NODROP, ["no droppings", "hasn't pooped", "not pooping", "stopped pooping"]), (CHOKE, ["is choking", "[choking]", "keeps gagging"]), (FLY, ["[maggots]", "[maggot]", "fly eggs", "flies on the skin"]), (BELLY, ["swollen belly", "belly is swollen", "tight belly", "bloated belly", "[bloated]"]), (LEGS, ["dragging his leg", "dragging her leg", "dragging its leg", "dragging his legs", "dragging her legs", "dragging its legs", "dragging the legs", "dragging both legs"]),
     (BLACK, ["black droppings", "[tarry]", "black poop"]), (HEAT, ["heat stroke", "[heatstroke]", "[overheated]"]), (EGG, ["egg bound", "[egg binding]", "egg is stuck", "can't lay"])],
    ("avocado", "guacamole", "chocolate", "alcohol", "coffee", "lead", "zinc", "rat poison", "pills", "onion", "rhubarb"),
    lambda s, a: s != EGG or a.get("sex") != "Male")


EYE_HURT, EYE_SLOW, FLUFFED = "Badly hurt or suddenly bulging", "Slowly started to bulge", "Fluffed up most of the time"


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked, typed or combined. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    f = core.Findings(SIGNS, a, BANDS)
    bc, fe, be = a.get("body_condition"), a.get("feathers") or [], a.get("behaviors") or []
    ey, ap = a.get("eyes") or [], a.get("appetite")
    laying = p.get("expecting") == "laying"
    f.emergencies()
    if EYE_HURT in ey and not f.pick(EYEOUT):
        f.add("eye_u1", "U1", "Badly hurt or bulging eye", "Go to a vet now.", ["Eyes: " + EYE_HURT.lower()], ["BD19", "BD31"])
    fluffed = f.pick(FLUFF, QUIET) + (["Feathers: fluffed up most of the time"] if FLUFFED in fe else [])
    none = f.pick(FASTING) + (["Appetite: not eating at all"] if ap == "Not eating at all" else [])
    less = f.pick(LESS) + (["Appetite: eating less"] if ap == "Eating less" else [])
    belly = f.pick(BELLY)
    if laying and fluffed + none + less + belly:
        f.add("laying_sick_u1", "U1", "Laying eggs and unwell", "Go to a vet now. A laying bird that is fluffed up, quiet or not eating, or has a swollen belly, may have an egg stuck.", fluffed + none + less + belly, ["BD07"])
    if none and p.get("small"):
        f.add("not_eating_u1", "U1", "Not eating (small bird)", "Go to a vet now: a small bird that stops eating can get very weak fast. Don't force food or water into the beak.", none, ["BD08", "BD31"])
    elif none:
        f.add("not_eating", "U2", "Not eating", "See a vet today: not eating is serious for a bird. Don't force food or water into the beak.", none, ["BD08", "BD19"])
    if fluffed:
        f.add("sick", "U2", "Fluffed up, or unusually quiet", "See a vet today. Birds hide illness, so this often means your bird has been sick for a while. Go now if it is too weak to perch.", fluffed, ["BD01", "BD11", "BD19"])
    f.table([("droppings", "U2", (DROP,), "Watery or changed droppings", "See a vet today, and bring a photo or a fresh dropping on plain paper. Birds lose strength fast. Colored food can change droppings for a day.", ["BD01", "BD19"]),
             ("blood_drop", "U2", (SPOT,), "A little blood in the droppings", "See a vet today. Go now if there is a lot of blood, the droppings are black, or your bird is weak.", ["BD19"]),
             ("strain", "U2", (STRAIN,), "Straining to pass droppings", "See a vet today. Go now if nothing comes out, or your bird is weak or breathing hard.", ["BD19"]),
             ("wound", "U2", (WOUND,), "Small wound, or bleeding that stopped", "See a vet today. Go now if it bleeds again, the wound is deep, or an animal bit your bird.", ["BD19"]),
             ("vomit", "U2", (VOMIT,), "Throwing up", "See a vet today: birds lose strength fast. Bobbing up a little food for a favorite person or toy is courtship, but messy head feathers are illness.", ["BD01", "BD19"]),
             ("retch", "U2", (RETCH,), "Retching with a swollen belly", "See a vet today.", ["BD19"]),
             ("belly", "U2", (BELLY,), "Swollen or tight belly", "See a vet today. Go now if your bird is weak, straining or breathing hard" + ("." if a.get("sex") == "Male" else ", or may be about to lay an egg."), ["BD07", "BD19", "BD31"]),
             ("legs", "U2", (LEGS,), "Dragging the legs", "See a vet today. Go now if it came on suddenly, or your bird can't perch. Until then, use a small box with a towel and no perches.", ["BD18", "BD19", "BD31"]),
             ("cough", "U2", (COUGH,), "Coughing or unusual breathing noises", "See a vet today. Go now if breathing looks hard or the tail bobs with each breath.", ["BD01", "BD19"]),
             ("voice", "U2", (VOICE,), "Changed voice", "See a vet today. Go now if the tail bobs with each breath.", ["BD18"])])
    m = f.pick(EYE) + [f"Eyes: {x.lower()}" for x in ey if x not in ("Normal", EYE_HURT, EYE_SLOW)]
    if m:
        f.add("eye", "U2", "Sore eye", "See a vet today.", m, ["BD11", "BD19"])
    m = f.pick(BULGE) + (["Eyes: " + EYE_SLOW.lower()] if EYE_SLOW in ey else [])
    if m:
        f.add("bulge", "U2", "Slowly bulging eye", "See a vet today: a bulging eye needs checking quickly. Go now if it is sudden or follows an injury.", m, ["BD19", "BD31"])
    m = f.pick(BEAK) + (["Beak: overgrown, flaky or crooked"] if (a.get("beak") or "").startswith("Over") else [])
    if m:
        f.add("beak", "U2", "Beak overgrown, broken or hard to use", "See a vet today. Healthy beaks wear down by themselves, so this can be a sign of illness. Don't trim it at home.", m, ["BD06", "BD19", "BD31"])
    f.table([("wing", "U2", (WING,), "Holding up a wing, or not using it", "See a vet today. Keep your bird in a small box without high perches.", ["BD11"])])
    if less:
        f.add("eating_less", "U2", "Eating less", "See a vet today.", less, ["BD01", "BD08", "BD19"])
    m = f.pick(LOSS) + (["Weight: " + a["weight_change"].lower()] if a.get("weight_change") == "Down by about 10% or more" else [])
    if m:
        f.add("weight_drop", "U2", "Losing weight", "See a vet today. Birds hide illness, so weight loss often means they are already unwell. A loss of about 10% is serious.", m, ["BD11", "BD19", "BD31"])
    if bc == "Very thin":
        f.add("very_thin", "U2", "Very thin", "See a vet today.", ["Breastbone: very thin"], ["BD01", "BD11"])
    elif bc == "Thin":
        f.add("thin", "U3", "Thin", "Book a vet visit soon, and weigh your bird every day until then.", ["Breastbone: thin"], ["BD11"])
    m = f.pick(PLUCK) + (["Behavior: plucks or chews feathers"] if "Plucks or chews feathers" in be else []) + [f"Feathers: {x.lower()}" for x in fe if x in ("Plucked or chewed", "Bald patches", "Stress lines or odd colors")]
    if m:
        f.add("feathers", "U3", "Feather loss, plucking or scratching", "Book a vet visit soon. Illness, diet and stress can all cause this, and illness must be ruled out first.", list(dict.fromkeys(m)), ["BD12", "BD16", "BD19"])
    worse = "Book a vet visit soon. See a vet today if it gets worse, or your bird stops eating or drinking."
    f.table([("nose", "U3", (NOSE,), "Sneezing or runny nose", worse, ["BD19"]), ("limp", "U3", (LIMP,), "Limping, or not using one leg", worse + " Keep your bird in a small box without high perches until then.", ["BD11", "BD19"]),
             ("thirst", "U3", (THIRST,), "Drinking more", worse, ["BD01", "BD19", "BD31"])])
    m = f.pick(LUMP) + (["Feathers and feet: new lump"] if "New lump" in fe else [])
    if m:
        f.add("lump", "U3", "New lump", worse, m, ["BD19"])
    m = f.pick(FEET) + (["Feathers and feet: sore feet"] if "Sore feet" in fe else [])
    if m:
        f.add("feet", "U3", "Sore feet", "Book a vet visit soon, and change to softer perches of different widths today.", m, ["BD08", "BD18"])
    if a.get("pellet_share") == "Little or none" and bc not in ("Very thin", "Thin") and p["group"] not in ("Finch or canary", "Dove or pigeon"):
        f.add("seed_diet", "U3", "Mostly seed diet", "Book a vet visit soon to plan a safe, slow change to pellets. Never switch overnight.", ["Pellets: little or none"], ["BD03", "BD04", "BD10", "BD24"])
    if laying:
        f.add("laying", "U3", "Laying eggs", "Book a vet visit soon if this is the second clutch in a year or more than about 6 eggs. Repeated laying drains calcium.", ["Laying: " + a["breeding_status"].lower()], ["BD03", "BD07", "BD31"])
    if a.get("new_bird") == "Yes, sharing a room":
        f.add("new_bird", "U3", "New bird sharing the room", "Move the new bird to its own room for 30 days, and book it a vet visit soon.", ["New bird: sharing a room"], ["BD14", "BD05"])
    if bc in ("Overweight", "Obese") and not p.get("expecting"):
        f.add("overweight", "U4", "Overweight", "Mention at the next checkup and ask for a target weight in grams.", ["Breastbone: " + bc.lower()], ["BD03", "BD28"])
    if core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12:
        f.add("exam", "U4", "Check-up overdue", "Book a yearly check-up with a vet who treats birds.", ["Last check-up: " + a["last_vet_visit"].lower()], ["BD10", "BD15"])
    if a.get("nonstick") in ("Yes", "Not sure"):
        f.add("nonstick", "U5", "Nonstick items at home", "Tip: replace nonstick (PTFE) pans, liners and heaters with stainless steel, cast iron or ceramic marked PTFE-free. If one ever overheats, smokes or burns, go to a vet now, even if your bird looks fine.", ["Nonstick at home: " + a["nonstick"].lower()], ["BD02", "BD13", "BD31"])
    if a.get("cage_place") == "Kitchen or next to it":
        f.add("kitchen", "U4", "Cage near the kitchen", "Move the cage to a family room, away from cooking fumes, smoke and hot pans. Mention it at the next checkup.", ["Cage: kitchen or next to it"], ["BD05", "BD08", "BD31"])
    return f.done()


def gaps(a):
    return core.common_gaps(a, [("body_condition", "Breastbone check (needed for the nutrition score)"), ("weight_value", "Weight in grams"), ("last_vet_visit", "Date of the last check-up"), ("nonstick", "Nonstick pans or heaters at home"), ("sleep_hours", "Hours of sleep"),
                                ("company", "Company (needed for the behavior score)"), ("liner", "How often the liner is changed (needed for the hygiene score)")])
