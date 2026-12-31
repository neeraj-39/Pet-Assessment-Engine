"""Horse engine tests. Run with: python3 -m pytest -q tests   (dog and cat tests are separate; the last group here checks their reports did not change)."""
import csv, datetime, glob, hashlib, html as h, json, os, random, re, subprocess, sys
import pytest
from engine import intake, render
from engine.dog import report as dog_report
from engine import __main__ as cli
from engine.cat import report as cat_report
from engine.horse import inputs, mapping, report, rubric, rules, scorecard, urgency

ROOT = os.path.join(os.path.dirname(__file__), "..")
EX, DATA = os.path.join(ROOT, "examples", "horse"), os.path.join(ROOT, "engine", "horse", "data")
NOW = datetime.datetime(2026, 12, 22, 9, 0)
NAMES = ("duke", "pip", "rusty", "willow", "biscuit")
load = lambda n: json.load(open(os.path.join(EX, n + "-answers.json"), encoding="utf-8"))
build = lambda a: report.build(a, now=NOW)
page = lambda r: h.unescape(report.to_html(r))
text = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", report.to_html(r), flags=re.S)))
with open(os.path.join(DATA, "horse-reference-library.csv"), encoding="utf-8") as _f:
    LIB = {r["id"]: r for r in csv.DictReader(_f)}


LEAK = re.compile(r"\b(None|nan|True|False)\b|[{}]|\*\*")     # Python values or markers that must never reach an owner


def with_(name, **k):
    a = load(name); a.update(k); return a


# ---------------- scores ----------------
@pytest.mark.parametrize("name,areas,overall,label", [
    ("duke", dict(medical=88, nutritional=88, activity=80, behavioral=85, hygiene=77), 84, "Good, a few to-dos"),
    ("pip", dict(medical=88, nutritional=88, activity=85, behavioral=85, hygiene=85), 87, "Doing well"),
    ("rusty", dict(medical=79, nutritional=72, activity=85, behavioral=85, hygiene=77), 79, "Good, a few to-dos"),
    ("willow", dict(medical=88, nutritional=88, behavioral=85, hygiene=82), 86, "Doing well"),
    ("biscuit", dict(medical=78, nutritional=44, activity=85, behavioral=85, hygiene=77), 72, "Needs attention")])
def test_sample_scores(name, areas, overall, label):
    s = build(load(name))["scores"]
    assert {k: v["score"] for k, v in s["areas"].items()} == areas
    assert (s["overall"], s["band"], s["peer_overall"]) == (overall, label, 87)


def test_label_cap_changes_the_label_and_not_the_number():
    s = build(load("biscuit"))["scores"]
    assert s["overall"] == 72 and s["label_capped_by"] == ["nutritional"]
    assert "label_capped_by" not in build(load("duke"))["scores"]


def test_girth_formula_and_feeding_targets():
    assert mapping.girth_weight(75, 65) == 1108
    f = build(load("duke"))["scores"]["feeding"]
    assert (f["hay_low_lb"], f["hay_high_lb"], f["grain_meal_max_lb"], f["energy_mcal"]) == (19, 25, 5.5, 19.9)
    b = build(load("biscuit"))["scores"]["feeding"]
    assert b["loss"] and (b["loss_low_lb"], b["loss_high_lb"]) == (4, 7) and "energy_mcal" not in b


def test_a_retired_horse_loses_no_activity_points():
    assert build(load("rusty"))["scores"]["areas"]["activity"]["score"] == rubric.PEER["activity"]


def test_unscored_areas_say_why():
    t = text(build(with_("duke", body_condition="Not sure")))
    assert "Nutrition is not scored because body condition isn't known" in t and "Find the body condition" in t
    r = build(with_("duke", vet_rest="Yes"))
    assert "activity" not in r["scores"]["areas"] and "on vet-ordered rest" in text(r)
    r = build(with_("biscuit", flake_weight_lb=None))
    assert "the weight of one flake wasn't given" in text(r)


def test_report_still_builds_when_nothing_can_be_scored():
    a = {k: v for k, v in load("willow").items() if k in ("species", "pet_name", "horse_type", "breed", "age", "sex", "mare_status", "weight_method", "weight", "concerns", "forage_types", "hay_units", "grain_units", "water", "appetite")}
    a["body_condition"] = "Not sure"
    r = build(a)
    assert not r["scores"]["areas"] and "aren't enough answers to score" in text(r) and "Overall Care Score" not in text(r)


def test_very_thin_horse_gets_no_feeding_number_and_a_no_grain_warning():
    r = build(with_("duke", body_condition="Very thin"))
    t = text(r)
    assert "very_thin" in r["findings"] and "No target shown" in t and "No grain at the start" in t and "energy_mcal" not in r["scores"]["feeding"]


# ---------------- urgency ----------------
def test_colic_sample_stops_the_assessment():
    r = build(load("storm"))
    p = page(r)
    assert r["aborted"] and r["scores"] is None and r["content"]["status"] == "assessment_aborted_emergency"
    assert "Storm needs an emergency vet now" in p and "Call an emergency vet now" in p and "While you wait for the vet" in p
    assert "On the way" not in p and "Overall Care Score" not in p and "aborted" not in p.lower()


@pytest.mark.parametrize("sign", urgency.EMERGENCY_CONCERNS)
def test_every_emergency_sign_stops(sign):
    a = with_("willow" if sign in urgency.MARE_ONLY else "pip" if sign in urgency.NEWBORN_ONLY else "duke", concerns=[sign])
    r = build(a)
    assert r["aborted"] and all(i.endswith("_u1") for i in r["rules_fired"]) and sign in page(r)


def test_u1_table_covers_every_emergency_sign():
    assert {n for _, names, *_ in urgency.U1_RULES for n in names} == set(urgency.EMERGENCY_CONCERNS)
    assert set(urgency.EXTRA_TIPS) - {"starved_u1"} <= {i for i, *_ in urgency.U1_RULES}      # signs without a tip of their own show the general tips


@pytest.mark.parametrize("typed", ["He can't get up since this morning", "she keeps rolling and sweating", "stepped on a nail in the field", "he broke into the grain bin", "ate some oleander", "He won't put weight on his left front",
                                   "bitten by a snake", "feed coming out of his nose", "has colic again", "he is having trouble breathing", "bleeding heavily from the chest"])
def test_typed_emergencies_stop(typed):
    assert build(with_("duke", concerns_other=typed))["aborted"], typed


@pytest.mark.parametrize("typed", ["no signs of colic since last year", "never had a seizure", "ate well this morning", "has not collapsed", "a bit stiff after work", "had choke in 2019, fine since"])
def test_ordinary_notes_do_not_stop(typed):
    assert not build(with_("duke", condition_notes=typed))["aborted"], typed


def test_thin_and_weak_is_an_emergency():
    r = build(with_("duke", body_condition="Extremely thin", concerns=[urgency.DULL]))
    assert r["aborted"] and r["rules_fired"] == ["starved_u1"]


def test_mild_settled_colic_is_call_today():
    r = build(with_("duke", concerns=[urgency.MILD_COLIC]))
    assert not r["aborted"] and r["content"]["urgency"]["verdict"] == {"band": "U2", "label": "Call your vet today"}


# ---------------- v1.1: Dr. Anil's review and options list ----------------
@pytest.mark.parametrize("sign", [x[1] for x in urgency.U2_RULES])
def test_new_call_today_signs(sign):
    r = build(with_("duke", concerns=[sign]))
    assert not r["aborted"] and r["content"]["urgency"]["verdict"]["band"] == "U2" and sign in page(r)


def test_every_sign_gives_a_finding():
    for sign in urgency.CONCERNS:
        a = with_("willow" if sign in urgency.MARE_ONLY else "pip" if sign in urgency.NEWBORN_ONLY else "duke", concerns=[sign])
        assert any(m == sign for f in urgency.findings(a, mapping.profile(a)) for m in f["matched"]), sign


def test_reviewed_values():
    assert "no front feet" in urgency.FOALING and urgency.FEVER == "Temperature over 102°F" and "Over 102°F" in text(build(load("duke"))) and "10 minutes after the water breaks" in urgency.FOALING
    r = build(with_("duke", eyes=["Cloudy, swollen or half-shut"]))
    assert r["aborted"] and r["rules_fired"] == ["eye_u1"]
    assert {urgency.DRINK_MORE: "U3", urgency.ITCH: "U3"} == {s: build(with_("duke", concerns=[s]))["content"]["urgency"]["findings"][0]["band"] for s in (urgency.DRINK_MORE, urgency.ITCH)}


# ---------------- v1.2: Dr. Anil's answers of 26 December 2026 ----------------
def test_not_eating_with_other_signs_is_an_emergency():
    calm = build(with_("duke", concerns=[urgency.OFF_FEED], off_feed_signs=[urgency.OFF_FEED_NONE]))
    assert not calm["aborted"] and calm["content"]["urgency"]["verdict"]["band"] == "U2"
    assert not build(with_("duke", concerns=[urgency.OFF_FEED]))["aborted"]
    for s in urgency.OFF_FEED_SIGNS:
        r = build(with_("duke", concerns=[urgency.OFF_FEED], off_feed_signs=[s]))
        assert r["aborted"] and r["rules_fired"] == ["off_feed_u1"] and s.lower() in text(r), s
    for s in (urgency.DULL, urgency.PAWING, urgency.UP_DOWN, urgency.SWEATING, urgency.BELLY, urgency.FEVER, urgency.LESS_MANURE):
        assert build(with_("duke", concerns=[urgency.OFF_FEED, s]))["aborted"], s
        assert not build(with_("duke", concerns=[s]))["aborted"], s
    # an old follow-up answer does nothing once "not eating" is no longer ticked
    assert not build(with_("duke", concerns=["None"], off_feed_signs=["Fever"]))["aborted"]


def test_foaling_and_red_bag_wording():
    for t in (text(build(with_("willow", concerns=[urgency.FOALING]))), text(build(load("willow")))):
        assert "The foal is suffocating" in t and "Don't wait for the vet to arrive" in t and ("no front feet 10 minutes after" in t or "front feet within 10 minutes" in t)
        assert "Call the vet and open" not in t
        assert "Don't pull hard or try to turn the foal without guidance" in t
    assert 'href="https://horsesidevetguide.com/' in page(build(with_("willow", concerns=[urgency.FOALING])))


@pytest.mark.parametrize("sign", [urgency.PAWING, urgency.BELLY_LOOK, urgency.UP_DOWN])
def test_early_colic_signs(sign):
    r = build(with_("duke", concerns=[sign]))
    assert not r["aborted"] and r["content"]["urgency"]["verdict"]["band"] == "U2" and "If it lasts 15 minutes" in text(r)
    assert build(with_("duke", concerns=[sign, urgency.COLIC]))["aborted"]


def test_foal_deworming_timing():
    t = text(build(load("pip")))
    assert "every 60 days from 2 months" in t and "about 2, 4 and 6 months" in t and "9 and 12 months" not in t


@pytest.mark.parametrize("cond", mapping.EXERCISE_HOLD)
@pytest.mark.parametrize("name,k", [("duke", {}), ("duke", dict(body_condition="Obese", work_days=0)), ("duke", dict(age=dict(years=3, months=0))), ("rusty", {}), ("willow", {}), ("biscuit", {}), ("duke", dict(vet_rest="Yes"))])
def test_vet_sets_the_exercise_plan(cond, name, k):
    a = with_(name, **k); a["conditions"] = [cond]
    r, t = build(a), text(build(a))
    assert "HA09" in r["rules_fired"] and "Don't start or increase work until they have reviewed it" in t
    assert not {"HA02", "HA03", "HA05", "HA06"} & set(r["rules_fired"])
    for bad in ("Ride in the cool", "Hand-walk for", "brisk walk", "warm-up and cool-down", "Exercise: on set days", "light riding", "overweight and not exercised"):
        assert bad not in t, bad
    assert "HA09" not in build(load(name))["rules_fired"]


def test_seniors_need_an_exam_every_six_months():
    old = build(with_("rusty", last_vet_visit="6-12 months ago"))
    assert "exam_overdue" in old["findings"] and "HM14" in old["rules_fired"] and "every 6 months" in text(old).lower()
    assert "exam_overdue" not in build(with_("duke", last_vet_visit="6-12 months ago"))["findings"] and "HM14" not in build(with_("rusty", last_vet_visit="Within 6 months"))["rules_fired"]


def test_no_grass_at_laminitis_risk_until_insulin_is_tested():
    f = lambda **k: build(with_("biscuit", **k))["rubric_answers"]["risk_grazing"]
    assert f(pasture_hours=1, muzzle="Yes") and not f(pasture_hours=1, insulin_test="Within 12 months") and f(pasture_hours=8, insulin_test="Within 12 months") and not f(forage_types=["Grass hay"])
    t = text(build(with_("biscuit", pasture_hours=1)))
    assert "grass-free turnout" in t and "you already limit" not in t


def test_nursing_mares_get_the_higher_water_target():
    f = build(with_("willow", mare_status="Nursing a foal"))["scores"]["feeding"]
    kg = f["weight_lb"] / 2.2046
    assert abs(f["water_gal_min"] * 3.785 - kg * 0.12) < 0.3 and abs(f["water_gal_max"] * 3.785 - kg * 0.14) < 0.3
    assert "water_gal_max" not in build(load("duke"))["scores"]["feeding"]


def test_foal_vaccine_table_replaces_the_adult_one():
    t = text(build(load("pip")))
    assert "If the dam was vaccinated before the birth" in t and "3 doses: at 3-4 months, 4-6 weeks later, and at 10-12 months" in t and "E38" in build(load("pip"))["content"]["source_ids"]
    assert "If the dam was vaccinated" not in text(build(load("duke")))


def test_new_profile_answers_reach_the_report():
    t = text(build(with_("duke", conditions=["Neurological disease", "Heart murmur", "Not sure"], surgeries=["Colic surgery"], allergies=["Penicillin", "Not sure"], allergy_confirmed="No, only suspected", other_pets=["Farm animals", "Dogs"], wildlife="Often", household=["Children under 5"])))
    for x in ("Neurological disease", "has had colic before", "Past injuries or surgeries: Colic surgery", "confirm the ones you only suspect", "Farm animals", "Children under 5", "Wildlife contact"):
        assert x in t, x
    assert "Conditions on file: Neurological disease, Heart murmur." in t
    c = next(f for f in inputs.FIELDS if f["id"] == "surgeries")
    assert "Castration" in inputs.options(c, {"sex": "Gelding"}) and "Castration" not in inputs.options(c, {"sex": "Mare"}) and "Castration" not in inputs.options(c, {"sex": "Stallion"})


def test_sex_and_age_filter_the_sign_list():
    f = urgency.concerns_for
    assert urgency.FOALING in f({"sex": "Mare", "age": {"years": 6}}) and urgency.FOALING not in f({"sex": "Gelding", "age": {"years": 6}}) and urgency.FOALING not in f({"sex": "Mare", "age": {"years": 0, "months": 5}})
    assert urgency.NEWBORN in f({"sex": "Stallion", "age": {"years": 0, "months": 0}}) and urgency.NEWBORN not in f({"sex": "Stallion", "age": {"years": 0, "months": 2}})


# ---------------- sex-specific content ----------------
MARE = ["broodmare", "udder", "in foal", "foaling", "in season", "afterbirth", "red bag", "Mare care", "Mare behavior"]
STALLION = ["Gelding: when, and why", "castrated", "Stallion handling", "gelded", "stallion"]
SHEATH = ["sheath"]


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("sex,banned", [("Mare", STALLION + SHEATH), ("Gelding", MARE + STALLION), ("Stallion", MARE)])
def test_reports_show_only_the_horses_own_sex(name, sex, banned):
    a = with_(name, sex=sex)
    if sex != "Mare":
        for k in ("mare_status", "months_in_foal", "foal_age_months"):
            a.pop(k, None)
    t = text(build(a))
    for phrase in banned:
        assert phrase not in t, (name, sex, phrase)
    wrong = r"\b(he|his|him|himself)\b" if sex == "Mare" else r"\b(she|her|hers|herself)\b"
    assert not re.search(wrong, t, re.I), (name, sex, re.search(".{30}" + wrong + ".{30}", t, re.I))


def test_sex_content_appears_for_the_right_sex():
    st = text(build(with_("duke", sex="Stallion"))); ge = text(build(load("duke"))); ma = text(build(with_("duke", sex="Mare", mare_status="In season")))
    assert "Gelding: when, and why" in st and "Stallion handling" in st and "sheath" in st
    assert "sheath" in ge and "udder" in ma and "is in season" in ma


def test_sex_sources_follow_the_content():
    src = lambda **k: build(with_("duke", **k))["content"]["source_ids"]
    assert "E26" in src(sex="Stallion") and "E26" not in src(sex="Gelding")
    assert "E12" in src(sex="Mare", mare_status="In foal or might be") and "E12" not in src(sex="Mare", mare_status="No")


# ---------------- mares ----------------
@pytest.mark.parametrize("status,words,cards", [("In foal or might be", "in foal", {"HM17", "HN12", "HA07", "HB06", "HH10"}), ("Nursing a foal", "nursing a foal", {"HM17", "HN12", "HA07", "HB06", "HH10"}),
                                                ("In foal and nursing a foal", "in foal and nursing", {"HM17", "HN12", "HA07", "HB06", "HH10"})])
def test_mares_in_foal_or_nursing_change_every_section(status, words, cards):
    r = build(with_("duke", sex="Mare", mare_status=status, body_condition="Obese"))
    t = text(r)
    assert cards <= set(r["rules_fired"]) and not {"HN03", "HA03", "HA02"} & set(r["rules_fired"])
    assert "activity" not in r["scores"]["areas"] and f"Not scored while Duke is {words}" in t
    assert r["scores"]["areas"]["nutritional"]["score"] == 88 and "overweight" not in r["findings"]          # no penalty and no weight-loss advice
    assert "lb a week" not in t and "energy_mcal" not in r["scores"]["feeding"] and "Weight-loss plan" not in t


def test_a_well_covered_mare_in_foal_is_not_treated_as_overweight():
    t = text(build(load("willow")))
    assert "should skip carrots" not in t and "Because of her weight" not in t and "Ride in the cool" not in t


def test_in_foal_column_only_in_foal():
    assert "4-6 weeks before the due date" in text(build(load("willow"))) and "4-6 weeks before the due date" not in text(build(with_("willow", mare_status="No")))


def test_mare_question_only_for_mares_of_a_year_or_more():
    f = next(x for x in inputs.FIELDS if x["id"] == "mare_status")["show_if"]
    assert f({"sex": "Mare", "age": {"years": 3}}) and not f({"sex": "Mare", "age": {"years": 0, "months": 8}}) and not f({"sex": "Gelding", "age": {"years": 3}})


# ---------------- questionnaire ----------------
def test_step_and_unit_order():
    ids, steps = [f["id"] for f in inputs.FIELDS], [f["step"] for f in inputs.FIELDS]
    assert steps == sorted(steps) and len(ids) == len(set(ids)) and set(steps) == set(inputs.STEP_TITLES)
    for u, q in (("hay_units", "hay_quantity"), ("grain_units", "grain_quantity"), ("weight_method", "weight")):
        assert ids.index(u) < ids.index(q)
    assert ids.index("sex") + 1 == ids.index("mare_status")


def test_sex_question_uses_the_right_words(capsys, monkeypatch):
    f = next(x for x in inputs.FIELDS if x["id"] == "sex")
    monkeypatch.setattr(intake, "_ask", lambda p="": "3")
    intake._use("Horse")
    try:
        assert intake.ask_field(f, {"age": {"years": 1, "months": 0}}) == "Stallion" and "Colt (not gelded)" in capsys.readouterr().out
        assert intake.ask_field(f, {"age": {"years": 8, "months": 0}}) == "Stallion" and "Stallion (not gelded)" in capsys.readouterr().out
    finally:
        intake._use("Dog")


def _drive(monkeypatch, answers):
    """Run the real intake, answering each question from a saved answers file (by option number or value)."""
    state = {}
    real = intake.ask_field

    def ask(f, a):
        opts = inputs.options(f, a)
        state["asked"] = state.get("asked", []) + [f["id"]]
        v = answers.get(f["id"])
        if f["type"] in ("single", "multi") and v is not None:
            vals = v if isinstance(v, list) else [v]
            assert all(x in opts for x in vals), (f["id"], v, opts)
        if v is None:
            assert not f["required"], f["id"]
        return v
    monkeypatch.setattr(intake, "ask_field", ask)
    try:
        return intake.run("horse"), state["asked"]
    finally:
        monkeypatch.setattr(intake, "ask_field", real)
        intake._use("Dog")


@pytest.mark.parametrize("name", NAMES)
def test_samples_are_valid_questionnaire_answers(name, monkeypatch, capsys):
    """Every sample can be entered through the real questions, and holds no answer to a question that would not be asked."""
    a = load(name)
    got, asked = _drive(monkeypatch, a)
    assert {k: v for k, v in got.items() if k != "_joint_risk"} == a and got["species"] == "Horse"


def test_intake_stops_at_an_emergency(monkeypatch, capsys):
    got, asked = _drive(monkeypatch, load("storm"))
    assert got["_aborted"] and "forage_types" not in asked and "CALL" in capsys.readouterr().out.upper()


def test_donkeys_and_mules_are_turned_away(monkeypatch, capsys):
    got, asked = _drive(monkeypatch, with_("duke", horse_type=inputs.DONKEY))
    assert got["_stopped"] and asked[-1] == "horse_type" and "Donkeys and mules have different needs" in capsys.readouterr().out
    with pytest.raises(ValueError):
        build(with_("duke", horse_type=inputs.DONKEY))


def test_animal_name_any_case_unknown_animal_and_end_of_input(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda p="": (_ for _ in ()).throw(EOFError()))
    for sp in ("horse", "HORSE", "dog", "cat", None):
        with pytest.raises(SystemExit):        # used to loop forever
            intake.run(sp)
    with pytest.raises(ValueError):
        intake.run("unicorn")
    intake._use("Dog")


def test_command_line_runs_a_horse(tmp_path, monkeypatch, capsys):
    out = tmp_path / "duke.html"
    cli.main(["--answers", os.path.join(EX, "duke-answers.json"), "--out", str(out), "--json"])
    assert "Health Scorecard: Duke" in out.read_text(encoding="utf-8") and "your horse" in out.read_text(encoding="utf-8")
    cli.main(["--rules", "--species", "horse"])
    assert "| HM01 |" in capsys.readouterr().out
    assert cli._species({"species": "horse"}) == "Horse"


# ---------------- content rules ----------------
def test_rule_ids_are_unique_and_do_not_clash():
    from engine.dog import rules as dog_rules
    from engine.cat import rules as cat_rules
    ids = [r["id"] for r in rules.RULES]
    assert len(ids) == len(set(ids)) == 59 and not set(ids) & {r["id"] for r in dog_rules.RULES + cat_rules.RULES}
    want = dict(HM="medical", HN="nutritional", HA="activity", HB="behavioral", HH="hygiene")
    assert all(want[r["id"][:2]] == r["area"] and set(r["sources"]) <= set(LIB) and r["sources"] for r in rules.RULES)


def test_library_is_complete_and_separate():
    assert all(re.fullmatch(r"E\d\d", i) for i in LIB)
    for e in LIB.values():
        assert e["claim_supported"] and e["date_checked"] and e["read_status"] and (e["url"].startswith("https://") or e["tier"] == "Internal"), e["id"]
    assert any(e["url"] == "https://ask.ifas.ufl.edu/publication/VM275" for e in LIB.values())


def test_every_library_source_is_used():
    used = {s for r in rules.RULES for s in r["sources"]} | {s for *_, src in urgency.U1_RULES for s in src} | {i for n in NAMES for i in build(load(n))["content"]["source_ids"]}
    assert set(LIB) == used


VARIANTS = [("duke", {}), ("pip", {}), ("rusty", {}), ("willow", {}), ("biscuit", {}), ("duke", dict(sex="Stallion")), ("duke", dict(vet_rest="Yes")), ("duke", dict(sex="Mare", mare_status="In foal and nursing a foal")),
            ("duke", dict(behaviors=["Cribbing or wind-sucking", "Weaving", "Biting", "Upset when alone", "Hard to catch, load or shoe"], company="No contact", conditions=["Asthma or heaves", "Stomach ulcers", "Colic (last 12 months)"]))]


@pytest.mark.parametrize("name,change", VARIANTS)
def test_every_shown_claim_has_a_source_and_every_source_is_listed(name, change):
    r = build(with_(name, **change))
    c = r["content"]
    cited = scorecard.cited({a["key"]: a for a in c["areas"]})
    assert len(cited) > 40
    for area, title, src in cited:
        assert src and set(src) <= set(LIB), (area, title)
    for f in c["urgency"]["findings"]:
        assert f["sources"] and set(f["sources"]) <= set(LIB), f["id"]
    assert set(c["source_ids"]) == {i for _, _, s in cited for i in s} | {i for f in c["urgency"]["findings"] for i in f["sources"]}
    assert len(c["sources"]) == len([i for i in c["source_ids"] if LIB[i]["tier"] != "Internal"]) and "E04" in c["source_ids"]          # the UF/IFAS first aid guide is on every report


@pytest.mark.parametrize("name,change", VARIANTS)
def test_required_sections_never_disappear(name, change):
    t = page(build(with_(name, **change)))
    missing = [s for ss in scorecard.REQUIRED.values() for s in ss if s not in t]
    assert not missing, missing
    assert t.count("What you told us") == 5 and t.count("Something specific going on?") == 5


@pytest.mark.parametrize("name", NAMES + ("storm",))
def test_no_dog_or_cat_wording_and_no_leftover_markers(name):
    t = text(build(load(name)))
    for bad in ("your dog", "your cat", "puppy", "kitten", "litter box", "heartworm", "spay", "{{", "}}", "**", "()", "..", "; ;"):
        assert bad not in t, (name, bad)
    assert not LEAK.search(t.replace("None fed", "").replace("None, very few", "")), name
    assert "clinically validated" not in t.lower()


def test_breed_table_is_draft_and_every_breed_builds():
    for row in mapping.breeds().values():
        assert row["review_status"] == "draft_unverified" and set(filter(None, row["sources"].split(";"))) <= set(LIB)
        assert row["breed"].split(" (")[0] in text(build(with_("duke", breed=row["breed"]))) or row["breed"] == "Mixed or unknown"


def test_random_answers_never_crash():
    """600 random, valid questionnaires: builds, renders, shows every fired rule, keeps scores in range."""
    rnd = random.Random(7)
    breeds = [r["breed"] for r in mapping.breeds().values()]
    for _ in range(600):
        a = {"species": "Horse"}
        for f in inputs.FIELDS[1:]:
            if not inputs.visible(f, a) or (not f["required"] and rnd.random() < 0.25):
                continue
            t, o = f["type"], inputs.options(f, a)
            if f["id"] == "breed": v = rnd.choice(breeds)
            elif f["id"] in ("concerns",): v = rnd.choice([["None"], [rnd.choice([x for x in o if x not in urgency.EMERGENCY_CONCERNS])], rnd.sample(o, 2)])
            elif f["id"] == "horse_type": v = rnd.choice(o[:-1])
            elif t == "single": v = rnd.choice(o)
            elif t == "multi": v = rnd.sample(o, rnd.randint(1, 3))
            elif t == "number": v = round(rnd.uniform(f["min"], f["max"]), 1)
            elif t == "age": v = {"years": rnd.choice([0, 0, 1, 2, 5, 12, 18, 30]), "months": rnd.randint(0, 11)}
            elif t == "weight": v = {"value": rnd.randint(150, 2200), "unit": rnd.choice(["lb", "kg"])}
            elif t == "textlist": v = ["Something"]
            else: v = "Sam"
            a[f["id"]] = v
        r = build(a)
        t = text(r)
        leak = LEAK.search(t.replace("None fed", "").replace("None, very few", ""))
        assert not leak, (t[max(0, leak.start() - 80):leak.end() + 40], a)
        if not r["aborted"]:
            assert all(0 <= v["score"] <= 100 for v in r["scores"]["areas"].values())


def test_sources_print_open_and_name_the_first_aid_guide():
    p = report.to_html(build(load("duke")))
    assert "<details open><summary>Sources</summary>" in p and 'href="https://ask.ifas.ufl.edu/publication/VM275"' in p


def test_horses_at_laminitis_risk_get_no_conflicting_advice():
    t = text(build(load("biscuit")))
    assert "Grain, if any" not in t and "overnight turnout" not in t and "dry lot or track without grass" in t and "should skip carrots, apples" in t


# ---------------- dog and cat did not change ----------------
HASHES = {"dog/coco": "1346994aec7bc5b4", "dog/milo": "8f1729099cbab619", "dog/pugsley": "676d081b3823e90a", "dog/rex": "3759f3f34c1ab45c", "dog/rosie": "d4562c4e540cfec9", "dog/scotty": "418ea6d1c8d7efbf", "dog/bella": "6f178782001364d0", "dog/daisy": "be3166068d1e99d0",
          "cat/kitty": "b261a5db15b1137d", "cat/luna": "6ef1e1bc8b2b6ef2", "cat/mochi": "fe57224f3d1133e5", "cat/oliver": "f11f87ed8cefae40", "cat/simba": "c8f1538156b5faec", "cat/tom": "2b4d28f249348274", "cat/nala": "6eb136866a74d0a7", "cat/willow": "f261ac2a9a675a5c"}


@pytest.mark.parametrize("name", HASHES)
def test_dog_and_cat_content_is_identical(name):
    """A fingerprint of everything the report says (scores, cards, tables, sources), with a fixed clock and web lookup off. It does not cover the look, so a design change leaves it alone. Renewed on 31 Dec 2026, when internal wording left the reports. If a dog or cat rule changes on purpose, update it."""
    mod = cat_report if name.startswith("cat/") else dog_report
    a = json.load(open(os.path.join(ROOT, "examples", name + "-answers.json"), encoding="utf-8"))
    build(load("duke"))                                      # a horse report built first must not leak into the next one
    content = json.dumps(mod.build(a, now=NOW, allow_web=False)["content"], sort_keys=True, default=str)
    assert hashlib.sha256(content.encode()).hexdigest()[:16] == HASHES[name]


def test_a_sore_eye_is_an_emergency_everywhere():
    """Dr. Anil made a sore, cloudy or half-shut eye U1 (E40): no advice may still say to call today or the same day."""
    t = text(build(dict(load("duke"), eyes=["Watery or gunky"])))
    assert "cloudy or half-shut, call an emergency vet now" in t and "half-shut, call today" not in t and "a vet the same day, because eyes" not in t
