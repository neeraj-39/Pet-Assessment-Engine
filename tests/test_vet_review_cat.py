"""The dog changes from Dr. Anil's review, carried over to cats (23 Dec 2026), and the "in-person or tele-advisory" wording for both animals."""
import csv, glob, html as h, json, os, re
import pytest
from engine.dog import mapping as dog_mapping, report as dog_report, urgency as dog_urgency
from engine.cat import inputs, mapping, report, rubric, rules, scorecard, urgency

HERE = os.path.dirname(__file__)
EX = os.path.join(HERE, "..", "examples", "cat")
load = lambda n: json.load(open(os.path.join(EX, f"{n}-answers.json")))
page = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", report.to_html(r), flags=re.S)))
TELE = "(in-person or tele-advisory)"


def cat(name="kitty", **kw):
    a = load(name); a.update(kw)
    return a


build = lambda a: report.build(a, allow_web=False)
bands = lambda a: {f["id"]: f["band"] for f in urgency.findings(a, mapping.profile(a))}
MID = {1: (0, 0, 0), 2: (1, 0, 0), 3: (2, 1, 1), 4: (3, 1, 1), 5: (3, 2, 2), 6: (4, 3, 3), 7: (5, 4, 4), 8: (6, 5, 5), 9: (6, 5, 6)}


def checks(score):
    r, w, t = MID[score]
    return dict(bcs_ribs=list(mapping.BCS_RIBS)[r], bcs_waist=list(mapping.BCS_WAIST)[w], bcs_tuck=list(mapping.BCS_TUCK)[t])


# ---------- U2 wording ----------
def test_u2_offers_both_kinds_of_vet_and_u1_does_not():
    for u in (dog_urgency, urgency):
        assert u.BANDS["U2"] == f"See a vet today {TELE}" and "tele-advisory" in u.BAND_MEANING["U2"]
        assert "tele" not in (u.BANDS["U1"] + u.BAND_MEANING["U1"] + u.EMERGENCY_HEADLINE + u.EMERGENCY_MESSAGE + u.RESUME_NOTE + " ".join(u.ON_THE_WAY)).lower()


def test_every_same_day_sentence_in_the_code_offers_both():
    root = os.path.join(HERE, "..", "engine")
    for f in glob.glob(os.path.join(root, "*.py")) + glob.glob(os.path.join(root, "dog", "*.py")) + glob.glob(os.path.join(root, "cat", "*.py")):
        s = open(f, encoding="utf-8").read()
        for m in re.finditer(r"(?i)see (?:a|your) vet today|needs a vet \*\*today", s):
            assert s[m.end():].startswith(" " + TELE), (f, s[m.start():m.end() + 40])


def test_emergency_page_never_mentions_tele_advisory():
    dog = json.load(open(os.path.join(HERE, "..", "examples", "dog", "milo-answers.json")))
    dog["concerns"] = ["Seizure"]
    for html in (dog_report.to_html(dog_report.build(dog, allow_web=False)), report.to_html(build(cat("tom")))):
        assert "tele" not in re.sub(r"<style>.*?</style>", "", html, flags=re.S).lower()


def test_u1_guidance_never_mentions_tele_advisory():
    for x in urgency.EMERGENCY_CONCERNS:
        for f in urgency.findings(cat(concerns=[x], pregnant=["Nursing kittens"]), mapping.profile(cat())):
            assert f["band"] != "U1" or "tele" not in f["guidance"].lower(), x


# ---------- body condition and weight ----------
@pytest.mark.parametrize("score", list(MID))
def test_three_checks_give_the_score(score):
    assert mapping.bcs(checks(score)) == (score, "checks")


def test_vet_score_wins_and_conflict_and_unknown():
    assert mapping.bcs(dict(checks(8), bcs_vet=5)) == (5, "vet")
    a = dict(checks(3), bcs_waist=checks(8)["bcs_waist"], bcs_tuck=checks(8)["bcs_tuck"])
    assert mapping.bcs(a) == (None, "conflict")
    assert mapping.bcs(dict(bcs_ribs="Not sure", bcs_waist="Not sure", bcs_tuck="Not sure")) == (None, "unknown")
    assert mapping.bcs({"body_condition": "Obese"}) == (8, "chip")


@pytest.mark.parametrize("score,pct", [(6, 10), (7, 20), (8, 30), (9, 40)])
def test_formula(score, pct):
    a = cat(weight={"value": 13, "unit": "lb"}, **checks(score))
    w = mapping.weight_estimate(a, mapping.profile(a))
    exact = 13 / (1 + pct / 100)
    assert w["percent"] == pct and abs(w["ideal_lb"] - exact) <= 0.25 and w["excess_lb"] == round(13 - w["ideal_lb"], 1)
    n = build(a)["scores"]["nutrition"]
    assert n["ideal_weight_lb"] == w["ideal_lb"] and n["kcal_factor"] == 1.0 and n["weight_loss"]
    assert abs(n["total_kcal"] - 70 * (w["ideal_lb"] / 2.2046) ** 0.75) <= 2.6
    assert n["meal_kcal"] + n["treat_kcal"] == n["total_kcal"]


def test_dog_and_cat_use_the_same_formula():
    for b in (6, 7, 8, 9):
        assert mapping.kcal_plan(dict(bcs_vet=b), {"life_stage": "Young adult"})["ideal_div"] == dog_mapping.kcal_plan(dict(bcs_vet=b), {"life_stage": "Young adult"})["ideal_div"]


def test_nine_weight_rules():
    pen = lambda a: build(a)["rubric_answers"] and rubric.weight_penalty(build(a)["rubric_answers"])
    a = cat(concerns=["Losing weight"], **checks(7))                      # 1: weight loss first
    assert bands(a)["concern_u3"] == "U3" and "weight_over" not in bands(a) and pen(a) == rubric.LOSING_WEIGHT_PEN and build(a)["scores"]["nutrition_none"] == "losing_weight"
    a = cat("mochi", **checks(7))                                         # 2: kitten
    assert mapping.weight_estimate(a, mapping.profile(a)) is None and "Never put a growing kitten on a diet" in page(build(a))
    a = cat("luna", pregnant=["Nursing kittens"], **checks(8))            # 3: nursing
    assert "weight_over" not in bands(a) and pen(a) == 0
    a = cat(**dict(checks(3), bcs_waist=checks(8)["bcs_waist"], bcs_tuck=checks(8)["bcs_tuck"]))   # 4: conflict
    assert not {"weight_over", "weight_underweight"} & set(bands(a)) and "point to different scores" in page(build(a))
    assert bands(cat(**checks(3)))["weight_underweight"] == "U3" and pen(cat(**checks(3))) == 16    # 5
    assert bands(cat(**checks(8)))["weight_over"] == "U4" and "Have your vet set the target weight" in page(build(cat(**checks(8))))   # 6
    assert bands(cat(**checks(6)))["weight_over"] == "U4" and pen(cat(**checks(6))) == 12           # 7
    a = cat("simba", weight={"value": 30, "unit": "lb"})                  # 8: outside the breed range
    assert bands(a)["weight_recheck"] == "U5" and pen(a) == 0
    assert "weight_recheck" not in bands(cat(weight={"value": 20, "unit": "lb"}, **checks(5)))       # domestic cats have no breed standard
    assert not [k for k in bands(cat(**checks(5))) if k.startswith("weight")]                        # 9


def test_owner_estimate_is_labelled():
    t = page(build(cat()))
    assert "6 of 9, mildly overweight (owner-estimated)" in t and "about 10% over ideal" in t and "about 10.9 lb" in t and "about 1.1 lb" in t and "crash diet" in t
    assert "vet-scored" in page(build(cat(bcs_vet=6)))


def test_body_condition_questions_hide_when_not_needed():
    shown = lambda a: [f["id"] for f in inputs.FIELDS if f["id"].startswith("bcs") and f["show_if"](a)]
    assert shown({}) == ["bcs_vet", "bcs_ribs", "bcs_waist", "bcs_tuck"] and shown({"bcs_vet": 5}) == ["bcs_vet"] and shown({"pregnant": ["Nursing kittens"]}) == []


# ---------- heat, pregnancy and nursing ----------
def test_question_takes_more_than_one_answer_and_old_answers_still_work():
    f = next(f for f in inputs.FIELDS if f["id"] == "pregnant")
    assert f["type"] == "multi" and mapping.repro_states({"pregnant": f["options"][1:]}) == ["pregnant", "nursing", "heat"]
    assert mapping.repro({"pregnant": "Nursing kittens"}) == "nursing" and mapping.repro({"pregnant": ["No"]}) is None


@pytest.mark.parametrize("state,title", [("In heat (yowling, restless)", "during heat"), ("Pregnant or might be", "while she is pregnant"), ("Nursing kittens", "while she is nursing")])
def test_care_section_shows_only_the_state_ticked(state, title):
    t = page(build(cat("luna", pregnant=[state])))
    for x in ("Caring for Luna during heat", "Caring for Luna while she is pregnant", "Caring for Luna while she is nursing"):
        assert (x in t) == (title in x), (state, x)
    assert not re.search(r"\b[Pp]upp(y|ies)\b|\b[Ww]help", t)
    assert not [x for x in ("Caring for Kitty",) if x in page(build(cat()))]


def test_care_tables_agree_with_the_bands():
    for x, (band, states) in urgency.REPRO_SIGNS.items():
        for st in states:
            a = cat("luna", pregnant={"heat": ["In heat (yowling, restless)"], "pregnant": ["Pregnant or might be"], "nursing": ["Nursing kittens"]}[st], concerns=[x])
            assert x in urgency.concerns_for(a) and band in bands(a).values(), (x, st)
            assert build(a)["aborted"] == (band == "U1"), x
    for d in scorecard.REPRO_CARE.values():
        assert all(r[1] in (scorecard.GO, scorecard.TODAY, scorecard.BOOK) for r in d["vet"])
    assert not set(urgency.REPRO_SIGNS) & set(urgency.concerns_for(cat()))


def test_spayed_or_male_cats_never_see_heat_content():
    for n in ("kitty", "simba"):
        t = page(build(load(n)))
        assert "Caring for" not in t and "Hygiene during heat" not in t


# ---------- urgency ----------
def test_wider_panleukopenia_rule():
    assert bands(cat(concerns=["Vomiting", "Low energy or hiding"], vac_fvrcp="Overdue"))["panleukopenia_risk"] == "U1"
    assert "panleukopenia_risk" not in bands(cat(concerns=["Vomiting"], vac_fvrcp="Overdue"))
    assert "panleukopenia_risk" not in bands(cat(concerns=["Vomiting", "Low energy or hiding"], vac_fvrcp="Up to date", vaccine_records="Uploaded"))
    assert bands(cat("mochi", age={"years": 0, "months": 4}, vac_fvrcp="Up to date", concerns=["Vomiting", "Diarrhea"]))["panleukopenia_risk"] == "U1"


@pytest.mark.parametrize("text", ["he passed out", "purple gums", "drank bleach", "got into the vape liquid", "hasn't peed since yesterday", "trapped in a hot car", "eyeball hanging out", "lying motionless"])
def test_wider_typed_emergencies(text):
    assert urgency.text_emergencies(text)


@pytest.mark.parametrize("text,name", [("retching up a hairball", "Kitty"), ("trying to vomit but nothing comes out", "Kitty"), ("chocolate point Siamese with itchy ears", "Kitty"),
                                       ("Lily is sneezing", "Lily"), ("Lily ate less today", "Lily"), ("no seizures since last year", "Kitty")])
def test_typed_words_that_are_not_emergencies(text, name):
    assert not urgency.text_emergencies(text, name)


def test_a_cat_called_lily_can_still_eat_a_lily():
    for t in ("Lily ate a lily", "Lily licked lily pollen", "Lily chewed the lilies"):
        assert urgency.text_emergencies(t, "Lily"), t


def test_merck_signs():
    assert build(cat(concerns=["Choking"]))["aborted"]
    assert bands(cat(concerns=["Swollen joint"]))["merck_u2"] == "U2"


def test_concern_points():
    pts = lambda *c: urgency.concern_points(cat(concerns=list(c)), mapping.profile(cat()))[0]
    assert pts("None") == 0 and pts("Vomiting") == 0 and pts("Coughing or wheezing") == 4 and pts("Weak or wobbly") == 8
    assert pts("Weak or wobbly", "Swollen joint", "Straining to pee, but some pee comes out") == 16


# ---------- the report ----------
def test_every_answer_combination_builds():
    states = [[], ["In heat (yowling, restless)"], ["Pregnant or might be"], ["Nursing kittens"], ["Pregnant or might be", "Nursing kittens"]]
    for st in states:
        for b in (1, 5, 6, 9, None):
            for c in (["None"], ["Losing weight"], ["Not eating"]):
                for n in ("luna", "mochi"):
                    a = cat(n, sex="Female", spay_neuter="Not Spayed / Neutered", pregnant=st, concerns=c, **(checks(b) if b else {}))
                    t = page(build(a))
                    assert "{c." not in t and "None lb" not in t and "{{" not in t, (st, b, c)


def test_long_sections_can_fold_and_sources_are_cat_sources():
    r = build(cat())
    assert r["content"]["collapsible"] and "<details class='sec'" in report.to_html(r)
    lib = list(csv.DictReader(open(os.path.join(HERE, "..", "engine", "cat", "data", "cat-reference-library.csv"), encoding="utf-8")))
    assert len(lib) == 44 and all("cat" in x["species"] or x["species"] == "all" for x in lib)
    assert not [x["source"] for x in lib if "canine" in x["source"].lower() or re.search(r"for dogs\b(?! and cats)", x["source"].lower())]


def test_omega3_has_no_amount():
    a = cat(concerns=["Limping or not jumping like before"])
    assert "Your vet can say whether it suits Kitty" in page(build(a)) and not re.search(r"\d+ mg", " ".join(str(c) for c in build(a)["content"]["careplan"]["cards"] if c["title"] == "Supplements"))


@pytest.mark.parametrize("text", ["on painkillers", "ate a painkiller", "ate a pill", "swallowed a tablet", "given human medication", "licked medicine"])
def test_cats_stop_on_medicine_words_until_the_owner_says_prescribed(text):
    assert build(cat(concerns=["None"], concerns_other=text))["aborted"]


# ---------- Cat v1.2 (Dr. Anil, 24-25 December 2026) ----------
KITTEN = {"years": 0, "months": 5}


@pytest.mark.parametrize("eating,adult,kitten", [("Yes", None, None), ("No, nothing for 12 hours", "U3", "U2"), ("No, nothing for 24 hours", "U2", "U2"), ("No, nothing for 2 days or more", "U1", "U1")])
def test_is_your_cat_eating(eating, adult, kitten):
    get = lambda a: next((v for k, v in bands(a).items() if "not_eating" in k), None)
    assert get(cat(eating=eating)) == adult and get(cat(eating=eating, age=KITTEN)) == kitten


@pytest.mark.parametrize("extra", [dict(concerns=["Weak or wobbly"]), dict(concerns=["Vomiting again and again, or for over 24 hours"]), dict(concerns=[urgency.YELLOW]),
                                   dict(concerns_other="her gums are yellow"), dict(concerns_other="she is weak"), dict(concerns_other="he keeps vomiting")])
def test_not_eating_with_another_serious_sign_stops(extra):
    assert build(cat(eating="No, nothing for 12 hours", **extra))["aborted"] and urgency.emergency_selected(cat(eating="No, nothing for 12 hours", **extra))
    assert not build(cat(eating="Yes", **extra))["aborted"]


def test_not_eating_cat_gets_no_body_score_or_calories():
    r = build(cat(eating="No, nothing for 24 hours"))
    t = page(r)
    assert "nutritional" not in r["scores"]["areas"] and "nutrition" not in r["scores"] and "weight_over" not in r["findings"]
    assert "isn't eating and needs a vet today" in t and "of 9" not in t and "over ideal" not in t
    ask = next(f for f in __import__("engine.cat.inputs", fromlist=["FIELDS"]).FIELDS if f["id"] == "bcs_ribs")["show_if"]
    assert ask(cat()) and not ask(cat(eating="No, nothing for 24 hours"))


def test_older_answers_about_eating_still_work():
    a = cat(concerns=["Hasn't eaten anything in 2 days or more"]); a.pop("eating")
    assert build(a)["aborted"]
    b = cat(concerns=["Not eating"]); b.pop("eating")
    assert bands(b)["concern_not_eating_cat"] == "U3"


def test_new_signs_and_bands():
    assert build(cat(concerns=[urgency.SOME_PEE]))["aborted"] and build(cat("simba", concerns=[urgency.SOME_PEE]))["aborted"]
    assert bands(cat(concerns=[urgency.YELLOW]))["yellow_gums"] == "U2" and bands(cat(concerns=[urgency.NO_HAIRBALL]))["concern_u3"] == "U3"
    assert bands(cat(concerns=[urgency.NO_HAIRBALL], conditions=["Asthma"]))["asthma_flare"] == "U2"
    assert bands(cat(living="Indoors only", heartworm="No"))["heartworm_cat"] == "U4" and bands(cat(living="Mostly outdoors", heartworm="No"))["heartworm_cat"] == "U3"
    heat = dict(spay_neuter="Not Spayed / Neutered", recent_heat="Yes")
    assert bands(cat(concerns=["Vomiting"], **heat))["after_heat_u2"] == "U2" and "after_heat_u2" not in bands(cat(**heat))


def test_deworming_older_cats_and_monthly_check():
    assert "CM16" in build(cat(dewormed="No"))["rules_fired"] and "CM16" in build(cat(dewormed="Not sure"))["rules_fired"] and "CM16" not in build(cat(dewormed="Yes"))["rules_fired"]
    assert bands(cat(dewormed="No")) == bands(cat(dewormed="Yes"))
    assert "In some older cats a 6 can be fine" in page(build(cat(age={"years": 13, "months": 0}))) and "In some older cats" not in page(build(cat()))
    assert "once a month" in page(build(cat("simba"))) and "Body check: ribs" not in page(build(cat()))


@pytest.mark.parametrize("name,score", [("kitty", 70), ("luna", 79), ("nala", 73), ("willow", 76)])
def test_v12_sample_scores(name, score):
    assert build(cat(name))["scores"]["overall"] == score


# ---------- 29 December 2026: medicine words in context, as for dogs; typed "not eating" ----------
@pytest.mark.parametrize("text,kind", [("My cat is taking prescribed painkillers.", "ok"), ("My vet prescribed human medication.", "ok"), ("My cat ate human painkillers.", "stop"),
                                       ("My cat accidentally swallowed medication.", "stop"), ("My cat received an overdose of prescribed medication.", "stop"), ("painkillers", "ask"),
                                       ("she ate her pill with breakfast", "ask"), ("ate my pills", "stop"), ("too much of his thyroid medicine", "stop"), ("not on painkillers", None)])
def test_cat_medicine_words_are_read_in_context(text, kind):
    for box, check in urgency.MED_FIELDS.items():
        a = cat(concerns=["None"], **{box: text})
        f = next(f for f in inputs.FIELDS if f["id"] == check)
        assert f["show_if"](a) == (kind == "ask") and f["required"]
        assert build(a)["aborted"] == (kind in ("stop", "ask")) and build(dict(a, **{check: urgency.MED_OK}))["aborted"] == (kind == "stop")
        assert build(dict(a, **{check: "Not sure"}))["aborted"] == (kind in ("stop", "ask"))


def test_named_painkillers_always_stop_a_cat():
    for t in ("I gave my cat ibuprofen", "ate tylenol", "acetaminophen"):
        assert build(cat(concerns=["None"], concerns_other=t, med_check=urgency.MED_OK))["aborted"], t


def test_typed_not_eating_with_a_serious_sign_stops():
    for t in ("won't eat, very weak", "not eating and yellow gums", "stopped eating, keeps vomiting"):
        assert build(cat(concerns=["None"], eating="Yes", concerns_other=t))["aborted"], t
    for t in ("not eating much, a bit weak", "eating well but weak", "won't eat treats, weak"):
        assert not build(cat(concerns=["None"], eating="Yes", concerns_other=t))["aborted"], t
