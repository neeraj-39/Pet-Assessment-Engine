import json, os
from engine.dog import report, mapping, rules

EX = os.path.join(os.path.dirname(__file__), "..", "examples", "dog")
load = lambda n: json.load(open(os.path.join(EX, n)))


def test_milo_regression():
    # Milo was 73 before the Clinical Review v1.2 calories: overweight dogs now get 1.0 x resting energy at ideal weight,
    # so his 3.5 cups (1,242 kcal) is 53% over the meal target and costs 8 nutrition points.
    r = report.build(load("milo-answers.json"))
    s = r["scores"]
    assert s["overall"] == 71 and s["peer_overall"] == 87 and s["biggest_gap_area"] == "nutritional"
    assert {k: v["score"] for k, v in s["areas"].items()} == {"medical": 78, "nutritional": 64, "activity": 65, "behavioral": 80, "hygiene": 70}
    n = s["nutrition"]
    assert (n["ideal_weight_lb"], n["rer_kcal"], n["kcal_factor"], n["total_kcal"], n["range_low"], n["range_high"], n["meal_kcal"], n["treat_kcal"]) == (66, 900, 1.0, 900, 720, 1080, 810, 90)
    assert r["content"]["urgency"]["verdict"]["band"] == "U4"
    assert "<html" in report.to_html(r)


def test_concerns_and_pregnancy():
    r = report.build(load("rosie-answers.json"))
    assert r["content"]["urgency"]["verdict"] == {"band": "U2", "label": "See a vet today (in-person or tele-advisory)"}
    assert "N01" not in r["rules_fired"] and "M15" in r["rules_fired"] and r["scores"].get("nutrition_none") == "pregnant"


def test_u1_aborts_assessment():
    for change in ({"concerns": ["Seizure"]}, {"urgent_signs": ["Trouble breathing"]}, {"concerns": ["Retching with a swollen belly"]}):
        a = load("milo-answers.json"); a.update(change)
        r = report.build(a)
        assert r["aborted"] and r["scores"] is None
        html = report.to_html(r)
        assert "needs an emergency vet now" in html and "Don't wait to see if it improves" in html
        assert "aborted" not in html.lower() and "if this is the case" not in html.lower() and "Overall Care Score" not in html
        assert r["content"]["status"] == "assessment_aborted_emergency"


def test_open_question_rules():
    a = load("milo-answers.json"); a.update(age={"years": 0, "months": 4}, vac_dapp="Not sure", concerns=["Diarrhea"])
    assert report.build(a)["rules_fired"] == ["parvo_risk"]
    a["vac_dapp"] = "Up to date"
    assert not report.build(a)["aborted"]
    a = load("milo-answers.json"); a.update(sex="Female", spay_neuter="Not Spayed / Neutered", concerns=["Discharge from the vulva"])
    assert report.build(a)["content"]["urgency"]["verdict"]["band"] == "U2"
    a["concerns"].append("Low energy")
    assert report.build(a)["aborted"]


def test_care_plan():
    a = load("milo-answers.json"); a.update(body_condition="Ideal", concerns=["Limping"], medications=["Heartgard Plus", "Warfarin"])
    cards = {c["title"]: [r[1] for r in c["table"]["rows"]] for c in report.build(a)["content"]["careplan"]["cards"]}
    assert "Foods to avoid" in cards and "The 51-100 lb chew" in cards["Preventive care"]
    assert "Ask your vet" in cards["Supplements"] and "Ask your vet first" in cards["Supplements"] and not any("mg a day" in x for x in cards["Supplements"])   # no omega-3 amounts (Dr. Anil)
    a["diet_type"] = ["Prescription"]
    cards = {c["title"]: [r[1] for r in c["table"]["rows"]] for c in report.build(a)["content"]["careplan"]["cards"]}
    assert cards["Daily calorie target"] == ["No number shown"] and "Ask your vet" not in cards["Supplements"]


def test_kg_and_mixed():
    a = {"pet_name": "X", "breed_type": "Mixed / unknown", "size_class": "Small (under 20 lb)", "age": {"years": 1}, "sex": "Male", "weight": {"value": 5, "unit": "kg"}}
    p = mapping.profile(a)
    assert p["size_class"] == "small" and p["weight_lb"] == 11.0
    report.build(a)


def test_rule_ids_unique():
    ids = [r["id"] for r in rules.RULES]
    assert len(ids) == len(set(ids))


def test_food_lookup_and_overfeeding():
    a = load("milo-answers.json")
    a["food_product"] = "large breed"
    r = report.build(a)
    assert r["scores"]["nutrition"]["kcal_fed"] == 1242 and r["scores"]["areas"]["nutritional"]["score"] == 64
    a["food_quantity"] = 2.5   # 888 kcal, within 15% of the 810 kcal meal target -> no feeding penalty
    r = report.build(a)
    assert r["scores"]["areas"]["nutritional"]["score"] == 72 and r["scores"]["overall"] == 73


def test_food_stage_mismatch():
    a = load("milo-answers.json"); a["food_product"] = "Life Protection Formula Chicken & Brown Rice Puppy"
    r = report.build(a, allow_web=False)
    assert "N08" in r["rules_fired"] and r["scores"]["areas"]["nutritional"]["score"] == 59


def test_ambiguous_and_unknown_food_not_scored(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    a = load("milo-answers.json"); a["food_product"] = "chicken rice formula for adult dog"
    r = report.build(a)
    assert "nutritional" not in r["scores"]["areas"] and r["scores"]["areas_used"] == "4 of 5"
    assert "more than one recipe" in r["content"]["pet"]["notes"][0]
    a["food_brand"], a["food_product"] = "Acme", "Unknown Kibble"
    assert "nutritional" not in report.build(a)["scores"]["areas"]
    a.pop("food_brand"); a.pop("food_product")
    assert "not given" in report.build(a)["content"]["pet"]["notes"][0] or "were given" in report.build(a)["content"]["pet"]["notes"][0]


def test_web_lookup_is_saved(monkeypatch, tmp_path):
    import shutil
    from engine.dog import food_lookup
    cat = tmp_path / "food.csv"; shutil.copy(food_lookup.CATALOG, cat)
    monkeypatch.setattr(food_lookup, "CATALOG", str(cat))
    monkeypatch.setattr(food_lookup.mapping, "food_catalog", lambda: list(__import__("csv").DictReader(open(cat))))
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    fake = {"content": [{"type": "text", "text": '{"found": true, "product": "Acme Adult Lamb", "variant": "", "kcal_per_cup": 400, "kcal_per_kg": 3800, "kcal_per_can": null, "aafco_life_stage": "Adult maintenance", "source": "https://example.com/acme", "source_type": "manufacturer"}'}]}
    class R:
        def __enter__(s): return s
        def __exit__(s, *x): pass
        def read(s): return __import__("json").dumps(fake).encode()
    monkeypatch.setattr(food_lookup.urllib.request, "urlopen", lambda *a, **k: R())
    row, status, _ = food_lookup.resolve("Acme", "Adult Lamb")
    assert status == "web" and row["kcal_per_cup"] == 400
    row, status, _ = food_lookup.resolve("Acme", "Acme Adult Lamb")
    assert status == "catalog" and float(row["kcal_per_cup"]) == 400


def test_screening_rule():
    r = report.build(load("milo-answers.json"))
    assert "M16" in r["rules_fired"]
    html = report.to_html(r)
    assert "SNAP 4Dx Plus" in html and "priority for Milo" in html


def test_every_app_breed_resolves():
    """Every dog breed in the app's species-and-breeds list must map to its own breed row, not fall back to Mixed."""
    names = [n.strip() for n in open(os.path.join(os.path.dirname(__file__), "app_dog_breeds.txt")) if n.strip()]
    assert len(names) == 46
    for n in names:
        p = mapping.profile({"breed_type": "Purebred", "breed": n, "age": {"years": 3}, "weight": {"value": 50, "unit": "lb"}})
        assert p["group"] != "Mixed", n
    assert mapping.profile({"breed_type": "Purebred", "breed": "Poodle", "age": {"years": 3}, "weight": {"value": 6, "unit": "lb"}})["breed"] == "Poodle (Toy)"
    assert mapping.profile({"breed_type": "Purebred", "breed": "Poodle", "age": {"years": 3}, "weight": {"value": 55, "unit": "lb"}})["breed"] == "Poodle (Standard)"
    m = mapping.profile({"breed_type": "Mixed / unknown", "breed": "Mixed or unknown", "size_class": "Small (under 20 lb)"})
    assert m["display_breed"] == "Mixed breed"


def test_small_dog_joints_and_rounding():
    a = load("milo-answers.json")
    a.update(breed="Chihuahua", weight={"value": 2, "unit": "lb"}, age={"years": 0, "months": 3}, body_condition="Ideal", joint_plan=None)
    r = report.build(a, allow_web=False)
    txt = report.to_html(r)
    assert "check his kneecaps" in txt and "hips and elbows" not in txt
    n = r["scores"]["nutrition"]
    assert (n["rer_kcal"], n["total_kcal"], n["per_meal_kcal"], n["meals_per_day"]) == (65, 195, 44, 4)   # tiny puppy under 4 months: 4 small meals (Dr. Anil)
    a.update(breed="Labrador Retriever", weight={"value": 70, "unit": "lb"}, age={"years": 4})
    assert "hips, elbows and knee ligaments" in report.to_html(report.build(a, allow_web=False))


def test_free_text_emergencies():
    from engine.dog import urgency
    hits = lambda t: [c for c, _ in urgency.text_emergencies(t)]
    assert hits("He is not breathing properly") == ["Breathing fast, hard or noisy"]
    assert hits("she had a seizure this morning") == ["Seizure"]
    assert hits("no seizures since last year") == []
    assert hits("ate a whole bar of chocolate an hour ago") == ["Ate something harmful"]
    assert hits("itchy ears and a bit smelly") == []
    assert hits("Got hit by a car yesterday, limping") == ["Hit by a car, fell, or attacked by an animal"]
    for field in ("concerns_other", "condition_notes"):
        a = load("milo-answers.json"); a[field] = "my dog collapsed and is unresponsive"
        r = report.build(a)
        assert r["aborted"] and "Milo needs an emergency vet now" in report.to_html(r)
        assert 'You wrote: &quot;my dog collapsed and is unresponsive&quot;' in report.to_html(r) or 'You wrote: "my dog collapsed and is unresponsive"' in report.to_html(r)
    a = load("milo-answers.json"); a["concerns_other"] = "a bit itchy lately"
    assert not report.build(a)["aborted"]


def test_prescription_diet_type():
    a = load("milo-answers.json"); a.update(diet_type=["Prescription"], rx_diet_type="Kidney (renal)")
    r = report.build(a, allow_web=False)
    rows = [x for cd in r["content"]["careplan"]["cards"] if cd["title"] == "Daily calorie target" for x in cd["table"]["rows"]]
    assert "kidney prescription diet" in rows[0][2]


# ---------- Reference scorecard layout (Abhishek's "Dog sample health scorecard", 20 Dec 2026) ----------
from engine.dog import scorecard

VARIANTS = {
    "milo": {},
    "puppy_chihuahua": dict(pet_name="Coco", breed="Chihuahua", age={"years": 0, "months": 4}, weight={"value": 3, "unit": "lb"}, sex="Female",
                            spay_neuter="Not Spayed / Neutered", food_product="Life Protection Formula Chicken & Brown Rice Puppy", food_quantity=0.5,
                            body_condition="Ideal", ear_shape="Upright", coat_type="Short", lifestyle=["Indoor only"]),
    "senior_pug_rx": dict(pet_name="Pugsley", breed="Pug", age={"years": 11, "months": 0}, weight={"value": 22, "unit": "lb"}, body_condition="Obese",
                          diet_type=["Prescription"], rx_diet_type="Weight management", food_brand=None, food_product=None, coat_type="Short"),
    "pregnant_lab": dict(pet_name="Daisy", breed="Labrador Retriever", sex="Female", spay_neuter="Not Spayed / Neutered", pregnant="Pregnant or might be", body_condition="Ideal"),
    "mixed_rescue": dict(pet_name="Rex", breed_type="Mixed / unknown", breed=None, size_class="Medium (20-50 lb)", weight={"value": 40, "unit": "lb"},
                         coat_type="Curly (poodle-type)", heartworm="No", flea_tick="No", lifestyle=["Shelter/rescue origin"], food_brand=None, food_product=None),
}


def variant(name):
    a = load("milo-answers.json")
    for k, v in VARIANTS[name].items():
        a.pop(k, None) if v is None else a.__setitem__(k, v)
    r = report.build(a, allow_web=False)
    return r, report.to_html(r)


def test_reference_sections_never_disappear():
    """Step 4: lock the non-negotiable sections of the reference scorecard for very different dogs."""
    import html as h
    for name in VARIANTS:
        r, page = variant(name)
        page = h.unescape(page)
        missing = [t for ts in scorecard.REQUIRED.values() for t in ts if t not in page]
        assert not missing, (name, missing)
        for k in ("medical", "nutritional", "activity", "behavioral", "hygiene"):
            assert page.count("What you told us") == 5 and page.count("Something specific going on?") == 5, name


def test_reference_layout_details():
    import html as h
    r, page = variant("milo")
    page = h.unescape(page)
    assert "class='dot" not in page and "pending legal review" not in page          # dots and legend removed for now
    assert "Before you read this report" in page                                    # disclaimer
    assert page.index("What you told us") < page.index("Why: Heartworm")            # what you told us, then our recommendation
    assert "Puppy series" not in page                                               # adult: no puppy column
    assert "Golden Retrievers specifically (UC Davis, 2020)" in page
    assert "<b>2¼</b> cups (221 g)" in page and "**" not in page                    # 810 kcal of Hill's at 363 kcal/cup
    for brand in ("Hill's Science Diet", "The Farmer's Dog", "Blue Buffalo", "Royal Canin"):
        assert brand in page
    r, page = variant("puppy_chihuahua")
    page = h.unescape(page)
    assert "Puppy series" in page and "Kneecap that slips" in page and "Avoid antlers" in page and "split antler" not in page.lower()
    r, page = variant("senior_pug_rx")
    assert "on a prescription diet, so feed the amount your vet set" in h.unescape(page)


def test_alternate_scorecard_additions():
    # Items taken from the alternate sample scorecard (Dec 21): NASC seal line, pyometra figure for intact females,
    # reminder tags, and the study behind a claim in the source list.
    milo = report.to_html(report.build(load("milo-answers.json")))
    assert "NASC quality seal" in milo and "Monthly preventive reminder tags" in milo and "Egenvall" not in milo and "Kealy et al. 2002, JAVMA" in milo
    coco = report.to_html(report.build(load("coco-answers.json")))
    assert "about 1 in 4 intact females" in coco
    rosie = report.to_html(report.build(load("rosie-answers.json")))  # pregnant: no pyometra line
    assert "about 1 in 4 intact females" not in rosie
