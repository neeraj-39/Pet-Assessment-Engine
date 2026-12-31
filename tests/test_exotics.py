"""Rabbit, guinea pig, hamster and bird engine tests, plus a check that horse reports did not change. Run with: python3 -m pytest -q tests"""
import csv, datetime, hashlib, html as h, importlib, json, os, random, re
import pytest
from engine import intake
from engine.dog import report as dog_report
from engine import __main__ as cli
from engine.shared import core

ROOT = os.path.join(os.path.dirname(__file__), "..")
NOW = datetime.datetime(2026, 12, 22, 9, 0)
SPECIES = {"rabbit": ("Rabbit", ["clover", "peanut", "marble", "juniper"], "ash", "RB", "L"), "guinea-pig": ("Guinea pig", ["pepper", "biscotti", "waffles", "nutmeg"], "squeak", "GP", "G"), "hamster": ("Hamster", ["nibbles", "taro", "peaches", "hazel"], "domino", "HS", "S"), "bird": ("Bird", ["kiwi", "sunny", "captain", "olive"], "mango", "BD", "V")}
NAMES = [(s, n) for s, v in SPECIES.items() for n in v[1]]
LEAK = re.compile(r"\b(None|nan|True|False)\b(?! fed| or rare| needed)|[{}]|\*\*")
mod = lambda s, m: importlib.import_module(f"engine.{s.replace('-', '_')}.{m}")
load = lambda s, n: json.load(open(os.path.join(ROOT, "examples", s, n + "-answers.json"), encoding="utf-8"))
build = lambda s, a: mod(s, "report").build(a, now=NOW)
page = lambda s, r: h.unescape(mod(s, "report").to_html(r))
text = lambda s, r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", mod(s, "report").to_html(r), flags=re.S)))
LIB = {s: core.library(mod(s, "report")) for s in SPECIES}


def with_(s, n, **k):
    a = load(s, n)
    a.update(k)
    return {x: v for x, v in a.items() if v is not None}


# ---------------- scores ----------------
SCORES = {"clover": ([88, 88, 85, 85, 82], 86, "Doing well"), "peanut": ([78, 88, 75, 76, 85], 81, "Good, a few to-dos"), "marble": ([62, 29, 60, 80, 60], 56, "Needs attention"), "juniper": ([88, 88, None, 80, 85], 86, "Doing well"),
          "pepper": ([88, 88, 85, 85, 85], 87, "Doing well"), "biscotti": ([88, 88, 81, 77, 85], 85, "Doing well"), "waffles": ([71, 29, 64, 74, 46], 56, "Needs attention"), "nutmeg": ([72, 88, None, 85, 85], 82, "Good, a few to-dos"),
          "nibbles": ([88, 88, 85, 85, 85], 87, "Doing well"), "taro": ([76, 85, 64, 80, 80], 77, "Good, a few to-dos"), "peaches": ([76, 31, 58, 61, 57], 56, "Needs attention"), "hazel": ([88, 88, None, 85, 85], 87, "Doing well"),
          "kiwi": ([80, 88, 81, 79, 85], 83, "Good, a few to-dos"), "sunny": ([88, 80, 77, 85, 85], 83, "Good, a few to-dos"), "captain": ([62, 23, 63, 56, 58], 51, "Needs attention"), "olive": ([88, 88, None, 85, 85], 87, "Doing well")}


@pytest.mark.parametrize("s,n", NAMES)
def test_sample_scores(s, n):
    sc = build(s, load(s, n))["scores"]
    areas, overall, label = SCORES[n]
    assert [sc["areas"].get(k, {}).get("score") for k in core.AREAS] == areas and (sc["overall"], sc["band"]) == (overall, label)


@pytest.mark.parametrize("s,n", [("rabbit", "clover"), ("guinea-pig", "pepper"), ("hamster", "nibbles"), ("bird", "kiwi")])
def test_unscored_areas_say_why_and_an_empty_check_still_builds(s, n):
    r = build(s, with_(s, n, body_condition="Not sure"))
    assert "nutritional" not in r["scores"]["areas"] and "Nutrition is not scored because body condition isn't known" in text(s, r)
    r = build(s, with_(s, n, vet_rest="Yes"))
    assert "activity" not in r["scores"]["areas"] and "on vet-ordered rest" in text(s, r)
    f = {x["id"] for x in mod(s, "inputs").FIELDS if x["required"]}
    a = {k: v for k, v in load(s, n).items() if k in f}
    a.update(body_condition="Not sure", vet_rest="Yes")
    r = build(s, a)
    assert not r["scores"]["areas"] and "aren't enough answers to score" in text(s, r) and "Overall Care Score" not in text(s, r)


def test_feeding_numbers():
    t = lambda s, n, **k: build(s, with_(s, n, **k))["scores"]["targets"]
    assert t("rabbit", "clover") == {"feed_lb": 3.8, "greens_cups": 2.0, "pellet_tbsp": 3}
    assert t("rabbit", "marble")["feed_lb"] == 10.5                                             # overweight: fed for the breed's usual top weight
    assert "pellet_tbsp" not in t("rabbit", "peanut") and "pellet_tbsp" not in t("rabbit", "juniper") and "pellet_tbsp" not in t("rabbit", "clover", body_condition="Thin")
    p = t("guinea-pig", "pepper")
    assert (p["vitamin_c_mg"], p["vitamin_c_max_mg"], p["vitamin_c_ill_mg"]) == (9, 22, 26)                                 # 10-25 mg per kg for adults, 30 when ill
    assert t("guinea-pig", "nutmeg")["vitamin_c_mg"] == 32 and t("guinea-pig", "biscotti")["vitamin_c_mg"] == 14 and "vitamin_c_max_mg" not in t("guinea-pig", "biscotti")     # 30 mg per kg in pregnancy and while growing
    assert [t("guinea-pig", "pepper", pigs=n)["cage_need"] for n in (1, 2, 3, 4, 6)] == [7.5, 7.5, 10.5, 13, 17]              # Dr. Anil's table
    assert t("hamster", "nibbles") == {"cage_sqin": 775, "wheel_in": 12, "food": "about 1 tablespoon (10 g)"} and t("hamster", "taro") == {"cage_sqin": 775, "wheel_in": 8} and "food" not in t("hamster", "hazel")
    assert t("hamster", "nibbles", breed="Roborovski dwarf")["food"] == "5-8 g (about 1 teaspoon)" and t("hamster", "nibbles", breed="Chinese")["wheel_in"] == 10
    assert t("bird", "captain")["pellets"] == "75-80%" and t("bird", "kiwi", breed="Zebra finch", out_hours=None)["out_hours"] is None


def test_weight_units_agree():
    assert round(core.weight_lb({"weight_value": 16, "weight_unit": "ounces"}), 3) == 1 and round(core.weight_lb({"weight_value": 453.592, "weight_unit": "grams"}), 3) == 1 and round(core.weight_lb({"weight_value": 1, "weight_unit": "kilograms"}), 2) == 2.2
    assert [core.cups(x) for x in (0.25, 0.5, 1, 1.5, 2)] == ["1/4 cup", "1/2 cup", "1 cup", "1 1/2 cups", "2 cups"]


# ---------------- urgency ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_emergency_sample_stops(s):
    r = build(s, load(s, SPECIES[s][2]))
    p = page(s, r)
    assert r["aborted"] and r["scores"] is None and "needs an emergency vet now" in p and "Overall Care Score" not in p and "aborted" not in p.lower()


@pytest.mark.parametrize("s,sign", [(s, x) for s in SPECIES for x in mod(s, "urgency").SIGNS.emergency])
def test_every_emergency_sign_stops(s, sign):
    r = build(s, with_(s, SPECIES[s][1][3], concerns=[sign]))              # the fourth sample is female
    assert r["aborted"] and all(i.endswith("_u1") for i in r["rules_fired"]) and h.escape(sign) and sign in page(s, r)


TYPED = {"rabbit": ["he hasn't pooped since yesterday", "found maggots under the tail", "can't move his back legs", "she is gasping", "ate some lily of the valley", "bitten by a dog", "gone limp", "her head is tilted", "he is choking", "she is straining to poop", "straining to pee a lot"],
         "guinea-pig": ["not eating at all", "he is struggling to breathe", "can't pee", "her belly is bloated", "ate avocado", "he has collapsed", "she was dropped", "hasn't pooped today"],
         "hamster": ["he is gasping", "something pink sticking out", "her eye popped out", "ate chocolate", "the cat got him", "won't wake up", "he is bleeding", "not peeing", "his belly is bloated"],
         "bird": ["the tail is bobbing", "sitting at the bottom of the cage", "the nonstick pan overheated", "ate avocado", "a cat got him", "she is egg bound", "there is blood on the perch", "had a seizure today", "he is choking", "found maggots under the wing"]}
CALM = {"rabbit": ["no maggots seen", "had stasis in 2023, fine since", "never had a seizure", "a slight limp after play last year", "eating well on her medicine", "had diarrhea as a baby"],
        "guinea-pig": ["never had a seizure", "eating his vitamin C tablets well", "not bloated", "had a slight limp in May", "no poison in the house", "had diarrhea in June"],
        "hamster": ["never had a seizure", "had wet tail last year, fine since", "no poison in the house", "loves chocolate-colored tunnels"],
        "bird": ["no fumes at home", "had blood work in May, all normal", "never had a seizure", "not bleeding", "eating well on his medicine", "no maggots seen"]}


@pytest.mark.parametrize("s,typed", [(s, x) for s, v in TYPED.items() for x in v])
def test_typed_emergencies_stop(s, typed):
    assert build(s, with_(s, SPECIES[s][1][3] if "egg" in typed else SPECIES[s][1][0], concerns_other=typed))["aborted"]


@pytest.mark.parametrize("s,typed", [(s, x) for s, v in CALM.items() for x in v])
def test_ordinary_notes_do_not_stop(s, typed):
    assert not build(s, with_(s, SPECIES[s][1][0], condition_notes=typed))["aborted"]


def test_combined_rules():
    f = lambda s, n, **k: build(s, with_(s, n, **k))
    assert f("rabbit", "juniper", concerns=["Unusually quiet, tired or less active"])["rules_fired"] == ["toxemia_u1"] and not f("rabbit", "clover", concerns=["Unusually quiet, tired or less active"])["aborted"]
    assert f("guinea-pig", "nutmeg", concerns=["Unusually quiet, tired or less active"])["rules_fired"] == ["toxemia_u1"]
    assert all(f("bird", "olive", **k)["rules_fired"] == ["laying_sick_u1"] for k in (dict(concerns=["Eating less"]), dict(concerns=["Not eating"]), dict(appetite="Not eating at all"))) and not f("bird", "kiwi", concerns=["Eating less"])["aborted"]
    assert "first_litter" in f("guinea-pig", "nutmeg")["findings"] and "first_litter" not in f("guinea-pig", "nutmeg", had_litter="Yes")["findings"]
    assert "weight_drop" in f("bird", "kiwi", weight_change="Down by about 10% or more")["findings"]


# ---------------- bird: Dr. Anil's options review (21 Nov 2026) and his review of v1.1 (30 Dec 2026) ----------------
BIRD_LEVELS = {"U1": ["Breathing fast", "Seizure, collapse", "Ate something", "No droppings", "Overheated", "Flew into something", "Breathed in fumes", "Very weak", "Bleeding that won't stop", "Black, tarry", "Straining to lay", "Eye badly hurt", "Tissue hanging", "Choking or gagging", "Maggots or flies"],
               "U2": ["Not eating", "Fluffed up", "Unusually quiet", "Watery droppings", "A little fresh blood", "Straining to pass droppings", "Small wound", "Bringing food", "Retching", "Repeated coughing", "Eye red", "Beak overgrown", "Losing weight", "Belly looks", "Dragging", "Eye that has slowly"],
               "U3": ["Sneezing", "Limping", "Drinking more", "New lump", "Feather loss"]}


@pytest.mark.parametrize("band,start", [(b, x) for b, v in BIRD_LEVELS.items() for x in v])
def test_bird_signs_use_the_vets_levels(band, start):
    sign, = [x for x in mod("bird", "urgency").SIGNS.all if x.startswith(start)]
    r = build("bird", with_("bird", "olive", breeding_status="No", concerns=[sign]))
    assert r["content"]["urgency"]["verdict"]["band"] == band and sign in page("bird", r)


def test_bird_question_answers_reach_the_verdict():
    f = lambda **k: {x["id"]: x["band"] for x in build("bird", with_("bird", "kiwi", **k))["content"]["urgency"]["findings"]}
    assert f(eyes=["Badly hurt or suddenly bulging"]) == {"eye_u1": "U1"} and f(eyes=["Discharge"])["eye"] == "U2" and f(feathers=["Fluffed up most of the time"])["sick"] == "U2"
    assert f(appetite="Not eating at all")["not_eating"] == "U2" and f(appetite="Eating less")["eating_less"] == "U2" and f(beak="Overgrown, flaky or crooked")["beak"] == "U2"
    t = text("bird", build("bird", with_("bird", "kiwi", conditions=["Beak and feather disease", "Scaly face or leg mites"], household=["Someone pregnant"])))
    assert "is a virus with no cure" in t and "white, flaky crusts" in t and "vitamin A deficiency comes" not in t.lower() and "Let a healthy adult clean Kiwi's cage" in t


def test_bird_review_of_v11():
    b = lambda n="kiwi", **k: build("bird", with_("bird", n, **k))
    f = lambda n="kiwi", **k: {x["id"]: x["band"] for x in b(n, **k)["content"]["urgency"]["findings"]}
    small = dict(appetite="Not eating at all")
    for kind in ("Budgie (parakeet)", "Parrotlet", "Diamond dove", "Canary", "Zebra finch", "Society finch"):               # not eating is U1 for small birds only
        assert b(breed=kind, out_hours=None if kind.endswith("finch") or kind == "Canary" else 3, **small)["rules_fired"] == ["not_eating_u1"], kind
    assert all(f(breed=k, **small).get("not_eating") == "U2" for k in ("Cockatiel", "Lovebird", "Amazon parrot", "Ringneck dove", "Mixed or unknown"))
    assert b(breed="Mixed or unknown", weight_value=30, **small)["aborted"] and b(breed="Budgie (parakeet)", concerns=["Not eating"])["aborted"]
    assert f(eyes=["Slowly started to bulge"])["bulge"] == "U2" and "eye" not in f(eyes=["Slowly started to bulge"])
    assert b("olive", concerns=["Belly looks swollen or tight"])["rules_fired"] == ["laying_sick_u1"]                       # laying hen
    assert f(cage_place="Kitchen or next to it")["kitchen"] == "U4"
    assert f(nonstick="Yes")["nonstick"] == "U5" and b(concerns=["Breathed in fumes: nonstick pan, smoke, gas or spray"])["aborted"] and "If one ever overheats, smokes or burns, go to a vet now" in text("bird", b(nonstick="Yes"))
    stage = lambda kind, y: mod("bird", "mapping").profile({"breed": kind, "age": {"years": y, "months": 0}})["life_stage"]
    assert [stage(k, y) for k in ("Cockatiel", "Ringneck dove", "Canary") for y in (4, 5)] == ["Adult", "Senior"] * 3 and stage("Sun conure", 14) == "Adult" and stage("African grey", 25) == "Senior"
    t = lambda kind: b(breed=kind, out_hours=None if "finch" in kind or kind == "Canary" else 3)["scores"]["targets"]
    assert [t(k)["pellets"] for k in ("Budgie (parakeet)", "Lovebird", "Parrotlet", "Cockatiel", "Canary", "Zebra finch")] == ["60-80%", "75-80%", "75-80%", "75-80%", "75-80%", "at least 70%"] and t("Zebra finch")["seeds"].startswith("the rest") and t("Parrotlet")["diet_note"] == ""
    x = text("bird", b())
    assert "call 911" in x and "Ask your avian vet" in x and "polyomavirus" in x and "80-90°F" in x and "at least 3 hours a day" in x


# ---------------- small mammals: Dr. Anil's options review (21 Nov 2026) and his review of v1.0 (29 Dec 2026) ----------------
SMALL_LEVELS = {
    "rabbit": {"U1": ["Breathing fast", "Collapsed", "Seizure", "Ate something", "Not peeing", "Overheated", "Belly looks", "Dragging", "Maggots", "Not passing droppings", "Not eating", "Dropped, fell", "Choking", "Something pink", "Eye suddenly", "Holding the head tilted", "Heavy bleeding", "Straining to pee", "Trying to poop", "Blood from the nose", "Trouble giving birth"],
               "U2": ["Eating a little less", "Sore heels", "Soft droppings", "Weak or wobbly", "Wound", "Eye that has slowly", "Red or squinting", "Diarrhea", "Coughing", "Sneezing", "Unusually quiet", "Pink, red", "Black, tarry", "Staring", "Overgrown teeth", "Retching"],
               "U3": ["Limping", "Losing weight", "Drinking more", "Peeing more", "A lump", "Severe itching"], "U4": ["Itching, scratching", "Ear mites"]},
    "guinea-pig": {"U1": ["Breathing fast", "Collapsed", "Seizure", "Ate something", "Not peeing", "Overheated", "Belly looks", "Maggots", "Not passing droppings", "Not eating", "Dropped, fell", "Choking", "Breathed smoke", "Dragging", "Something pink", "Eye suddenly", "Bleeding", "Pregnant for more"],
                   "U2": ["Straining to pee", "Weak or wobbly", "Wound", "Eye that has slowly", "Red or squinting", "Diarrhea", "Repeated coughing", "Sneezing", "Limping", "Unusually quiet", "Blood in the pee", "Straining to poop", "Black, tarry", "Drooling", "Swollen, sore", "Swollen jaw", "Retching", "Head tilt"],
                   "U3": ["Losing weight", "Drinking more", "Peeing more", "A lump", "New, lasting"], "U4": ["Mild itching"]},
    "hamster": {"U1": ["Breathing fast", "Collapsed", "Seizure", "Ate something", "Not peeing", "Overheated", "Something pink", "Eye bulging", "Choking", "Dropped, fell", "Bleeding", "Breathed smoke", "Maggots", "No droppings", "Belly suddenly", "Trouble giving birth"],
                "U2": ["Straining to pee", "Not eating", "Weak or wobbly", "Wound", "Eye that has slowly", "Red or squinting", "Diarrhea", "Repeated coughing", "Unusually quiet", "Blood in the pee", "Hunched", "Swelling around", "Wet or matted", "Retching", "Black, tarry", "Belly that has slowly", "Dragging", "Trying to poop", "Eating less", "Head tilt"],
                "U3": ["Sneezing", "Limping", "Losing weight", "Drinking more", "Peeing more", "A lump", "Itching or hair loss"]}}


@pytest.mark.parametrize("s,band,start", [(s, b, x) for s, d in SMALL_LEVELS.items() for b, v in d.items() for x in v])
def test_small_mammal_signs_use_the_vets_levels(s, band, start):
    sign, = [x for x in mod(s, "urgency").SIGNS.all if x.startswith(start)]
    r = build(s, with_(s, SPECIES[s][1][0], concerns=[sign], sex="Female"))
    f = r["content"]["urgency"]["findings"]
    his = {"rabbit": {"RB14", "RB17"}, "guinea-pig": {"GP13", "GP16"}, "hamster": {"HS11", "HS14"}}[s]
    assert r["content"]["urgency"]["verdict"]["band"] == band and his & set(f[0]["sources"]) and sign in page(s, r)


def test_every_small_mammal_sign_is_his_or_marked_as_ours():
    """A sign that isn't on Dr. Anil's list must not cite it, so the review document shows it as a draft."""
    ours = {"rabbit": ["Sitting hunched", "Blood or discharge"], "guinea-pig": ["Trouble giving birth", "Eating a little less", "Blood or discharge"], "hamster": []}
    for s, d in SMALL_LEVELS.items():
        known = [x for v in d.values() for x in v] + ours[s] + (["Sitting hunched"] if s == "guinea-pig" else [])
        assert not [x for x in mod(s, "urgency").SIGNS.all if not any(x.startswith(k) for k in known)]


def test_small_mammal_answers_reach_the_verdict():
    f = lambda s, n, **k: {x["id"]: x["band"] for x in build(s, with_(s, n, **k))["content"]["urgency"]["findings"]}
    assert f("rabbit", "clover", ears=["Head tilt or balance problems"]) == {"tilt_u1": "U1"} and f("rabbit", "clover", droppings="None in 12 hours") == {"nodrop_u1": "U1"} and f("guinea-pig", "pepper", droppings="None in 12 hours") == {"nodrop_u1": "U1"}
    assert f("rabbit", "clover", droppings="Fewer or smaller") == {"nodrop_u1": "U1"} and f("guinea-pig", "pepper", droppings="Fewer or smaller") == {"nodrop_u1": "U1"}
    assert f("rabbit", "clover", appetite="Eating less") == {"eating_less": "U2"} and f("rabbit", "clover", nails="Broken or bleeding")["wound"] == "U2" and f("hamster", "nibbles", nails="Broken or bleeding")["wound"] == "U2"
    assert f("rabbit", "clover", droppings="Soft and stuck to the bottom")["messy"] == "U2" and f("guinea-pig", "pepper", skin=["Wet or dirty bottom"])["messy"] == "U2" and f("rabbit", "clover", skin=["Sore or bare heels"])["heels"] == "U2"
    assert f("rabbit", "clover", vac_rhd="Overdue") == {"vaccine": "U4"} and f("rabbit", "clover", spay_neuter="Not Spayed / Neutered") == {"not_spayed": "U4"}
    assert f("hamster", "nibbles", breeding_status="Pregnant or might be")["pregnant"] == "U3" and f("hamster", "nibbles", skin=["Itching"])["skin"] == "U3"
    assert f("rabbit", "clover", ears=["Discharge"])["ears"] == "U4" and f("rabbit", "clover", teeth="Broken teeth")["teeth"] == "U2" and f("rabbit", "clover", eyes=["Cloudy"])["eye"] == "U2" and f("rabbit", "clover", eyes=["Watery eyes"])["snuffles"] == "U2"
    assert f("guinea-pig", "pepper", teeth="Drooling or wet chin")["teeth"] == "U2" and f("guinea-pig", "pepper", skin=["Hair loss"])["skin"] == "U3" and f("guinea-pig", "pepper", skin=["Flaky skin"])["skin_mild"] == "U4"
    assert f("hamster", "nibbles", skin=["Wet or dirty bottom"])["wet_fur"] == "U2" and f("hamster", "nibbles", company="Yes, and they fight")["fights"] == "U3" and f("hamster", "nibbles", eyes=["Discharge"])["eye"] == "U2"
    for s, n in (("rabbit", "clover"), ("guinea-pig", "pepper"), ("hamster", "nibbles")):
        t = text(s, build(s, with_(s, n, household=["Someone pregnant"], other_pets=["Dogs"], pet_contact="Direct contact", surgeries=["Lump or tumor removal" if s == "hamster" else "Lump removal"], allergies=["Medication reaction"], allergy_confirmed="No, only suspected")))
        assert "Let a healthy adult clean" in t and "shares space with other animals" in t and re.search("Lump (or tumor )?removal", t) and "Ask your vet to confirm them" in t


def test_changes_from_the_vets_review_of_v1():
    inp = lambda s: {x["id"]: x for x in mod(s, "inputs").FIELDS}
    # answers he added
    r, g, ha = inp("rabbit"), inp("guinea-pig"), inp("hamster")
    assert "Not sure" in r["sex"]["options"] and "grams a day" in r["pellet_units"]["options"] and "Mixed flooring" in r["floor"]["options"] and {"Overgrown", "Broken or bleeding"} <= set(r["nails"]["options"]) and "Broken or bleeding" in ha["nails"]["options"]
    assert "Fipronil can kill rabbits" in r["flea_prevention"]["help"] and r["flea_product"]["show_if"]({"flea_prevention": "Yes"}) and not r["flea_product"]["show_if"]({"flea_prevention": "No"})
    assert len(ha["surgeries"]["options"]) == 11 and {"Dental disease", "Cheek pouch impaction", "Diabetes", "Kidney disease", "Respiratory disease", "Foot sores"} <= set(ha["conditions"]["options"])
    o = mod("hamster", "inputs").options
    assert "Neutering" not in o(ha["surgeries"], {"sex": "Female"}) and "Spaying or reproductive tract surgery" not in o(ha["surgeries"], {"sex": "Male"}) and len(o(ha["surgeries"], {"sex": "Not known"})) == 11
    for s, folder in (("rabbit", "rabbit"), ("guinea-pig", "guinea_pig"), ("hamster", "hamster")):
        x = inp(s)
        assert "out_hours" not in x and x["past_conditions"]["label"].startswith("Past conditions") and "amount and reason" in x["supplements"]["label"]
        guide = f"engine/{folder}/data/{s}-bcs-picture-guide.png"
        assert x["body_condition"]["picture"] == guide and "engine/" not in x["body_condition"]["help"] and os.path.getsize(os.path.join(ROOT, guide)) > 50000
    # active and past conditions
    t = text("rabbit", build("rabbit", with_("rabbit", "clover", conditions=["Arthritis"], past_conditions=["Gut slowdown (stasis)"])))
    assert "Active conditions on file: Arthritis." in t and "Past conditions, now resolved: Gut slowdown (stasis)." in t and "has had stasis before" in t
    t = text("guinea-pig", build("guinea-pig", with_("guinea-pig", "pepper", conditions=["Dental disease", "Bladder stones, sludge or urinary disease"], past_conditions=["Heat stroke", "Ringworm"])))
    assert "Heat stroke before:" in t and "Bladder stones or urinary disease:" in t and "a vet check of the back teeth" in t and "wash bedding hot" not in t
    t = text("hamster", build("hamster", with_("hamster", "nibbles", conditions=["Diabetes", "Foot sores", "Cheek pouch impaction", "Kidney disease", "Respiratory disease", "Dental disease"])))
    assert all(w in t for w in ("no fruit or sugary treats", "a look at the feet every day", "don't try to empty it yourself", "it may be getting worse", "low-dust paper bedding and no drafts", "pellets or lab blocks and safe chews"))
    # rabbits: no number of hours, pellets reduced but not stopped, older rabbits, unknown sex, fipronil
    t = text("rabbit", build("rabbit", load("rabbit", "marble")))
    assert "hop, run, stretch out and stand upright" in t and "hours a day" not in t and "don't stop them altogether" in t and "will examine her before planning any surgery" in t
    t = text("rabbit", build("rabbit", with_("rabbit", "clover", sex="Not sure", spay_neuter=None, flea_prevention="Yes", flea_product="Frontline, June")))
    assert "sex not known" in t and "Ask the vet to check: unspayed females" in t and "may contain fipronil" in t and not re.search(r"\b(he|she|his|her)\b", t.split("Sources ")[0], re.I)
    assert "compare it with the limit" in text("rabbit", build("rabbit", with_("rabbit", "clover", pellet_units="grams a day", pellet_quantity=30)))
    # guinea pigs
    t = text("guinea-pig", build("guinea-pig", load("guinea-pig", "pepper")))
    assert "9-22 mg a day" in t and "26 mg or more when ill" in t and "65-75°F" in t and "79°F" not in t and "especially prone to gut trouble from antibiotics" in t and "10.5 for two" in t and "Always there, no limit" in t
    assert "only need neutering" not in text("guinea-pig", build("guinea-pig", load("guinea-pig", "waffles")))
    # hamsters
    t = text("hamster", build("hamster", load("hamster", "nibbles")))
    assert "775 square inches" in t and "12 inches" in t and "Don't use an exercise ball" in t and all(w in t for w in ("Yellow or orange front teeth", "Sleeping all day", "Hoarding food", "Bulging cheeks for a while"))
    area = lambda **k: build("hamster", with_("hamster", "nibbles", **k))["scores"]["areas"]
    assert area(breed="Roborovski dwarf", company="Yes, and they don't fight")["behavioral"]["score"] == area()["behavioral"]["score"] == area(company="Yes, and they don't fight")["behavioral"]["score"] + 6
    assert area(ball="15 minutes or less, watched")["activity"]["score"] == area()["activity"]["score"] - 4
    assert area(food_grams=20)["nutritional"]["score"] == area()["nutritional"]["score"] - 3 == area(breed="Roborovski dwarf")["nutritional"]["score"]


def test_no_old_twelve_hour_wait_is_left():
    for s in ("rabbit", "guinea-pig"):
        for n in SPECIES[s][1]:
            assert "12 hours" not in text(s, build(s, load(s, n))), n


# ---------------- sex-specific content ----------------
FEMALE = {"rabbit": ["womb", "vulva", "pregnan", "Spaying: when", "nursing", "teat"], "guinea-pig": ["ovar", "vulva", "pregnancy", "nursing", "teat", "birth"], "hamster": ["ovulation", "female", "pregnancy", "nursing", "teat"], "bird": ["egg binding", "laying", "hen", "nest box"]}
MALE = {"rabbit": ["Neutering: when"], "guinea-pig": ["Neutering: when", "Males have a scent gland"], "hamster": [], "bird": []}


@pytest.mark.parametrize("s,n", NAMES)
@pytest.mark.parametrize("sex", ["Female", "Male"])
def test_reports_show_only_the_pets_own_sex(s, n, sex):
    a = with_(s, n, sex=sex, spay_neuter=None if s == "bird" else "Not Spayed / Neutered", breeding_status=None if sex == "Male" else "No", had_litter=None, conditions=["None"], surgeries=["None"], household=["None of these"], company=None if s == "guinea-pig" else load(s, n)["company"])
    t = text(s, build(s, a)).split("Sources ")[0]
    for w in (MALE if sex == "Female" else FEMALE)[s]:
        assert not re.search(r"\b" + re.escape(w), t), (w, re.search(".{40}" + re.escape(w) + ".{30}", t))
    wrong = r"\b(he|his|him|himself)\b" if sex == "Female" else r"\b(she|her|hers|herself)\b"
    assert not re.search(wrong, t, re.I), re.search(".{0,40}" + wrong + ".{30}", t, re.I)


def test_sex_content_appears_for_the_right_sex():
    assert "Spaying: when, and why" in text("rabbit", build("rabbit", load("rabbit", "marble"))) and "Neutering: when, and why" in text("rabbit", build("rabbit", load("rabbit", "peanut")))
    assert "Ovarian cysts" in text("guinea-pig", build("guinea-pig", load("guinea-pig", "pepper"))) and "Neutering: when it helps" in text("guinea-pig", build("guinea-pig", load("guinea-pig", "waffles")))
    assert "Egg laying and egg binding" in text("bird", build("bird", with_("bird", "olive", breeding_status="No"))) and "We don't know Sunny's sex" in text("bird", build("bird", load("bird", "sunny")))


@pytest.mark.parametrize("s,n,state,words", [("rabbit", "marble", "Pregnant or might be", "pregnant"), ("rabbit", "marble", "Nursing kits", "nursing kits"), ("guinea-pig", "pepper", "Pregnant or might be", "pregnant"), ("guinea-pig", "pepper", "Nursing pups", "nursing pups"), ("hamster", "nibbles", "Pregnant or might be", "pregnant"), ("hamster", "nibbles", "Nursing pups", "nursing pups"),
                                            ("bird", "olive", "Laying eggs now", "laying eggs"), ("bird", "sunny", "Feeding chicks", "raising chicks")])
def test_pregnancy_nursing_and_laying_change_every_section(s, n, state, words):
    r = build(s, with_(s, n, breeding_status=state, body_condition="Obese", concerns=["None"]))
    t = text(s, r)
    p = SPECIES[s][4]
    for area in "MNAB":
        assert any(next(x for x in mod(s, "rules").RULES if x["id"] == i)["when"].lower().count(k) for i in r["rules_fired"] if i.startswith(p + area) for k in ("pregnant", "nursing", "laying")), area
    assert "activity" not in r["scores"]["areas"] and words in t and "Weight-loss plan" not in t and "overweight" not in r["findings"] and r["scores"]["areas"]["nutritional"]["score"] >= 23
    assert not re.search(r"\b(it|its) (is|gets)\b (laying|pregnant)", t)


# ---------------- questionnaire ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_step_and_unit_order(s):
    F = mod(s, "inputs").FIELDS
    ids, steps = [f["id"] for f in F], [f["step"] for f in F]
    assert steps == sorted(steps) and len(ids) == len(set(ids)) and set(steps) == set(mod(s, "inputs").STEP_TITLES)
    assert ids.index("weight_unit") + 1 == ids.index("weight_value") and ("pellet_units" not in ids or ids.index("pellet_units") < ids.index("pellet_quantity"))
    assert ids.index("breeding_status") == ids.index("sex") + (1 if s == "bird" else 2)


def _drive(monkeypatch, s, answers):
    real, asked = intake.ask_field, []

    def ask(f, a):
        opts, v = mod(s, "inputs").options(f, a), answers.get(f["id"])
        asked.append(f["id"])
        if f["type"] in ("single", "multi") and v is not None:
            assert all(x in opts for x in (v if isinstance(v, list) else [v])), (f["id"], v, opts)
        assert v is not None or not f["required"], f["id"]
        return v
    monkeypatch.setattr(intake, "ask_field", ask)
    try:
        return intake.run(SPECIES[s][0].lower()), asked
    finally:
        monkeypatch.setattr(intake, "ask_field", real)
        intake._use("Dog")


@pytest.mark.parametrize("s,n", NAMES)
def test_samples_are_valid_questionnaire_answers(s, n, monkeypatch, capsys):
    got, _ = _drive(monkeypatch, s, load(s, n))
    assert {k: v for k, v in got.items() if k != "_joint_risk"} == load(s, n)


@pytest.mark.parametrize("s", SPECIES)
def test_intake_stops_at_an_emergency(s, monkeypatch, capsys):
    got, asked = _drive(monkeypatch, s, load(s, SPECIES[s][2]))
    assert got["_aborted"] and asked[-1] in ("concerns", "concerns_other")


@pytest.mark.parametrize("s", SPECIES)
def test_real_prompts_run_from_the_keyboard(s, monkeypatch, capsys):
    """Type a whole assessment through the real prompts: option numbers, names, ages and amounts."""
    inp, a = mod(s, "inputs"), load(s, SPECIES[s][1][0])
    replies = {}
    real = intake.ask_field

    def spy(f, ans):
        o, v = inp.options(f, ans), a.get(f["id"])
        t = f["type"]
        if v is None: q = [""]
        elif t == "single": q = [str(o.index(v) + 1)]
        elif t == "multi": q = [",".join(str(o.index(x) + 1) for x in v)]
        elif t == "age": q = [str(v["years"]), str(v["months"])]
        elif t == "breed": q = [v, "1"]
        elif t == "textlist": q = [", ".join(v)]
        else: q = [str(v)]
        replies["q"] = q
        return real(f, ans)
    monkeypatch.setattr(intake, "ask_field", spy)
    monkeypatch.setattr("builtins.input", lambda p="": replies["q"].pop(0) if replies["q"] else "")
    try:
        got = intake.run(SPECIES[s][0])
    finally:
        intake._use("Dog")
    assert build(s, got)["scores"]["overall"] == SCORES[SPECIES[s][1][0]][1]


@pytest.mark.parametrize("s", SPECIES)
def test_command_line(s, tmp_path, monkeypatch, capsys):
    out = tmp_path / "x.html"
    n = SPECIES[s][1][0]
    cli.main(["--answers", os.path.join(ROOT, "examples", s, n + "-answers.json"), "--out", str(out), "--json"])
    animal = SPECIES[s][0].lower()
    assert f"Health Scorecard: {n.capitalize()}" in out.read_text(encoding="utf-8") and f"your {animal}" in out.read_text(encoding="utf-8")
    cli.main(["--rules", "--species", s])
    assert f"| {SPECIES[s][4]}M01 |" in capsys.readouterr().out and cli._species({"species": animal}) == SPECIES[s][0]


# ---------------- content rules ----------------
def test_rule_and_source_ids_never_clash():
    from engine.dog import rules as d
    from engine.cat import rules as c
    from engine.horse import rules as e
    seen = {r["id"] for r in d.RULES + c.RULES + e.RULES}
    for s, (_, _, _, src, p) in SPECIES.items():
        ids = [r["id"] for r in mod(s, "rules").RULES]
        assert len(ids) == len(set(ids)) and not seen & set(ids)
        seen |= set(ids)
        want = {p + "M": "medical", p + "N": "nutritional", p + "A": "activity", p + "B": "behavioral", p + "H": "hygiene"}
        assert all(want[r["id"][:2]] == r["area"] and r["sources"] and set(r["sources"]) <= set(LIB[s]) for r in mod(s, "rules").RULES)
        assert all(re.fullmatch(src + r"\d\d", i) for i in LIB[s])
        for e_ in LIB[s].values():
            assert e_["claim_supported"] and e_["date_checked"] and e_["read_status"] and (e_["url"].startswith("https://") or e_["tier"] == "Internal"), e_["id"]


@pytest.mark.parametrize("s", SPECIES)
def test_every_library_source_is_used(s):
    used = {x for r in mod(s, "rules").RULES for x in r["sources"]} | {x for *_, src in mod(s, "urgency").SIGNS.u1 for x in src} | {i for n in SPECIES[s][1] for i in build(s, load(s, n))["content"]["source_ids"]} | {v for r in mod(s, "mapping").breeds().values() for k, v in r.items() if k.endswith("_source") and v}
    assert used == set(LIB[s])


@pytest.mark.parametrize("s,n", NAMES)
@pytest.mark.parametrize("change", [{}, {"vet_rest": "Yes"}, {"body_condition": "Very thin"}, {"body_condition": "Obese"}])
def test_required_sections_sources_and_no_leftovers(s, n, change):
    r = build(s, with_(s, n, **change))
    c, p, t = r["content"], page(s, r), text(s, r)
    missing = [x for xs in mod(s, "scorecard").REQUIRED.values() for x in xs if x not in p]
    assert not missing, missing
    assert t.count("What you told us") == 5 and t.count("Something specific going on?") == 5
    cited = core.cited([(a["key"], a["blocks"]) for a in c["areas"]])
    assert len(cited) > 25 and all(src and set(src) <= set(LIB[s]) for _, _, src in cited)
    assert set(c["source_ids"]) == {i for _, _, x in cited for i in x} | {i for f in c["urgency"]["findings"] for i in f["sources"]}
    for bad in ("your dog", "your cat", "your horse", "puppy", "kitten", "heartworm", "{{", "}}", "()", "..", "; ;", "clinically validated"):
        assert bad not in t, bad
    leak = LEAK.search(t)
    assert not leak, t[max(0, leak.start() - 60):leak.end() + 40]
    assert "<details open><summary>Sources</summary>" in p


@pytest.mark.parametrize("s", SPECIES)
def test_every_breed_builds_and_is_marked_draft(s):
    m = mod(s, "mapping")
    for row in m.breeds().values():
        want = {"bird": "draft_unverified" if row["breed"] == "Mixed or unknown" else "vet_weight_no_us_source" if row["breed"] in ("Society finch", "Ringneck dove", "Diamond dove") else "source_checked", "hamster": "draft_unverified" if row["breed"] == "Not sure" else "source_checked", "rabbit": "top_weight_checked" if row.get("weight_source") else "draft_unverified"}.get(s, "draft_unverified")
        assert row["review_status"] == want
        if s == "hamster":
            assert all(row[k] in LIB[s] for k in ("lifespan_source", "weight_source", "watch_source")) == (row["breed"] != "Not sure")
        if s == "bird" and row["review_status"] != "draft_unverified":               # every number has a source; Dr. Anil's three weights without a page are marked
            assert row["lifespan_yr"] and row["lifespan_source"] in LIB[s] and row["adult_weight_g"] and row["weight_source"] in LIB[s] and row["weight_url"].startswith("https://") == (row["review_status"] == "source_checked")
        a = with_(s, SPECIES[s][1][0], breed=row["breed"], **({"out_hours": None if row["breed"].endswith("finch") or row["breed"] == "Canary" else 3} if s == "bird" else {}))
        assert not LEAK.search(text(s, build(s, a))), row["breed"]


@pytest.mark.parametrize("s", SPECIES)
def test_random_answers_never_crash(s):
    rnd, inp, u = random.Random(11), mod(s, "inputs"), mod(s, "urgency")
    breeds = [r["breed"] for r in mod(s, "mapping").breeds().values()]
    for _ in range(400):
        a = {"species": SPECIES[s][0]}
        for f in inp.FIELDS[1:]:
            if not inp.visible(f, a) or (not f["required"] and rnd.random() < 0.25):
                continue
            t, o = f["type"], inp.options(f, a)
            if t == "breed": v = rnd.choice(breeds)
            elif f["id"] == "concerns": v = rnd.choice([["None"], ["None"], [rnd.choice([x for x in o if x not in u.SIGNS.emergency])], rnd.sample(o[1:], 2)])
            elif t == "single": v = rnd.choice(o)
            elif t == "multi": v = rnd.sample(o, rnd.randint(1, min(3, len(o))))
            elif t == "number": v = round(rnd.uniform(f["min"], f["max"]), 1)
            elif t == "age": v = {"years": rnd.choice([0, 0, 1, 2, 4, 6, 9]), "months": rnd.randint(0, 11)}
            elif t == "textlist": v = ["Something"]
            else: v = "Sam"
            a[f["id"]] = v
        r = build(s, a)
        leak = LEAK.search(text(s, r))
        assert not leak, (text(s, r)[max(0, leak.start() - 80):leak.end() + 40], a)
        if not r["aborted"]:
            assert all(0 <= v["score"] <= 100 for v in r["scores"]["areas"].values())


def test_no_conflicting_advice():
    t = text("rabbit", build("rabbit", load("rabbit", "juniper")))
    assert "alfalfa hay is fine now" in t and "Alfalfa has too much calcium for an adult" not in t
    t = text("guinea-pig", build("guinea-pig", load("guinea-pig", "nutmeg")))
    assert "Never diet a pregnant guinea pig" in t and "Limit for Nutmeg" not in t
    t = text("hamster", build("hamster", load("hamster", "hazel")))
    assert "Don't diet her" in t and "Changing from seeds" not in t and "Leave the nest alone" not in t and "Clean the cage a few days before" in t
    t = text("bird", build("bird", with_("bird", "captain", body_condition="Very thin")))
    assert "This is not the time to switch to pellets" in t and "Changing from seeds to pellets" not in t


# ---------------- horse did not change ----------------
HORSE = {"biscuit": "5f32d39b627ec73a", "duke": "f68da453562fb504", "pip": "64d4230fd165734e", "rusty": "49780faee8a8b83b", "storm": "19f00af72331c11f", "willow": "32673b396e57c0f4"}


@pytest.mark.parametrize("name", HORSE)
def test_horse_content_is_identical(name):
    """A fingerprint of everything the horse report says, not of its look. Renewed on 31 Dec 2026, when internal wording left the reports. Dog and cat are checked in test_horse.py."""
    from engine.horse import report
    build("bird", load("bird", "kiwi"))
    r = report.build(json.load(open(os.path.join(ROOT, "examples", "horse", name + "-answers.json"), encoding="utf-8")), now=NOW, allow_web=False)
    assert hashlib.sha256(json.dumps(r["content"], sort_keys=True, default=str).encode()).hexdigest()[:16] == HORSE[name]
