"""Pregnancy and food-question order, dog and cat (22 Dec 2026 questionnaire). Run with: python3 -m pytest -q"""
import json, os, re, html as h
from engine import intake, render
from engine.dog import inputs as dog_in, report as dog_report
from engine.cat import inputs as cat_in, report as cat_report

EX = os.path.join(os.path.dirname(__file__), "..", "examples")
load = lambda *p: json.load(open(os.path.join(EX, *p)))
ids = lambda mod: [f["id"] for f in mod.FIELDS]
text = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<[^>]+>", " ", render.render(r["content"]))))


def test_units_are_asked_before_quantity():
    for mod in (dog_in, cat_in):
        i = ids(mod)
        assert i.index("food_units") < i.index("food_quantity")
    c = ids(cat_in)
    assert c.index("food2_units") < c.index("food2_quantity")


def test_quantity_question_names_the_unit(capsys, monkeypatch):
    f = next(x for x in dog_in.FIELDS if x["id"] == "food_quantity")
    monkeypatch.setattr(intake, "_ask", lambda p="": "2")
    intake.ask_field(f, {"food_units": "cups/day"})
    assert "(in cups/day)" in capsys.readouterr().out


def test_pregnancy_is_asked_on_the_first_screen_right_after_spay_status():
    for mod in (dog_in, cat_in):
        i = ids(mod)
        assert i.index("sex") < i.index("spay_neuter") < i.index("pregnant") < i.index("weight")
        assert {f["step"] for f in mod.FIELDS if f["id"] in ("spay_neuter", "pregnant")} == {1}
        steps = [f["step"] for f in mod.FIELDS]
        assert steps == sorted(steps)          # the intake prints a heading whenever the step changes


def test_pregnancy_question_shows_for_the_right_animals():
    for mod, ok_age, young in ((dog_in, {"years": 2, "months": 0}, {"years": 0, "months": 3}), (cat_in, {"years": 2, "months": 0}, {"years": 0, "months": 2})):
        f = next(x for x in mod.FIELDS if x["id"] == "pregnant")
        show = f["show_if"]
        assert show({"sex": "Female", "spay_neuter": "Not Spayed / Neutered", "age": ok_age})
        assert show({"sex": "Female", "spay_neuter": "Not Applicable/Unknown", "age": ok_age})      # rescue and foster animals: status unknown
        assert show({"sex": "Female", "spay_neuter": "Scheduled", "age": ok_age})
        assert not show({"sex": "Female", "spay_neuter": "Spayed / Neutered", "age": ok_age})
        assert not show({"sex": "Male", "spay_neuter": "Not Spayed / Neutered", "age": ok_age})
        assert not show({"sex": "Female", "spay_neuter": "Not Spayed / Neutered", "age": young})


def _areas(r):
    return {k: v["score"] for k, v in r["scores"]["areas"].items()}


def test_pregnant_dog_activity_is_not_scored_and_advice_changes():
    a = load("dog", "scotty-answers.json")
    r = dog_report.build(a, allow_web=False)
    assert "activity" not in _areas(r) and r["scores"]["overall"] > 0
    assert {"M15", "N09", "A06", "B07", "H08"} <= set(r["rules_fired"]) and "A01" not in r["rules_fired"]
    t = text(r)
    assert "Not scored while Scotty is pregnant" in t and "Sample day for Scotty (while pregnant)" in t
    assert "Aim for about" not in t
    # the same dog, not pregnant, is scored on activity and gets none of the pregnancy cards
    b = dict(a, pregnant="No")
    r2 = dog_report.build(b, allow_web=False)
    assert "activity" in _areas(r2) and not {"N09", "A06", "B07", "H08"} & set(r2["rules_fired"])


def test_pregnant_cat_activity_is_not_scored_and_advice_changes():
    a = load("cat", "luna-answers.json")
    r = cat_report.build(a, allow_web=False)
    assert "activity" not in _areas(r)
    assert {"CM14", "CN09", "CA06", "CB11", "CH09"} <= set(r["rules_fired"])
    t = text(r)
    assert "Not scored while Luna is pregnant" in t and "Sample day for Luna (while pregnant)" in t
    for word in ("puppy", "puppies", "whelping"):
        assert word not in t.lower()
    r2 = cat_report.build(dict(a, pregnant="No"), allow_web=False)
    assert "activity" in _areas(r2)


def test_growth_food_is_not_a_mismatch_for_pregnant_and_nursing_females():
    from engine.dog import mapping as dm
    from engine.cat import mapping as cm
    for m, ans in ((dm, "Nursing puppies"), (cm, "Nursing kittens")):
        a = {"food_life_stage": "Growth", "pregnant": ans}
        assert m.food_stage_mismatch(a, {"life_stage": "Adult"}) is False
        assert m.food_stage_mismatch(dict(a, pregnant="No"), {"life_stage": "Adult"}) is True


def test_body_condition_is_not_penalised_while_pregnant():
    from engine.dog import rubric
    assert rubric.nutritional({"bcs": 8, "repro": "pregnant"}) == 0
    assert rubric.nutritional({"bcs": 8}) > 0
