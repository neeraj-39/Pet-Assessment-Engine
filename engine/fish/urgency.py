"""Urgency signs and findings for pet fish. DRAFT until a vet signs it off.
Bands are shared with the other animals. U1 wording is different: help starts at the tank, because moving a fish can harm it and the water is often the cause."""
from ..dog import urgency as dog
from ..shared import core

BANDS = dict(dog.BANDS, U1="Act now, and call a fish vet")
EMERGENCY_HEADLINE = "{name} needs help now"
EMERGENCY_MESSAGE = "Based on your answers, this may be life-threatening. Fix the water first, using the steps below, and call a vet who treats fish right away. Don't wait to see if it improves."
RESUME_NOTE = dog.RESUME_NOTE
TIPS_TITLE = "What to do now"
ON_THE_WAY = [
    "Test the water now if you have a kit: ammonia, nitrite, pH and temperature. Write the numbers down for the vet.",
    "Don't add medicines, and don't change all the water at once.",
    "Find a vet who treats fish at fishvets.org. If none is close, ask for a phone or video visit, or ask your own vet to call one.",
]
EXTRA_TIPS = {"ammonia_u1": "Change about half of the water with treated water at the same temperature, then test again. If the pH is under 6, don't change water until a vet or fish expert has helped you: it can make the ammonia more toxic."}
GASP, DYING, SPIN = "Gasping at the surface, or breathing very fast", "Several fish sick or dying at the same time", "Spinning, twitching, or lying on its side without reacting"
CHEM, POWER, WOUND = "Untreated tap water, soap, spray, cleaner or too much medicine got in the tank", "Heater, filter or air pump failed and the fish are in trouble", "Jumped out, or has a deep or bleeding wound"
PINE, SPOTS, VELVET, COTTON, SORES, GILLS, FLOAT, EYE, SWELL, BOTTOM, NOFOOD = (
    "Scales sticking out like a pinecone", "White spots, like grains of salt", "Gold or yellow dust, or a velvety film", "Fuzzy, slimy or cotton-like patches", "Open sores, red streaks, or fins rotting away",
    "Gills look brown, very pale or patchy", "Floating, sinking, or swimming upside down", "Bulging, cloudy or bloody eye", "Swollen belly", "Lying on the bottom, hiding, or fins held tight to the body", "Not eating for more than a day")
RUB, COLOR, LUMP, THIN, STRINGY = "Rubbing or scratching on things", "Losing color, or getting darker", "New lump or wart-like growth", "Getting thin, or a sunken belly", "White, stringy droppings"

SIGNS = core.Signs(
    [("air_u1", (GASP,), "Gasping or very fast breathing", "Act now. The fish may not be getting enough oxygen, or the water may be poisoning it. A quick gulp of air now and then is normal for bettas, gouramis and corydoras.", "Add air now: switch on an air pump, or point the filter outlet at the surface so it ripples. Check the temperature, because warm water holds less oxygen.", ["FS05", "FS02", "FS13"]),
     ("dying_u1", (DYING,), "Several fish sick or dying", "Act now. When several fish get sick together, the water is the first suspect.", "Take out any dead fish, add air, and change about a quarter of the water with treated water at the same temperature. If the pH is under 6, don't change water until a vet or fish expert has helped you.", ["FS05", "FS03", "FS26"]),
     ("toxic_u1", (CHEM,), "Something harmful in the water", "Act now. Chlorine, soap and chemicals can kill fish fast.", "Untreated tap water: add water conditioner for the whole tank now. Soap, spray or cleaner: move the fish to clean, treated water at the same temperature if you can. Keep the product label.", ["FS05", "FS02", "FS26"]),
     ("spin_u1", (SPIN,), "Spinning, twitching or not reacting", "Act now. High ammonia can cause this.", "Add air, keep the light low, and test for ammonia first.", ["FS05"]),
     ("power_u1", (POWER,), "Equipment failure", "Act now. Without heat, flow or air, a tank can turn deadly quickly.", "Stir the surface or use a battery air pump. Bring the temperature back slowly, a few degrees at a time. Unplug any broken equipment before you put a hand in the water.", ["FS05", "FS26"]),
     ("wound_u1", (WOUND,), "Jumped out or badly hurt", "Act now.", "Wet your hands or use a wet net, and put the fish back in clean, treated tank water. Keep other fish away from it.", ["FS26"])],
    [PINE, SPOTS, VELVET, COTTON, SORES, GILLS, FLOAT, EYE, SWELL, BOTTOM, NOFOOD, RUB, COLOR, LUMP, THIN, STRINGY],
    [(GASP, ["[gasping]", "gulping at the surface", "gulping air", "can't breathe", "breathing very fast", "breathing fast"]), (DYING, ["fish are dying", "all dying", "several died", "keep dying", "fish are dead", "everything is dying"]),
     (SPIN, ["[spinning]", "[twitching]", "[convulsing]", "[seizure]", "lying on its side", "lying on his side", "lying on her side", "not moving"]),
     (CHEM, ["[chlorine]", "[bleach]", "soap in the tank", "bug spray", "[overdosed]", "[poisoned]", "forgot the conditioner", "forgot the water conditioner"]),
     (POWER, ["heater broke", "heater failed", "heater stuck", "power went out", "power is out", "pump stopped", "filter stopped", "filter broke"]), (WOUND, ["jumped out", "on the floor", "[bleeding]"])],
    (), lambda s, a: True)


def emergency_selected(a):
    """True when the answers so far hold an emergency sign, ticked, typed or combined. Stops the questions at once."""
    from . import mapping
    return any(f["band"] == "U1" for f in findings(a, mapping.profile(a)))


def findings(a, p):
    from . import mapping
    f, w = core.Findings(SIGNS, a, BANDS), mapping.water_problems(a, p)
    lo, hi = p["temp"]
    f.emergencies()
    if w["ammonia_high"]:
        f.add("ammonia_u1", "U1", "Dangerous ammonia level", "Act now. Ammonia at 2 mg/L or more can kill fish.", ["Ammonia: 2 or more"], ["FS03", "FS05"])
    if a.get("deaths") == "Two or more" and not f.pick(DYING):
        f.add("deaths", "U2", "Two or more deaths in a month", "See a vet today, and test the water. Something in the tank is wrong.", ["Fish that died in the last 30 days: two or more"], ["FS05", "FS26"])
    f.table([("pinecone", "U2", (PINE,), "Pinecone scales (dropsy)", "See a vet today. This is a sign of serious illness inside, and it can get worse quickly.", ["FS20", "FS03"]),
             ("ich", "U2", (SPOTS,), "White spots (ich)", "See a vet today. Ich spreads fast and needs full treatment of the whole tank.", ["FS07", "FS03"]),
             ("velvet", "U2", (VELVET,), "Gold dust or velvety film (velvet)", "See a vet today. Many fish die of this without treatment.", ["FS03", "FS07"]),
             ("cotton", "U2", (COTTON,), "Fuzzy or slimy patches", "See a vet today. Early treatment works best.", ["FS03", "FS01"]),
             ("sores", "U2", (SORES,), "Sores, red streaks or rotting fins", "See a vet today, and wear gloves in the tank. Some germs behind sores can infect people.", ["FS01", "FS08", "FS18"]),
             ("gills", "U2", (GILLS,), "Gill color changed", "See a vet today, and test for nitrite now. Brown gills can mean nitrite poisoning. White, patchy gills in koi can mean a deadly virus.", ["FS05", "FS03"]),
             ("float", "U2", (FLOAT,), "Trouble staying level", "See a vet today. Test the water first: poor water is a common cause. Don't tie on floats or weights.", ["FS21"]),
             ("eye", "U2", (EYE,), "Eye problem", "See a vet today.", ["FS03", "FS05"]),
             ("swell", "U2", (SWELL,), "Swollen belly", "See a vet today. Guppies, mollies, platies and swordtails also get round when they carry babies.", ["FS01", "FS13", "FS20"]),
             ("bottom", "U2", (BOTTOM,), "Lying low or hiding", "See a vet today, and test the water now.", ["FS01", "FS07"])])
    m = f.pick(NOFOOD) + (["Appetite: not eating"] if a.get("appetite") == "Not eating" else [])
    if m:
        f.add("not_eating", "U2", "Not eating", "See a vet today if it has eaten nothing for more than a day. Test the water first, and take out uneaten food.", m, ["FS01", "FS17", "FS18"])
    if (w["ammonia"] and not w["ammonia_high"]) or w["nitrite"]:
        f.add("ammonia", "U2", "Ammonia or nitrite in the water", "Act on the water today, even if the fish look fine: both should be 0. Feed less, change 10-25% of the water with treated water, and test every day. " + ("Your pH is under 6, so get expert help before you change water." if w["ph_crash"] else "Ask a vet today if any fish looks unwell."),
              ([f"Ammonia: {a['ammonia'].lower()}"] if w["ammonia"] else []) + (["Nitrite: above 0"] if w["nitrite"] else []), ["FS04", "FS06", "FS03"])
    if w["ph_crash"]:
        f.add("ph_crash", "U2", "Very low pH", "Get help from a fish vet today. A pH under 6 can stop the filter bacteria. Don't do a big water change first: it can turn the ammonia toxic.", [f"pH: {float(a['ph']):g}"], ["FS03", "FS05"])
    if w["temp"]:
        far = w["temp"] > mapping.TEMP_FAR
        f.add("temp", "U2" if far else "U3", "Water too cold" if w["cold"] else "Water too warm", f"{'Fix this today' if far else 'Fix this soon'}: the target is {lo}-{hi}°F. Change it slowly, no more than about 2 degrees a day." + (" Call a vet today if any fish looks unwell." if far else ""), [f"Water temperature: {float(a['temp_f']):g}°F"], ["FS05", p["care_source"] or ("FS18" if p["water"] == "Saltwater" else "FS17")])
    f.table([("rub", "U3", (RUB,), "Rubbing or scratching", "Book a vet visit soon. Parasites or poor water can cause this. See a vet today if you also see spots or fast breathing.", ["FS12", "FS07"]),
             ("color", "U3", (COLOR,), "Color change", "Book a vet visit soon, and test the water now.", ["FS01", "FS05"]), ("lump", "U3", (LUMP,), "New lump or growth", "Book a vet visit soon. Some growths are harmless, but others need care.", ["FS03", "FS01"]),
             ("stringy", "U3", (STRINGY,), "White, stringy droppings", "Book a vet visit soon. Gut parasites can cause this.", ["FS03"])])
    m = f.pick(THIN) + (["Body: thin"] if a.get("body_condition") == "Thin" else [])
    if m:
        f.add("thin", "U3", "Thin fish", "Book a vet visit soon, and check that this fish really gets its share of the food.", m, ["FS01", "FS07", "FS12"])
    if a.get("appetite") == "Eating less":
        f.add("eating_less", "U3", "Eating less", "Book a vet visit soon, and test the water now. See a vet today if it stops eating for more than a day.", ["Appetite: eating less"], ["FS01", "FS15"])
    if a.get("new_fish") == "Yes, straight into this tank":
        f.add("new_fish", "U3", "New fish not kept apart", "Watch every fish daily for the next month. Book a vet visit soon if any fish has spots, rubs, or stops eating.", ["New fish: straight into this tank"], ["FS01", "FS11"])
    if a.get("otc_antibiotics") == "Yes":
        f.add("antibiotics", "U3", "Antibiotics without a vet", "Book a vet visit soon, before you use more. The FDA has not approved the fish antibiotics sold in stores or online.", ["Antibiotics from a store: yes"], ["FS10"])
    if a.get("tank_age") == "Under 6 weeks" and not (w["ammonia"] or w["nitrite"]):
        f.add("new_tank", "U4", "New tank", "Test ammonia and nitrite every day until both stay at 0. Filter bacteria need about 4 to 6 weeks to settle in.", ["Tank running: under 6 weeks"], ["FS02", "FS03", "FS06"])
    if w["ph"] and not w["ph_crash"]:
        lo_, hi_ = mapping.PH[p["water"]]
        f.add("ph", "U4", "pH outside the target", f"The usual range is {lo_:g}-{hi_:g}. Don't chase it with pH products. Test again, and ask a fish vet how to change it slowly.", [f"pH: {float(a['ph']):g}"], ["FS04", "FS26"])
    if w["gravity"]:
        f.add("gravity", "U4", "Salt level outside the target", "The target is 1.020-1.025. Correct it slowly, by no more than 0.001 a day.", [f"Specific gravity: {float(a['gravity']):.3f}"], ["FS18", "FS24"])
    if w["nitrate"]:
        f.add("nitrate", "U5", "High nitrate", f"Tip: do an extra water change this week, and feed a little less. The target is {mapping.NITRATE_LIMIT[p['water']]} mg/L.", [f"Nitrate: {a['nitrate'].lower()}"], ["FS04"])
    if a.get("last_test") in ("Over a month ago", "Never"):
        f.add("test", "U5", "Water test due", "Tip: test ammonia, nitrite and pH this week. Clear water can still be harmful.", ["Last water test: " + a["last_test"].lower()], ["FS06", "FS12"])
    if a.get("fish_vet") == "No":
        f.add("vet", "U5", "No fish vet yet", "Tip: find a vet who treats fish before you need one, at fishvets.org.", ["Fish vet: no"], ["FS11"])
    if a.get("zoanthids") in ("Yes", "Not sure"):
        f.add("zoanthids", "U5", "Button polyp corals", "Tip: some zoanthid (button polyp) corals hold a strong poison that harms people and pets. Never scrape, boil or use hot water on them.", ["Zoanthid corals: " + a["zoanthids"].lower()], ["FS09", "FS26"])
    return f.done()


def gaps(a):
    return core.common_gaps(a, [("body_condition", "Body shape (needed for the nutrition score)"), ("tank_gallons", "Tank size in gallons (needed for the activity score)"), ("temp_f", "Water temperature"), ("last_test", "Date of the last water test"), ("change_every", "How often water is changed (needed for the hygiene score)"),
                                ("quarantine", "Whether new fish are kept apart"), ("hiding", "Places to hide (needed for the behavior score)")]) + [x for k, x in (("ammonia", "Ammonia reading"), ("nitrite", "Nitrite reading")) if a.get(k) in (None, "", "Don't know")]
