"""Fish engine tests (freshwater and saltwater). Run with: python3 -m pytest -q tests"""
import datetime, html as h, json, os, random, re
import pytest
from engine import intake
from engine import __main__ as cli
from engine.shared import core
from engine.fish import inputs, mapping, report, rules, scorecard, urgency

ROOT = os.path.join(os.path.dirname(__file__), "..")
NOW = datetime.datetime(2026, 12, 26, 9, 0)
NAMES = ["ruby", "pickles", "coral", "indigo"]
LEAK = re.compile(r"\b(None|nan|True|False)\b|[{}]|\*\*|fishs")
LIB = core.library(report)


def load(n, **k):
    a = json.load(open(os.path.join(ROOT, "examples", "fish", n + "-answers.json"), encoding="utf-8"))
    a.update(k)
    return {x: v for x, v in a.items() if v is not None}


build = lambda a: report.build(a, now=NOW)
page = lambda r: h.unescape(report.to_html(r))
text = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", report.to_html(r), flags=re.S)))
bands = lambda n, **k: {f["id"]: f["band"] for f in build(load(n, **k))["content"]["urgency"]["findings"]}

SCORES = {"ruby": ([84, 88, 85, 85, 85], 86, "Doing well"), "pickles": ([63, 73, 55, 73, 47], 63, "Needs attention"), "coral": ([88, 88, 85, 85, 85], 87, "Doing well"), "indigo": ([55, 63, 61, 75, 54], 61, "Needs attention")}


@pytest.mark.parametrize("n", NAMES)
def test_sample_scores(n):
    sc = build(load(n))["scores"]
    areas, overall, label = SCORES[n]
    assert [sc["areas"].get(k, {}).get("score") for k in core.AREAS] == areas and (sc["overall"], sc["band"]) == (overall, label)


def test_emergency_page_starts_at_the_tank():
    r = build(load("dash"))
    t = text(r)
    assert r["aborted"] and "Dash needs help now" in t and "What to do now" in t and "add water conditioner" in t and "Overall Care Score" not in t and "aborted" not in t.lower() and "nearest emergency vet" not in t


@pytest.mark.parametrize("sign", urgency.SIGNS.emergency)
def test_every_emergency_sign_stops(sign):
    r = build(load("ruby", concerns=[sign]))
    assert r["aborted"] and sign in page(r)


@pytest.mark.parametrize("sign", urgency.SIGNS.other)
def test_every_other_sign_gives_a_finding(sign):
    r = build(load("ruby", concerns=[sign]))
    assert not r["aborted"] and r["content"]["urgency"]["verdict"]["band"] in ("U2", "U3") and sign in page(r)


@pytest.mark.parametrize("typed", ["they are gasping", "all my fish are dying", "it jumped out last night", "the power went out", "I think I overdosed the medicine", "it keeps spinning"])
def test_typed_emergencies_stop(typed):
    assert build(load("ruby", concerns_other=typed))["aborted"]


@pytest.mark.parametrize("typed", ["never had white spots", "had fin rot in May, fine since", "no chlorine in our well water", "not gasping", "loves frozen shrimp"])
def test_ordinary_notes_do_not_stop(typed):
    assert not build(load("ruby", condition_notes=typed))["aborted"]


def test_water_numbers():
    assert bands("ruby", ammonia="2 or more")["ammonia_u1"] == "U1" and bands("ruby", ammonia="Above 0, under 2")["ammonia"] == "U2" and bands("ruby", nitrite="Above 0")["ammonia"] == "U2"
    assert bands("ruby", ph=5.5)["ph_crash"] == "U2" and bands("ruby", ph=6.3)["ph"] == "U4" and "ph" not in bands("ruby", ph=8.5) and bands("coral", ph=8.5)["ph"] == "U4"
    assert bands("ruby", temp_f=74)["temp"] == "U3" and bands("ruby", temp_f=68)["temp"] == "U2" and "temp" not in bands("ruby", temp_f=80)
    assert "nitrate" in bands("ruby", nitrate="20 to 69") and "nitrate" not in bands("coral", nitrate="20 to 69") and "nitrate" in bands("coral", nitrate="70 or more")
    assert bands("coral", gravity=1.03)["gravity"] == "U4" and "gravity" not in bands("coral")
    # low pH: the page must not tell the owner to do a big water change first
    t = text(build(load("ruby", ph=5.5, ammonia="Above 0, under 2")))
    assert "get expert help before you change water" in t and "Don't do a big water change first" in t


def test_a_cold_pond_is_not_a_fault():
    pond = dict(breed="Koi", housing="Outdoor pond", tank_gallons=1500, fish_count=5, fish_inches=100, sun=None)
    assert "temp" not in bands("ruby", temp_f=45, **pond) and "temp" in bands("ruby", temp_f=84, **pond)
    t = text(build(load("ruby", temp_f=45, **pond)))
    assert "Under 55°F feed every few days" in t and "Pond water follows the season" in t and "needs a heater" not in t


def test_space_needed():
    need = lambda **k: build(load("ruby", **k))["scores"]["targets"]["gallons"]
    assert need(breed="Goldfish", fish_inches=2) == 20 and need(breed="Goldfish", fish_inches=10) == 50 and need(breed="Clownfish", fish_inches=11) == 55 and need(breed="Neon tetra", fish_inches=12) == 12 and need(breed="Koi", fish_inches=60) == 600
    r = build(load("ruby", tank_gallons=None))
    assert "activity" not in r["scores"]["areas"] and "tank size or the number of inches" in text(r)
    assert "activity" not in build(load("ruby", vet_rest="Yes"))["scores"]["areas"]


def test_freshwater_and_saltwater_stay_apart():
    f, s = text(build(load("ruby"))).split("Sources ")[0], text(build(load("coral"))).split("Sources ")[0]
    assert "gravity" not in f and "zoanthid" not in f.lower() and "7.8-8.3" not in f and "6.5-9" in f
    assert "1.020-1.025" in s and "palytoxin" in s and "6.5-9" not in s


@pytest.mark.parametrize("n", NAMES)
@pytest.mark.parametrize("change", [{}, {"vet_rest": "Yes"}, {"body_condition": "Thin"}, {"body_condition": "Overweight"}, {"body_condition": "Not sure"}])
def test_required_sections_sources_and_no_leftovers(n, change):
    r = build(load(n, **change))
    c, p, t = r["content"], page(r), text(r)
    missing = [x for xs in scorecard.REQUIRED.values() for x in xs if x not in p]
    assert not missing, missing
    assert t.count("What you told us") == 5 and t.count("Something specific going on?") == 5
    cited = core.cited([(a["key"], a["blocks"]) for a in c["areas"]])
    assert len(cited) > 25 and all(src and set(src) <= set(LIB) for _, _, src in cited)
    assert set(c["source_ids"]) == {i for _, _, x in cited for i in x} | {i for f in c["urgency"]["findings"] for i in f["sources"]}
    for bad in ("your dog", "your cat", "your bird", "puppy", "kitten", "{{", "}}", "()", "..", "; ;", "clinically validated"):
        assert bad not in t, bad
    leak = LEAK.search(t)
    assert not leak, t[max(0, leak.start() - 60):leak.end() + 40]


def test_every_kind_builds_and_every_number_has_a_source():
    for row in mapping.breeds().values():
        nums = [row[k] for k in ("lifespan_yr", "adult_size_in", "min_tank_gal", "temp_low_f", "temp_high_f")]
        assert row["water"] in ("Freshwater", "Saltwater") and row["review_status"] == ("source_checked" if row["care_source"] else "draft_unverified")
        assert all(nums) and row["care_source"] in LIB and row["lifespan_source"] in LIB and row["care_url"].startswith("https://") if row["care_source"] else not any(nums), row["breed"]
        t = text(build(load("ruby" if row["water"] == "Freshwater" else "coral", breed=row["breed"])))
        assert not LEAK.search(t), row["breed"]


def test_every_library_source_is_used():
    used = {x for r in rules.RULES for x in r["sources"]} | {x for *_, src in urgency.SIGNS.u1 for x in src} | {i for n in NAMES for i in build(load(n))["content"]["source_ids"]}
    used |= {v for r in mapping.breeds().values() for k, v in r.items() if k.endswith("_source") and v} | {"FS25"}          # FS25 sets the scope: how many US homes keep fish
    assert used == set(LIB) and all(e["claim_supported"] and e["date_checked"] and (e["url"].startswith("https://") or e["tier"] == "Internal") for e in LIB.values())


def test_rule_ids():
    ids = [r["id"] for r in rules.RULES]
    want = {"FM": "medical", "FN": "nutritional", "FA": "activity", "FB": "behavioral", "FH": "hygiene"}
    assert len(ids) == len(set(ids)) and all(want[r["id"][:2]] == r["area"] and set(r["sources"]) <= set(LIB) for r in rules.RULES)


def test_random_answers_never_crash():
    rnd, breeds = random.Random(5), [r["breed"] for r in mapping.breeds().values()]
    for _ in range(600):
        a = {"species": "Fish"}
        for f in inputs.FIELDS[1:]:
            if not inputs.visible(f, a) or (not f["required"] and rnd.random() < 0.25):
                continue
            t, o = f["type"], inputs.options(f, a)
            if t == "breed": v = rnd.choice(breeds)
            elif f["id"] == "concerns": v = rnd.choice([["None"], ["None"], rnd.sample(urgency.SIGNS.other, 2), rnd.sample(o[1:], 2)])
            elif t == "single": v = rnd.choice(o)
            elif t == "multi": v = rnd.sample(o, rnd.randint(1, 3))
            elif t == "number": v = round(rnd.uniform(f["min"], f["max"]), 3)
            elif t == "age": v = {"years": rnd.choice([0, 1, 5, 30]), "months": rnd.randint(1, 11)}
            elif t == "textlist": v = ["Something"]
            else: v = "Sam"
            a[f["id"]] = v
        r = build(a)
        t = text(r).replace("None of these", "")
        leak = LEAK.search(t)
        assert not leak, (t[max(0, leak.start() - 80):leak.end() + 40], a)
        if not r["aborted"]:
            assert all(0 <= v["score"] <= 100 for v in r["scores"]["areas"].values())


def _drive(monkeypatch, answers):
    asked = []

    def ask(f, a):
        opts, v = inputs.options(f, a), answers.get(f["id"])
        asked.append(f["id"])
        if f["type"] in ("single", "multi") and v is not None:
            assert all(x in opts for x in (v if isinstance(v, list) else [v])), (f["id"], v)
        assert v is not None or not f["required"], f["id"]
        return v
    monkeypatch.setattr(intake, "ask_field", ask)
    try:
        return intake.run("fish"), asked
    finally:
        intake._use("Dog")


@pytest.mark.parametrize("n", NAMES)
def test_samples_are_valid_questionnaire_answers(n, monkeypatch, capsys):
    got, _ = _drive(monkeypatch, load(n))
    assert {k: v for k, v in got.items() if k != "_joint_risk"} == load(n)


def test_intake_stops_at_an_emergency(monkeypatch, capsys):
    got, asked = _drive(monkeypatch, load("dash"))
    assert got["_aborted"] and asked[-1] == "concerns"


def test_command_line(tmp_path, capsys):
    out = tmp_path / "x.html"
    cli.main(["--answers", os.path.join(ROOT, "examples", "fish", "ruby-answers.json"), "--out", str(out), "--json"])
    assert "Health Scorecard: Ruby" in out.read_text(encoding="utf-8")
    cli.main(["--rules", "--species", "fish"])
    assert "| FM01 |" in capsys.readouterr().out
