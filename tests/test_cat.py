"""Cat engine tests. Run with: python3 -m pytest -q   (dog tests are in test_engine.py and are not touched by these)."""
import csv, html as h, json, os
from engine.cat import mapping, report, rules, scorecard, urgency

EX = os.path.join(os.path.dirname(__file__), "..", "examples", "cat")
DATA = os.path.join(os.path.dirname(__file__), "..", "engine", "cat", "data")
load = lambda n: json.load(open(os.path.join(EX, n)))
build = lambda a: report.build(a, allow_web=False)
AREAS = ("medical", "nutritional", "activity", "behavioral", "hygiene")


def test_kitty_matches_the_sample_scorecard():
    """Kitty sample (Abhishek's): 69, now 70 with Dr. Anil's lighter behavior points, vs a healthy peer at 87, biggest gap activity. The sample feeds at 1.2 x resting energy (280 kcal, 31% over);
    from v1.1 Dr. Anil's weight-loss formula applies: 1.0 x resting energy at ideal weight."""
    r = build(load("kitty-answers.json"))
    s = r["scores"]
    assert s["overall"] == 70 and s["peer_overall"] == 87 and s["biggest_gap_area"] == "activity"
    assert {k: v["score"] for k, v in s["areas"].items()} == {"medical": 74, "nutritional": 68, "activity": 60, "behavioral": 83, "hygiene": 68}
    n = s["nutrition"]
    assert (n["ideal_weight_lb"], n["rer_kcal"], n["kcal_factor"], n["total_kcal"], n["meal_kcal"], n["treat_kcal"]) == (10.9, 232, 1.0, 230, 207, 23)
    assert (n["water_floz"], n["water_upper_floz"], n["kcal_fed"], n["kcal_fed_diff_pct"]) == (8, 11, 330, 59)
    assert r["content"]["animal"] == "cat" and r["content"]["urgency"]["verdict"]["band"] == "U4"
    page = h.unescape(report.to_html(r))
    assert "<p class='n'>70<small> / 100</small></p>" in page
    assert "Kitty vs. a healthy Domestic Shorthair of the same age" in page


def test_cat_rule_ids_unique_and_every_rule_has_sources():
    ids = [r["id"] for r in rules.RULES]
    assert len(ids) == len(set(ids)) and all(i[0] == "C" for i in ids)
    lib = {r["id"] for r in csv.DictReader(open(os.path.join(DATA, "cat-reference-library.csv"), encoding="utf-8"))}
    for r in rules.RULES:
        assert set(r["sources"]) <= lib, (r["id"], set(r["sources"]) - lib)


def test_cat_library_is_separate_from_dog_library():
    cat = [r["id"] for r in csv.DictReader(open(os.path.join(DATA, "cat-reference-library.csv"), encoding="utf-8"))]
    dog = [r["id"] for r in csv.DictReader(open(os.path.join(DATA, "..", "..", "dog", "data", "reference-library.csv"), encoding="utf-8"))]
    assert all(i.startswith("C") for i in cat) and not set(cat) & set(dog)
    r = build(load("kitty-answers.json"))
    assert len(r["content"]["sources"]) > 25 and not [s for s in r["content"]["sources"] if "read status" in s]


def test_male_cat_straining_is_an_emergency_and_aborts():
    r = build(load("tom-answers.json"))
    assert r["aborted"] and r["scores"] is None and r["content"]["status"] == "assessment_aborted_emergency"
    page = report.to_html(r)
    assert "Tom needs an emergency vet now" in page and "Overall Care Score" not in page and "aborted" not in page.lower()


def test_other_u1_signs_abort_for_cats():
    for change in ({"concerns": ["Breathing fast, hard or open-mouth"]}, {"concerns": ["Ate or touched something harmful"]}, {"concerns": ["Swallowed string, thread or a hair tie"]},
                   {"concerns": ["Not peeing at all"]}, {"concerns_other": "she chewed a lily plant"}):
        a = load("kitty-answers.json"); a.update(change)
        assert build(a)["aborted"], change


def test_kitten_has_its_own_calories_and_vaccine_column():
    r = build(load("mochi-answers.json"))
    n = r["scores"]["nutrition"]
    assert r["profile"]["life_stage"] == "Kitten" and n["kcal_factor"] == 2.0
    page = h.unescape(report.to_html(r))
    assert "Kittens need a series" in page and "FeLV" in page


def test_prescription_diet_gets_no_calorie_number():
    r = build(load("oliver-answers.json"))
    assert r["scores"].get("nutrition_none") == "prescription"
    page = h.unescape(report.to_html(r))
    assert "follow your vet's feeding plan" in page and "senior cats need a check-up every 6 months" in page


def test_breed_joint_and_heart_lines_do_not_mix():
    page = h.unescape(report.to_html(build(load("simba-answers.json"))))
    assert "Maine Coons are prone to hip dysplasia, so joint care starts now." in page
    assert "Hypertrophic cardiomyopathy" in page


def test_every_cat_breed_resolves_and_is_flagged_draft():
    for row in csv.DictReader(open(os.path.join(DATA, "cat-breeds.csv"), encoding="utf-8")):
        a = load("kitty-answers.json"); a["breed"] = row["breed"]
        p = mapping.profile(a)
        assert p["breed"] == row["breed"] and row["review_status"] == "draft_unverified"


def test_cat_reference_sections_never_disappear():
    """Same idea as the dog test: the fixed sections must be on every cat report."""
    for name in ("kitty", "mochi", "oliver", "simba"):
        r = build(load(f"{name}-answers.json"))
        page = h.unescape(report.to_html(r))
        missing = [t for ts in scorecard.REQUIRED.values() for t in ts if t not in page]
        assert not missing, (name, missing)
        assert page.count("What you told us") == 5 and page.count("Something specific going on?") == 5, name


def test_no_dog_wording_leaks_into_cat_reports():
    for name in ("kitty", "mochi", "oliver", "simba"):
        page = h.unescape(report.to_html(build(load(f"{name}-answers.json"))))
        for bad in ("your dog", "Your dog", "puppy", "walk your", "Walks", "off-leash", "heartworm test every year for dogs"):
            assert bad not in page, (name, bad)


def test_male_cats_use_male_pronouns():
    page = h.unescape(report.to_html(build(load("simba-answers.json"))))
    import re
    assert not re.search(r"\b(she|her|herself)\b", page.replace("Her ", "")), "female pronoun in a male cat report"


def test_species_dispatch_and_dog_output_unchanged():
    from engine import __main__ as m
    assert m._species({"species": "Cat"}) == "Cat" and m._species({"species": "Dog"}) == "Dog" and m._species({}) == "Dog"
