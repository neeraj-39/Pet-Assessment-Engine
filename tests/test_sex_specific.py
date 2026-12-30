"""Each report shows only the content for the pet's own sex (22 Dec 2026 review comment). Run with: python3 -m pytest -q"""
import glob, json, os, re, html as h
import pytest
from engine import intake, render
from engine.dog import inputs, report as dog_report
from engine.cat import report as cat_report

EX = os.path.join(os.path.dirname(__file__), "..", "examples")
DOGS = [f for f in sorted(glob.glob(os.path.join(EX, "dog", "*-answers.json"))) if "rosie" not in f and "scotty" not in f]
CATS = [f for f in sorted(glob.glob(os.path.join(EX, "cat", "*-answers.json"))) if "tom" not in f and "luna" not in f]
text = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<[^>]+>", " ", render.render(r["content"]))))
SKIP_ABORTED = lambda r: r.get("aborted")

MALE_ONLY = ["blockage in males", "Males (neuter)", "vasectomy", "prostate", "For males", "male cats are the most likely", "intact male", "fathering"]
FEMALE_ONLY = ["Females (spay)", "ovary-sparing", "For females", "breast cancer", "breast-cancer", "pyometra", "urine leaking", "come into heat", "in heat"]


def _build(mod, path, sex, st):
    a = json.load(open(path))
    a.update(sex=sex, spay_neuter=st)
    a.pop("pregnant", None)
    return mod.build(a, allow_web=False)


@pytest.mark.parametrize("path", DOGS)
@pytest.mark.parametrize("st", ["Spayed / Neutered", "Not Spayed / Neutered"])
def test_dog_reports_show_only_the_pets_own_sex(path, st):
    for sex, banned in (("Male", FEMALE_ONLY), ("Female", MALE_ONLY)):
        r = _build(dog_report, path, sex, st)
        if r.get("aborted"):
            continue
        t = text(r)
        for phrase in banned:
            assert phrase not in t, f"{os.path.basename(path)} {sex} {st}: '{phrase}'"


@pytest.mark.parametrize("path", CATS)
@pytest.mark.parametrize("st", ["Spayed / Neutered", "Not Spayed / Neutered"])
def test_cat_reports_show_only_the_pets_own_sex(path, st):
    for sex, banned in (("Male", FEMALE_ONLY), ("Female", MALE_ONLY)):
        r = _build(cat_report, path, sex, st)
        if r.get("aborted"):
            continue
        t = text(r)
        for phrase in banned:
            assert phrase not in t, f"{os.path.basename(path)} {sex} {st}: '{phrase}'"


def test_spay_neuter_tables_have_one_column_for_the_pets_sex():
    for mod, path in ((dog_report, DOGS[0]), (cat_report, CATS[0])):
        for sex, col in (("Male", "When to neuter"), ("Female", "When to spay")):
            r = _build(mod, path, sex, "Not Spayed / Neutered")
            t = text(r)
            assert col in t and ("When to spay" if sex == "Male" else "When to neuter") not in t


def test_golden_retriever_table_keeps_only_the_pets_row():
    milo = os.path.join(EX, "dog", "milo-answers.json")
    male = text(_build(dog_report, milo, "Male", "Not Spayed / Neutered"))
    female = text(_build(dog_report, milo, "Female", "Not Spayed / Neutered"))
    assert "Wait until after 1 year" in male and "Leave intact, or spay at about 1 year" not in male
    assert "Leave intact, or spay at about 1 year" in female and "Wait until after 1 year" not in female


def test_sex_specific_references_only_when_the_claim_is_shown():
    milo = os.path.join(EX, "dog", "milo-answers.json")
    assert "Egenvall" not in text(_build(dog_report, milo, "Male", "Not Spayed / Neutered"))
    assert "Egenvall" not in text(_build(dog_report, milo, "Female", "Spayed / Neutered"))
    assert "Egenvall" in text(_build(dog_report, milo, "Female", "Not Spayed / Neutered"))
    kitty = os.path.join(EX, "cat", "kitty-answers.json")
    assert "Overley" not in text(_build(cat_report, kitty, "Male", "Not Spayed / Neutered"))
    assert "Overley" in text(_build(cat_report, kitty, "Female", "Not Spayed / Neutered"))


def test_what_you_told_us_uses_the_pets_wording():
    milo = os.path.join(EX, "dog", "milo-answers.json")
    m = text(_build(dog_report, milo, "Male", "Spayed / Neutered"))
    f = text(_build(dog_report, milo, "Female", "Spayed / Neutered"))
    assert "Neuter status Neutered" in m and "Spay status Spayed" in f
    assert "Spayed / Neutered" not in m and "Spayed / Neutered" not in f


def test_energy_basis_says_spayed_for_a_female():
    a = json.load(open(os.path.join(EX, "dog", "milo-answers.json")))
    a.update(sex="Female", spay_neuter="Spayed / Neutered", bcs_vet=5)
    t = text(dog_report.build(a, allow_web=False))
    assert "spayed adult" in t and "neutered adult" not in t


def test_intake_asks_spay_or_neuter_in_the_pets_words(capsys, monkeypatch):
    f = next(x for x in inputs.FIELDS if x["id"] == "spay_neuter")
    monkeypatch.setattr(intake, "_ask", lambda p="": "1")
    assert intake.ask_field(f, {"sex": "Female"}) == "Spayed / Neutered"          # the stored value does not change
    out = capsys.readouterr().out
    assert "Spay status" in out and "1. Spayed" in out and "Neutered" not in out
    intake.ask_field(f, {"sex": "Male"})
    out = capsys.readouterr().out
    assert "Neuter status" in out and "1. Neutered" in out and "Spayed" not in out
