"""Dr. Anil's changes to the dog engine: his edits in the Dog v2.1 review and his three guides (22-23 Dec 2026)."""
import csv, html as h, json, os, re
import pytest
from engine.dog import inputs, mapping, report, rubric, scorecard, urgency

EX = os.path.join(os.path.dirname(__file__), "..", "examples", "dog")
load = lambda n: json.load(open(os.path.join(EX, n)))
page = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", report.to_html(r), flags=re.S)))


def milo(**kw):
    a = load("milo-answers.json"); a.update(kw)
    return a


def build(a):
    return report.build(a, allow_web=False)


bands = lambda a: {f["id"]: f["band"] for f in urgency.findings(a, mapping.profile(a))}


# ---------- breed ages ----------
def test_breed_table_follows_his_formulas():
    rows = list(mapping.breed_ages().values())
    assert len(rows) == 120
    for r in rows:
        exact = (int(r["lifespan_min_yr"]) + int(r["lifespan_max_yr"])) / 2 * 0.75
        assert float(r["senior_age_yr"]) == int(exact / 0.5 + 0.5) * 0.5, r["breed"]
        assert mapping.growth_group(float(r["avg_adult_kg"])) == r["growth_class"], r["breed"]
        assert mapping.PUPPY_MONTHS_BY_GROUP[r["growth_class"]] == int(r["puppy_max_months"]), r["breed"]


@pytest.mark.parametrize("breed,puppy,senior", [("Chihuahua", 10, 11.5), ("Golden Retriever", 15, 8.5), ("Great Dane", 24, 6.5), ("Beagle", 12, 9.5), ("Irish Wolfhound", 24, 5.5), ("English Bulldog", 12, 7)])
def test_life_stage_by_breed(breed, puppy, senior):
    st = lambda m: mapping.profile({"breed_type": "Purebred", "breed": breed, "age": {"years": m // 12, "months": m % 12}, "weight": 30})["life_stage"]
    assert st(puppy - 1) == "Puppy" and st(puppy) != "Puppy"
    assert st(int(senior * 12) - 1) != "Senior" and st(int(senior * 12)) == "Senior"


def test_every_breed_in_his_table_can_be_picked_and_reported():
    for r in mapping.breed_ages().values():
        a = milo(breed=r["breed"], weight={"value": float(r["max_adult_lb"]), "unit": "lb"}, body_condition="Ideal")
        res = build(a)
        assert res["profile"]["group"] != "Mixed" and res["profile"]["puppy_until"] == int(r["puppy_max_months"]) or "Poodle" in r["breed"], r["breed"]
        if res["profile"]["generic"]:
            assert "We don't have a reviewed health-risk list" in page(res), r["breed"]


def test_mixed_and_cross_breeds_use_the_size_groups():
    m = mapping.profile({"breed_type": "Mixed / unknown", "size_class": "Giant (over 90 lb)", "age": {"years": 7}})
    assert (m["puppy_until"], m["senior_from"], m["life_stage"]) == (24, 84, "Senior")
    x = mapping.profile({"breed_type": "Crossbreed (known parents)", "breed": "Chihuahua", "breed_secondary": "Great Dane"})
    assert (x["puppy_until"], x["senior_from"]) == (24, 84)        # old answers without a size: the bigger parent, never the average
    # Dr. Anil, 28 Dec 2026: never average the parents. The owner picks the grown size, as for mixed breeds.
    f = next(f for f in inputs.FIELDS if f["id"] == "size_class")
    cross = {"breed_type": "Crossbreed (known parents)", "breed": "Chihuahua", "breed_secondary": "Great Dane"}
    assert f["show_if"](cross) and f["required"] and not f["show_if"]({"breed_type": "Purebred", "breed": "Chihuahua"})
    for size in f["options"]:
        c, m = mapping.profile(dict(cross, size_class=size)), mapping.profile({"breed_type": "Mixed / unknown", "size_class": size})
        assert (c["puppy_until"], c["senior_from"], c["size_class"]) == (m["puppy_until"], m["senior_from"], m["size_class"])
        assert "bloat" in c["key_predispositions"].lower()         # health risks still come from both parents


def test_poodle_sizes():
    size = lambda lb: mapping.profile({"breed_type": "Purebred", "breed": "Poodle", "age": {"years": 3}, "weight": lb})["breed"]
    assert [size(x) for x in (4, 6, 10, 15, 40, 70)] == ["Poodle (Toy)"] * 2 + ["Poodle (Miniature)"] * 2 + ["Poodle (Standard)"] * 2


# ---------- body condition and overweight ----------
CHECKS = {1: ("Ribs, spine and hips stand out from a distance", "Bony, with a very sharp waist", "Belly tucks up very sharply"),
          2: ("Ribs easily seen, no fat felt", "Bony, with a very sharp waist", "Belly tucks up very sharply"),
          3: ("Ribs easily felt with no fat, hip bones starting to show", "Very clear waist", "Belly tucks up very sharply"),
          4: ("Ribs easily felt under a thin layer", "Very clear waist", "Belly tucks up"),
          5: ("Ribs easily felt under a thin layer", "Waist easy to see", "Belly tucks up"),
          6: ("Ribs felt with slight extra fat over them", "Waist visible but not prominent", "Slight belly tuck"),
          7: ("Ribs hard to feel", "Waist barely visible or gone", "Slight belly tuck"),
          8: ("Ribs felt only with firm pressure, or not at all", "No waist, broad back", "No belly tuck"),
          9: ("Ribs felt only with firm pressure, or not at all", "No waist, broad back", "Belly hangs or bulges")}


def scored(n, **kw):
    a = milo(**kw); a.pop("body_condition", None)
    a.update(zip(("bcs_ribs", "bcs_waist", "bcs_tuck"), CHECKS[n]))
    return a


def test_three_checks_give_every_score():
    for n in CHECKS:
        assert mapping.bcs(scored(n)) == (n, "checks")


def test_conflicting_or_missing_checks_give_no_score():
    a = scored(5); a["bcs_ribs"] = "Ribs felt only with firm pressure, or not at all"
    assert mapping.bcs(a) == (None, "conflict")
    r = build(a)
    assert "point to different scores" in page(r) and "nutrition" not in r["scores"] and "weight_over" not in r["findings"]
    assert mapping.bcs({"bcs_ribs": "Ribs hard to feel", "bcs_waist": "Not sure", "bcs_tuck": "Not sure"}) == (None, "unknown")
    assert mapping.bcs(dict(a, bcs_vet=6)) == (6, "vet")             # a vet's score wins


@pytest.mark.parametrize("n,pct,ideal,excess", [(6, 10, 27.3, 2.7), (7, 20, 25.0, 5.0), (8, 30, 23.1, 6.9), (9, 40, 21.4, 8.6)])
def test_overweight_table_from_his_guide(n, pct, ideal, excess):
    a = scored(n, weight={"value": 30, "unit": "kg"})
    w = mapping.weight_estimate(a, mapping.profile(a))
    assert w["percent"] == pct and round(w["ideal_lb"] / 2.2046, 1) == ideal and round(w["excess_lb"] / 2.2046, 1) == excess
    assert mapping.kcal_plan(a, mapping.profile(a))["ideal_div"] == pytest.approx(1 + pct / 100) and mapping.kcal_plan(a, mapping.profile(a))["factor"] == 1.0


def test_36_kg_example():
    a = scored(7, weight={"value": 36, "unit": "kg"})
    w = mapping.weight_estimate(a, mapping.profile(a))
    assert round(w["ideal_lb"] / 2.2046) == 30 and round(w["excess_lb"] / 2.2046) == 6


def test_app_rules_first_match_wins():
    pen = lambda a: rubric.weight_penalty(mapping.rubric_answers(a, mapping.profile(a)))
    # 1 unexplained weight loss beats an obese score: U3, one penalty, no weight-loss target
    a = scored(8, concerns=["Losing weight"])
    assert "weight_over" not in bands(a) and bands(a)["concern_u3"] == "U3" and pen(a) == rubric.LOSING_WEIGHT_PEN and mapping.weight_estimate(a, mapping.profile(a)) is None
    assert build(a)["scores"]["nutrition_none"] == "losing_weight"
    # 2 growing puppy: no formula (a 14-month Golden is still growing)
    a = scored(7, age={"years": 1, "months": 2})
    assert mapping.weight_estimate(a, mapping.profile(a)) is None and not mapping.kcal_plan(a, mapping.profile(a)).get("loss")
    # 3 pregnant or nursing: not assessed, no penalty
    a = scored(8, sex="Female", spay_neuter="Not Spayed / Neutered", pregnant=["Pregnant or might be"])
    assert not {"weight_over", "weight_underweight", "weight_recheck"} & set(bands(a)) and pen(a) == 0
    # 5, 6, 7
    assert bands(scored(3))["weight_underweight"] == "U3" and bands(scored(9))["weight_over"] == "U4" and bands(scored(6))["weight_over"] == "U4"
    assert "set the target weight" in page(build(scored(8)))
    # 8 only at a score of 4-5, and never a penalty or a calorie change
    a = scored(5, weight={"value": 95, "unit": "lb"})
    assert bands(a)["weight_recheck"] == "U5" and pen(a) == 0 and "loss" not in mapping.kcal_plan(a, mapping.profile(a))
    assert "weight_recheck" not in bands(scored(7, weight={"value": 95, "unit": "lb"}))
    # 9
    assert not {"weight_over", "weight_underweight", "weight_recheck"} & set(bands(scored(5, weight={"value": 65, "unit": "lb"})))


def test_owner_scores_are_labelled():
    assert "owner-estimated" in page(build(scored(7))) and "vet-scored" in page(build(milo(bcs_vet=7)))


def test_no_senior_factor_on_a_weight_loss_plan():
    a = scored(7, age={"years": 10})
    assert mapping.kcal_plan(a, mapping.profile(a))["factor"] == 1.0


# ---------- emergencies ----------
def test_his_added_words_stop_the_assessment():
    for t in ("she has labored breathing", "he fainted twice", "eyes rolled back while shaking", "ate rat bait", "ate some cocoa powder", "swallowed a fishhook", "stopped urinating",
              "left inside a hot car", "stomach twisted", "eyeball hanging out", "drank chemicals", "got into the coffee grounds"):
        assert urgency.text_emergencies(t), t


def test_words_that_should_not_stop_it():
    for t in ("our chocolate Lab is itchy", "never fainted", "no bleach in the house", "repeatedly visiting the litter box", "belly feels like a drum"):
        assert not urgency.text_emergencies(t), t


def test_parvo_rules():
    adult = lambda **k: bands(milo(**k)).get("parvo_risk")
    assert adult(vac_dapp="Overdue", concerns=["Vomiting", "Low energy"]) == "U1"
    assert adult(vac_dapp="Overdue", concerns=["Vomiting"]) is None
    assert adult(vac_dapp="Up to date", concerns=["Vomiting", "Low energy"]) is None
    pup = dict(age={"years": 0, "months": 5}, vac_dapp="Up to date")
    assert adult(**pup, concerns=["Vomiting", "Diarrhea"]) == "U1" and adult(**pup, concerns=["Vomiting"]) is None
    assert adult(age={"years": 0, "months": 9}, vac_dapp="Up to date", concerns=["Diarrhea", "Not eating"]) == "U1"


def test_tiny_puppy_low_blood_sugar():
    coco = load("coco-answers.json")
    assert urgency.TINY_PUPPY in urgency.concerns_for(coco) and urgency.TINY_PUPPY not in urgency.concerns_for(milo())
    assert "3-4 small meals a day" in page(build(coco))
    assert build(dict(coco, concerns=[urgency.TINY_PUPPY]))["aborted"] and build(dict(coco, concerns=["Weak or wobbly"]))["aborted"]


def test_merck_signs():
    for x in urgency.MERCK_U1:
        assert build(milo(concerns=[x]))["aborted"], x
    for x in urgency.MERCK_U2:
        assert bands(milo(concerns=[x]))["merck_u2"] == "U2"


# ---------- heat, pregnancy, nursing ----------
STATE = {"heat": "In heat (estrus)", "pregnant": "Pregnant or might be", "nursing": "Nursing puppies"}
girl = lambda *st, **k: milo(sex="Female", spay_neuter="Not Spayed / Neutered", pregnant=[STATE[s] for s in st] or ["No"], **k)


def test_question_takes_more_than_one_answer_and_old_files_still_work():
    f = next(x for x in inputs.FIELDS if x["id"] == "pregnant")
    assert f["type"] == "multi"
    assert mapping.repro_states(girl("nursing", "heat")) == ["nursing", "heat"] and mapping.repro_states(girl()) == []
    assert mapping.repro({"pregnant": "In heat (spotting blood)"}) == "heat" and mapping.repro({"pregnant": "Pregnant or might be"}) == "pregnant"


def test_only_the_ticked_sections_show():
    for st in STATE:
        t = page(build(girl(st)))
        for other in STATE:
            assert (scorecard.REPRO_CARE[other]["title"].format(name="Milo") in t) == (other == st)
    assert not any(scorecard.REPRO_CARE[s]["title"].format(name="Milo") in page(build(girl())) for s in STATE)


def test_report_tables_and_urgency_bands_agree():
    band = {scorecard.GO: "U1", scorecard.TODAY: "U2", scorecard.BOOK: "U3"}
    n = {"heat": {"U1": 1, "U2": 3, "U3": 1}, "pregnant": {"U1": 5, "U2": 3}, "nursing": {"U1": 3, "U2": 6}}      # rows in his three tables
    for st, d in scorecard.REPRO_CARE.items():
        got = {}
        for _, w in d["vet"]:
            got[band[w]] = got.get(band[w], 0) + 1
        assert got == n[st], st
    for sign, (b, states) in urgency.REPRO_SIGNS.items():
        for st in states:
            a = girl(st, concerns=[sign])
            assert sign in urgency.concerns_for(a) and urgency.findings(a, mapping.profile(a))[0]["band"] == b, (sign, st)


def test_signs_that_become_same_day():
    top = lambda a: urgency.findings(a, mapping.profile(a))[0]["band"]
    for st in STATE:
        assert top(girl(st, concerns=["Not eating"])) == "U2"
    assert top(girl("heat", concerns=["Drinking more"])) == "U2" and top(girl(concerns=["Drinking more"])) == "U3"


def test_old_pregnancy_wording_is_gone():
    t = page(build(girl("pregnant"))) + page(build(girl("nursing"))) + page(build(girl("heat")))
    for x in ("strains hard for an hour", "about 3 weeks", "Free-feed", "6-8 weeks"):
        assert x not in t


# ---------- other answers ----------
def test_no_antlers_and_no_omega3_amounts_anywhere():
    for a in (milo(), load("coco-answers.json"), load("pugsley-answers.json"), load("rex-answers.json"), milo(concerns=["Limping"])):
        t = page(build(a))
        assert "split antler" not in t.lower() and "Avoid antlers, bones, hooves" in t and not re.search(r"\d mg a day", t)


def test_spay_neuter_age_by_breed():
    def t(b, sex):
        return page(build(milo(breed=b, sex=sex, spay_neuter="Not Spayed / Neutered", pregnant=["No"])))
    assert "Labrador Retrievers specifically (UC Davis)" in t("Labrador Retriever", "Male") and "suggest 6 months for this breed" in t("Labrador Retriever", "Male")
    assert "suggest 12 months for this breed" in t("Labrador Retriever", "Female") and "suggest 24 months" in t("German Shepherd Dog", "Female")
    assert "did not cover French Bulldogs" in t("French Bulldog", "Male")
    assert "Leave intact" in t("Golden Retriever", "Female")


def test_reported_concerns_cost_points_but_not_all_do():
    med = lambda **k: build(milo(**k))["scores"]["areas"]["medical"]["score"]
    base = med()
    assert med(concerns=["Itching or hair loss"]) == base and med(concerns=["Vomiting"]) == base and med(concerns=["Sneezing or runny nose"]) == base
    assert med(concerns=["A lump"]) == base - 4 and med(concerns=["Wound or bleeding"]) == base - 8
    assert med(concerns=["Wound or bleeding", "Straining to pee", "A lump", "Hasn't eaten anything in 24 hours"]) == base - urgency.CONCERN_CAP


def test_phone_version_has_one_screen_for_each_area():
    from engine import render
    html = render.render(build(milo())["content"], "mobile")
    assert re.findall(r"<div class='page' id='(\w+)'", html) == ["overview", "medical", "nutritional", "activity", "behavioral", "hygiene"]
    assert "<script" not in html and html.count("What you told us") == 5


def test_active_cancer_basic_version():
    """Dr. Anil, 28 Dec 2026: follow the vet's or oncologist's plan; no weight-loss target, calorie number or diet change."""
    options = next(f for f in inputs.FIELDS if f["id"] == "conditions")["options"]
    assert mapping.CANCER_NOW in options and "Cancer history" in options
    a = milo(conditions=[mapping.CANCER_NOW])
    r, before = build(a), build(milo(conditions=["Cancer history"]))
    t = page(r)
    assert "Follow the plan from your vet or oncologist first" in t and "Follow the plan from your vet or oncologist first" not in page(before)
    assert r["scores"]["nutrition_none"] == "cancer" and "nutrition" not in r["scores"]
    for words in ("ideal weight is about", "is already a weight-loss target", "lose his extra pounds", "weight-loss plan", "Weigh-in: every 2-4 weeks", "while he loses weight", "kcal a day", "Pick a food from the list", "should lose weight", "Turkey & pumpkin"):
        assert words not in t, words
    assert "weight_over" not in [f["id"] for f in r["content"]["urgency"]["findings"]] and r["scores"]["areas"]["nutritional"]["score"] >= before["scores"]["areas"]["nutritional"]["score"]
    assert build(milo(conditions=["Cancer history"]))["scores"] == before["scores"]
    thin = build(milo(conditions=[mapping.CANCER_NOW], bcs_vet=2))
    assert "weight_underweight" in [f["id"] for f in thin["content"]["urgency"]["findings"]]      # losing condition still needs a vet
    losing = build(milo(conditions=[mapping.CANCER_NOW], concerns=["Losing weight"]))
    assert "concern_u3" in [f["id"] for f in losing["content"]["urgency"]["findings"]]


def test_whole_questionnaire_runs(monkeypatch, capsys):
    """Walk the real questionnaire: a nursing female (body condition not asked) and a male (three checks asked)."""
    from engine import intake
    def walk(sex, repro=None):
        asked, real = [], intake.ask_field
        fixed = {"pet_name": "Bella", "breed_type": "Purebred", "breed": "Labrador Retriever", "age": {"years": 3, "months": 0}, "sex": sex, "spay_neuter": "Not Spayed / Neutered",
                 "pregnant": repro, "weight": {"value": 70, "unit": "lb"}, "concerns": ["None"], "food_units": "cups/day", "food_quantity": 3}
        def ask(f, a):
            asked.append(f["id"])
            o = inputs.options(f, a)
            return fixed[f["id"]] if f["id"] in fixed else (o[0] if f["type"] == "single" else [o[0]]) if f["required"] else None
        monkeypatch.setattr(intake, "ask_field", ask)
        a = intake.run("dog"); monkeypatch.setattr(intake, "ask_field", real)
        return asked, a
    asked, a = walk("Female", ["Nursing puppies", "In heat (estrus)"])
    assert asked.index("sex") < asked.index("spay_neuter") < asked.index("pregnant") < asked.index("weight") and not [x for x in asked if x.startswith("bcs")]
    assert "will be adjusted for this" in capsys.readouterr().out and not build(a)["aborted"]
    asked, a = walk("Male")
    assert "pregnant" not in asked and [x for x in asked if x.startswith("bcs")] == ["bcs_vet", "bcs_ribs", "bcs_waist", "bcs_tuck"]
    build(a)


# ---------- decisions of 23 December 2026 (evening) ----------
GIRL = dict(sex="Female", spay_neuter="Not Spayed / Neutered", pregnant=["No"])


def test_recent_heat_question_is_asked_only_when_it_applies():
    f = next(f for f in inputs.FIELDS if f["id"] == "recent_heat")
    base = {"sex": "Female", "spay_neuter": "Not Spayed / Neutered", "age": {"years": 3, "months": 0}}
    assert f["show_if"](dict(base, pregnant=["No"])) and f["show_if"](base)
    assert not f["show_if"](dict(base, pregnant=["In heat (estrus)"])) and not f["show_if"](dict(base, pregnant=["Nursing puppies"]))
    assert not f["show_if"](dict(base, spay_neuter="Spayed / Neutered")) and not f["show_if"](dict(base, sex="Male")) and not f["show_if"](dict(base, age={"years": 0, "months": 4}))
    ids = [x["id"] for x in inputs.FIELDS]
    assert ids.index("recent_heat") == ids.index("pregnant") + 1


@pytest.mark.parametrize("change", [{"concerns": ["Vomiting"]}, {"concerns": ["Drinking more"]}, {"concerns": ["Not eating"]}, {"concerns": ["None"], "appetite": "Decreased"}])
def test_signs_after_heat_need_a_vet_the_same_day(change):
    a = milo(**GIRL, recent_heat="Yes", **change)
    assert bands(a)["after_heat_u2"] == "U2" and "rf_05_not_eating_dog" not in bands(a) and "concern_u3" not in bands(a)
    for other in ("No", "Not sure", None):
        assert "after_heat_u2" not in bands(dict(a, recent_heat=other))
    assert "after_heat_u2" not in bands(dict(a, spay_neuter="Spayed / Neutered")) and "after_heat_u2" not in bands(dict(a, sex="Male"))


def test_after_heat_advice_and_emergencies():
    t = page(build(milo(**GIRL, recent_heat="Yes", concerns=["None"])))
    assert "was in heat in the last two months" in t and "Caring for" not in t
    assert "was in heat in the last two months" not in page(build(milo(**GIRL, recent_heat="No", concerns=["None"])))
    assert build(milo(**GIRL, recent_heat="Yes", concerns=[urgency.DISCHARGE, "Vomiting"]))["aborted"]


def test_no_tips_by_sign_and_no_read_status_in_the_dog_report():
    t = page(build(milo(concerns=["Overheated: panting, limp or stretched out"])))
    assert "out of the sun" not in t and "Call the emergency clinic on the way" in t
    assert "read status" not in page(build(milo())) and "not yet read" not in page(build(milo()))


def test_dog_sources_are_us_or_used_in_the_us():
    lib = list(csv.DictReader(open(os.path.join(os.path.dirname(__file__), "..", "engine", "dog", "data", "reference-library.csv"), encoding="utf-8")))
    assert len(lib) == 36 and not [r["id"] for r in lib if any(x in r["url"] for x in (".co.uk", ".org.uk", ".ac.uk", ".be", "ca.idexx"))]


# ---------- decisions of 24 December 2026: medicine words, German Shepherd MDR1 ----------
from engine import intake


@pytest.mark.parametrize("text", ["painkillers", "human medication", "on painkillers for arthritis", "swallowed a tablet", "given human medication", "ate his medicine with breakfast"])
def test_medicine_words_ask_first_and_stop_unless_prescribed(text):
    f = next(f for f in inputs.FIELDS if f["id"] == "med_check")
    assert f["show_if"]({"concerns_other": text}) and f["required"]
    a = milo(concerns=["None"], concerns_other=text)
    assert build(a)["aborted"]                                      # never answered: stay on the safe side
    assert build(dict(a, med_check="Ate it by accident"))["aborted"] and build(dict(a, med_check="Not sure"))["aborted"]
    assert not build(dict(a, med_check="Our vet prescribed it"))["aborted"]
    b = milo(concerns=["None"], condition_notes=text)
    assert build(b)["aborted"] and not build(dict(b, med_check_notes="Our vet prescribed it"))["aborted"]


@pytest.mark.parametrize("text", ["he ate ibuprofen", "swallowed tylenol", "drank antifreeze, antifreeze is gone", "ate chocolate", "got into my pills", "chewed a pill bottle"])
def test_named_poisons_and_clear_accidents_stop_without_a_question(text):
    f = next(f for f in inputs.FIELDS if f["id"] == "med_check")
    assert not f["show_if"]({"concerns_other": text}) or "ibuprofen" in text
    assert build(milo(concerns=["None"], concerns_other=text))["aborted"]


def test_prescribed_never_hides_a_real_poison():
    assert build(milo(concerns=["None"], concerns_other="on painkillers and ate chocolate", med_check="Our vet prescribed it"))["aborted"]


@pytest.mark.parametrize("text", ["no painkillers", "not on any painkillers", "a bit sleepy", "ate dinner late"])
def test_ordinary_text_gets_no_question(text):
    assert not urgency.med_pending({"concerns_other": text}, "concerns_other") and not build(milo(concerns=["None"], concerns_other=text))["aborted"]


@pytest.mark.parametrize("pick,stops", [("1", True), ("2", False), ("3", True)])
def test_the_questionnaire_asks_before_it_stops(monkeypatch, capsys, pick, stops):
    seen = []

    def fake(f, a):
        seen.append(f["id"])
        if f["id"] == "concerns_other":
            return "painkillers"
        if f["id"] == "med_check":
            return f["options"][int(pick) - 1]
        return milo().get(f["id"]) if f["id"] != "concerns" else ["None"]
    monkeypatch.setattr(intake, "ask_field", fake)
    a = intake.run("Dog")
    assert "med_check" in seen and bool(a.get("_aborted")) == stops and ("diet_type" in seen) == (not stops)


def test_german_shepherd_mdr1_card():
    gsd = milo(breed="German Shepherd Dog", weight={"value": 75, "unit": "lb"})
    assert mapping.profile(gsd)["mdr1_risk"] == "yes" and "MDR1" in page(build(gsd))
    assert mapping.profile(dict(gsd, breed="German Shepherd"))["mdr1_risk"] == "yes"


# ---------- Dog v2.2 final: family pet guide, MDR1 table, typed "not" (24-25 December 2026) ----------
def test_breed_guide_covers_119_breeds_and_reads_cleanly():
    g = mapping.breed_health()
    assert len(g) == 119 and [r["breed"] for r in mapping.breed_ages().values() if r["breed"].lower() not in g] == ["Affenpinscher"]
    for r in mapping.breed_ages().values():
        t = page(build(milo(breed=r["breed"])))
        assert ("Things to watch for in" in t) == (r["breed"] != "Affenpinscher"), r["breed"]
        assert not re.search(r"laboured|tumours|anaes|anaem|MDR1 tab|unconfirmed|for puppies;|at yearly visit", t), r["breed"]


def test_milo_breed_card():
    t = page(build(milo()))
    assert "Things to watch for in Golden Retrievers: blood vessel cancer; lymphoma; hip and elbow dysplasia; aortic stenosis (heart); hypothyroidism; skin allergy; retinal atrophy." in t
    assert "a prediction for Milo" in t and "Extra cancer checks from middle age." in t and "Fainting or labored breathing: emergency." in t


@pytest.mark.parametrize("breed,common", [("Collie", "70%"), ("Whippet", "50-65% of long-haired"), ("Australian Shepherd", "50%"), ("Miniature American Shepherd", "50%"), ("Shetland Sheepdog", "15%"),
                                          ("German Shepherd", "10%"), ("Old English Sheepdog", "5%"), ("Border Collie", "Under 5%"), ("Belgian Malinois", "not confirmed")])
def test_mdr1_table(breed, common):
    t = page(build(milo(breed=breed)))
    assert common in t and "loperamide" in t and "Don't stop heartworm prevention" in t


def test_mdr1_crosses_mixed_and_others():
    assert "10% of herding-breed crosses" in page(build(milo(breed="Border Collie", breed_secondary="Beagle")))
    assert "Medicine sensitivity" not in page(build(milo(breed="Beagle")))


def test_only_named_joint_problems_flag_the_joints_card():
    assert not mapping.is_joint_risk({"key_predispositions": "kidney dysplasia; bloat"}) and mapping.is_joint_risk({"key_predispositions": "kneecap slipping"})
    assert mapping.joints_to_check("kneecap slipping; dental disease") == "kneecaps"


@pytest.mark.parametrize("text,stops", [("not eating and collapsed", True), ("he is not well, seizure", True), ("no seizures since last year", False), ("has not collapsed", False), ("never had a seizure", False)])
def test_a_not_only_hides_its_own_word(text, stops):
    assert build(milo(concerns_other=text))["aborted"] == stops


# ---------- Dr. Anil's answers of 28 December 2026: judge the context of a medicine word ----------
@pytest.mark.parametrize("text,kind", [
    ("My dog is taking prescribed painkillers.", "ok"), ("My vet prescribed human medication.", "ok"), ("My dog ate human painkillers.", "stop"),
    ("My dog accidentally swallowed medication.", "stop"), ("My dog received an overdose of prescribed medication.", "stop"), ("painkillers", "ask"), ("human medication", "ask"),
    ("too much of his heart medicine", "stop"), ("he had too many pills", "stop"), ("double dose of his tablets", "stop"), ("he ate my pills", "stop"), ("ate my wife's prescribed painkillers", "stop"),
    ("I gave him human medicine", "stop"), ("on painkillers, not prescribed", "ask"), ("my dog ate a pill the vet prescribed", "ask"), ("I was prescribed painkillers and some are missing", "ask"),
    ("sleeps too much since his medicine", None), ("no overdose", None), ("not on painkillers", None)])
def test_medicine_words_are_read_in_context(text, kind):
    assert urgency.med_context(text)[0] == kind
    for field, check in urgency.MED_FIELDS.items():
        a = milo(concerns=["None"], **{field: text})
        assert build(a)["aborted"] == (kind in ("stop", "ask")) and urgency.med_pending(a, field) == (kind == "ask")
        assert build(dict(a, **{check: urgency.MED_OK}))["aborted"] == (kind == "stop")


def test_named_painkiller_given_is_an_emergency():
    assert build(milo(concerns=["None"], concerns_other="I gave my dog ibuprofen."))["aborted"]
    assert build(milo(concerns=["None"], concerns_other="on prescribed painkillers and collapsed"))["aborted"]
