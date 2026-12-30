"""Ferret, gerbil, rat, mouse and chinchilla engine tests. Run with: python3 -m pytest -q tests

tests/small_mammals_2_review.json holds the signs, levels, points and cards of Clinical Review Small Mammals 2 v1.0. When the vet changes the document, change it too.
"""
import collections, datetime, html as h, importlib, json, os, random, re
import pytest
from engine import intake
from engine import __main__ as cli
from engine.shared import core

ROOT = os.path.join(os.path.dirname(__file__), "..")
NOW = datetime.datetime(2026, 12, 30, 9, 0)
# scored samples in the order healthy, young, overweight senior, pregnant; then the emergency sample, the source prefix and the young
SPECIES = {"ferret": (["bandit", "noodle", "maple", "willow"], "ziggy", "FR", "kits"), "gerbil": (["pippin", "tumble", "clementine", "hazelnut"], "dash", "GB", "pups"), "rat": (["remy", "pixel", "ginger", "olive"], "biscuit", "RT", "pups"),
           "mouse": (["poppy", "jasper", "truffle", "clover"], "pepper", "MS", "pups"), "chinchilla": (["pebble", "smokey", "duchess", "luna"], "storm", "CH", "kits")}
NAMES = [(s, n) for s, v in SPECIES.items() for n in v[0]]
REVIEW = json.load(open(os.path.join(os.path.dirname(__file__), "small_mammals_2_review.json"), encoding="utf-8"))
DOC_ONLY = {"FR19", "GB15"}                              # household numbers: used in the review document, not in a report
LEAK = re.compile(r"\b(None|nan|True|False)\b(?! fed| or rare| needed| at all| for now|, or far)|[{}^]|\*\*")
mod = lambda s, m: importlib.import_module(f"engine.{s}.{m}")
load = lambda s, n: json.load(open(os.path.join(ROOT, "examples", s, n + "-answers.json"), encoding="utf-8"))
build = lambda s, a: mod(s, "report").build(a, now=NOW)
page = lambda s, r: h.unescape(mod(s, "report").to_html(r))
text = lambda s, r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", mod(s, "report").to_html(r), flags=re.S)))
bands = lambda r: {x["id"]: x["band"] for x in r["content"]["urgency"]["findings"]}


def with_(s, n, **k):
    a = load(s, n)
    a.update(k)
    return {x: v for x, v in a.items() if v is not None}


SCORES = {"bandit": ([88, 88, 85, 85, 85], 87), "noodle": ([61, 80, 75, 60, 85], 72), "maple": ([80, 64, 80, 85, 73], 76), "willow": ([88, 88, None, 85, 85], 87),
          "pippin": ([88, 88, 85, 85, 85], 87), "tumble": ([68, 82, 71, 77, 85], 76), "clementine": ([80, 31, 79, 75, 64], 64), "hazelnut": ([88, 88, None, 85, 85], 87),
          "remy": ([88, 88, 85, 85, 85], 87), "pixel": ([80, 85, 65, 73, 69], 76), "ginger": ([70, 42, 82, 85, 71], 68), "olive": ([88, 88, None, 85, 85], 87),
          "poppy": ([88, 88, 85, 85, 85], 87), "jasper": ([76, 73, 70, 71, 80], 74), "truffle": ([80, 19, 77, 66, 72], 61), "clover": ([88, 88, None, 85, 85], 87),
          "pebble": ([88, 88, 85, 85, 85], 87), "smokey": ([77, 59, 67, 81, 85], 72), "duchess": ([80, 58, 75, 71, 59], 69), "luna": ([88, 88, None, 85, 85], 87)}


@pytest.mark.parametrize("s,n", NAMES)
def test_sample_scores(s, n):
    sc = build(s, load(s, n))["scores"]
    assert ([sc["areas"].get(k, {}).get("score") for k in core.AREAS], sc["overall"]) == SCORES[n]


# ---------------- the engine matches the review document ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_signs_and_levels_match_the_review(s):
    u, doc = mod(s, "urgency"), REVIEW[s]
    assert len(u.U1) == len(doc["u1"]) and collections.Counter(b for _, b, *_ in u.ROWS) == collections.Counter(b for _, b in doc["other"])
    ours = {x: "U1" for _, ns, short, *_ in u.U1 for x in ns + (short,)}
    ours.update({x: b for _, b, ns, short, *_ in u.ROWS for x in ns + (short,)})
    split = {"Blood in the pee, pain when peeing, or bleeding from the vulva": "Blood in the pee, or pain when peeing", "Hair loss on the tail, rump or back, or a swollen vulva in a spayed female": "Hair loss on the tail, rump or back",
             "Discharge from the vulva, or a swollen lower belly in a female": "Discharge from the vulva"}
    for sign, band in [(x, "U1") for x in doc["u1"]] + doc["other"]:
        assert ours.get(split.get(sign, sign)) == band, (sign, band)


@pytest.mark.parametrize("s", SPECIES)
def test_points_and_cards_match_the_review(s):
    pts = collections.Counter((a, -p) for a, _, p, _ in mod(s, "rubric").POINTS)
    assert pts == collections.Counter((a, int(p)) for a, p in REVIEW[s]["points"])
    assert [[r["id"], r["title"]] for r in mod(s, "rules").RULES] == REVIEW[s]["cards"]


def test_targets():
    t = lambda s, n, **k: build(s, with_(s, n, **k))["scores"]["targets"]
    a = lambda s, n, **k: build(s, with_(s, n, **k))["scores"]["areas"]["activity"]["score"]
    assert t("ferret", "bandit")["food"] == "about half a cup" and all("food" not in t("ferret", n) for n in ("noodle", "willow")) and "food" not in t("ferret", "bandit", body_condition="Thin")
    assert [a("ferret", "bandit", out_hours=x) for x in (2, 1, 0)] == [85, 75, 65] and a("ferret", "bandit", cage_height=20) == 75 and a("ferret", "bandit", cage_height=20, enclosure="Free-roam room") == 85
    assert [t("gerbil", "pippin", group_size=x)["tank_gallons"] for x in (1, 2, 3, 5)] == [20, 20, 25, 35] and [a("gerbil", "pippin", tank_gallons=x) for x in (20, 18, 10)] == [85, 83, 74]
    assert [t("rat", "remy", group_size=x)["cage_sqin"] for x in (1, 2, 3)] == [576, 576, 864] and [a("rat", "remy", out_minutes=x) for x in (30, 15, 0)] == [85, 80, 75] and a("rat", "remy", cage_height=12) == 74
    assert [t("mouse", "poppy", group_size=x)["cage_sqin"] for x in (1, 3, 5)] == [324, 324, 524]
    assert t("chinchilla", "pebble")["pellets"] == "1-2 tablespoons" and "pellets" not in t("chinchilla", "luna") and [a("chinchilla", "pebble", out_minutes=x) for x in (60, 30, 0)] == [85, 80, 75]


def test_company_points():
    b = lambda s, n, **k: build(s, with_(s, n, **k))["scores"]["areas"]["behavioral"]["score"]
    assert b("gerbil", "pippin", company="No, lives alone", alone_why="Yes") == 85 and b("gerbil", "pippin", company="No, lives alone", alone_why="No") == 79
    assert b("mouse", "poppy", company="No, lives alone") == 77 and b("mouse", "poppy", company="No, lives alone", sex="Male", breeding_status=None) == 85
    assert b("rat", "remy", company="No, lives alone") == 73 and b("chinchilla", "pebble", company="No, lives alone") == 81 and b("ferret", "bandit", company="No, lives alone") == 82


def test_life_stages():
    f = lambda s, n, y, m: build(s, with_(s, n, age={"years": y, "months": m}))["profile"]["life_stage"]
    for s, n, senior in (("ferret", "bandit", 72), ("gerbil", "pippin", 22), ("rat", "remy", 20), ("mouse", "poppy", 18), ("chinchilla", "pebble", 108)):
        assert (f(s, n, *divmod(senior - 1, 12)), f(s, n, *divmod(senior, 12))) == ("Adult", "Senior")


# ---------------- urgency ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_emergency_sample_stops(s):
    r = build(s, load(s, SPECIES[s][1]))
    p = page(s, r)
    assert r["aborted"] and r["scores"] is None and "needs an emergency vet now" in p and "Overall Care Score" not in p and "aborted" not in p.lower()
    assert not LEAK.search(text(s, r))


@pytest.mark.parametrize("s,sign", [(s, x) for s in SPECIES for x in mod(s, "urgency").SIGNS.emergency])
def test_every_emergency_sign_stops(s, sign):
    n = SPECIES[s][0][0 if sign.startswith("Male:") else 3]
    r = build(s, with_(s, n, concerns=[sign]))
    assert r["aborted"] and all(i.endswith("_u1") for i in r["rules_fired"]) and sign in page(s, r)


@pytest.mark.parametrize("s,sign,band", [(s, x, b) for s in SPECIES for _, b, ns, *_ in mod(s, "urgency").ROWS for x in ns])
def test_every_other_sign_reaches_its_level(s, sign, band):
    n = SPECIES[s][0][0 if sign.startswith("Male:") else 3]
    a = with_(s, n, concerns=[sign], breeding_status=None if sign.startswith("Male:") else "Pregnant or might be" if sign.startswith("Pregnant for") else "No")
    if s == "ferret":
        a["spay_neuter"] = "Spayed / Neutered" if "spayed female" in sign else "Not Spayed / Neutered"
    r = build(s, a)
    assert not r["aborted"] and r["content"]["urgency"]["verdict"]["band"] == band and sign in page(s, r)


def test_the_sign_list_fits_the_earlier_answers():
    shown = lambda s, n, start, **k: any(x.startswith(start) for x in mod(s, "urgency").SIGNS.for_(with_(s, n, **k)))
    for s, (names, *_rest) in SPECIES.items():
        assert shown(s, names[3], "Pregnant for") and not shown(s, names[3], "Pregnant for", breeding_status="No") and not shown(s, names[3], "Pregnant for", spay_neuter="Spayed / Neutered", breeding_status=None) and not shown(s, names[0], "Pregnant for", sex="Male", breeding_status=None)
    assert not shown("ferret", "willow", "Swollen vulva in a spayed") and shown("ferret", "maple", "Swollen vulva in a spayed")


TYPED = {"ferret": ["he can't breathe", "she collapsed", "won't wake up", "had a seizure", "he can't pee", "ate foam", "ate an eraser", "he swallowed something", "got into the Tylenol and ate Tylenol", "black poop today"],
         "gerbil": ["can't breathe", "collapsed", "won't wake up", "is bleeding", "seizure this morning", "got stepped on", "the cat got him", "ate some chocolate"], "rat": ["he is gasping", "collapsed", "is bleeding", "had a seizure", "my brother stepped on him", "ate chocolate"],
         "mouse": ["can't breathe", "won't wake up", "the cat got him", "ate chocolate", "had a seizure"], "chinchilla": ["she is not eating", "no poop", "hasn't pooped", "overheated", "he is bloated", "can't breathe", "has a hair ring", "collapsed", "a dog bit her", "leg caught in the cage"]}
CALM = {"ferret": ["never had a seizure", "loves foam tunnels", "eating well", "no poison in the house"], "gerbil": ["never had a seizure", "eats well", "not bleeding"], "rat": ["red tears now and then", "never had a seizure", "no poison in the house"], "mouse": ["never had a seizure", "sleeps a lot by day"],
        "chinchilla": ["eating hay well", "never bloated", "never overheated", "no hair ring found"]}


@pytest.mark.parametrize("s,typed", [(s, x) for s, v in TYPED.items() for x in v])
def test_typed_emergencies_stop(s, typed):
    assert build(s, with_(s, SPECIES[s][0][0], concerns_other=typed))["aborted"]


@pytest.mark.parametrize("s,typed", [(s, x) for s, v in CALM.items() for x in v])
def test_ordinary_notes_do_not_stop(s, typed):
    assert not build(s, with_(s, SPECIES[s][0][0], condition_notes=typed))["aborted"]


def test_answers_reach_the_verdict():
    f = lambda s, n, **k: bands(build(s, with_(s, n, **k)))
    assert f("ferret", "bandit", vac_rabies="Overdue")["vaccines"] == "U3" and f("ferret", "bandit", heartworm="Some months")["heartworm"] == "U4" and f("ferret", "bandit", teeth="Pawing at the mouth")["teeth"] == "U2" and f("ferret", "bandit", appetite="Eating less")["less"] == "U2"
    assert f("ferret", "willow", breeding_status="No", in_heat="Yes, 2 weeks or more")["long_heat"] == "U2" and "long_heat" not in f("ferret", "willow", breeding_status="No", in_heat="Yes, under 2 weeks")
    assert f("rat", "olive", breeding_status="No", age={"years": 0, "months": 5})["spay"] == "U4" and f("rat", "remy", ears=["Head tilt or balance problems"])["tilt"] == "U2" and f("rat", "remy", enclosure="Glass tank or plastic bin")["glass"] == "U5"
    assert f("mouse", "poppy", company="Yes, males and females together")["mixed_sexes"] == "U3" and f("mouse", "poppy", behaviors=["Fights"])["fights"] == "U3" and f("mouse", "poppy", behaviors=["Runs in circles"])["tilt"] == "U2" and f("mouse", "poppy", water="Sometimes runs out")["water"] == "U5"
    assert f("chinchilla", "pebble", droppings="None in 12 hours") == {"nodrop_u1": "U1"} and f("chinchilla", "pebble", droppings="Fewer or smaller")["less"] == "U2" and f("chinchilla", "luna", appetite="Eating less") == {"birth_u1": "U1"} and f("chinchilla", "pebble", hay="Little or none")["hay"] == "U5"
    assert f("gerbil", "pippin", humidity="50% or more")["room"] == "U5" and f("gerbil", "pippin", skin=["Itching"])["skin"] == "U4" and f("gerbil", "pippin", body_condition="Very thin")["very_thin"] == "U2"


# ---------------- sex, pregnancy, rest ----------------
@pytest.mark.parametrize("s,n", NAMES)
@pytest.mark.parametrize("sex", ["Female", "Male"])
def test_reports_use_the_pets_own_sex(s, n, sex):
    a = with_(s, n, sex=sex, breeding_status=None if sex == "Male" else "No", in_heat=None, hair_ring=None, conditions=["None"], household=["None of these"], company=None)
    t = text(s, build(s, a)).split("Sources ")[0]
    for w in (["penis", "hair ring"] if sex == "Female" else ["vulva", "womb", "ovary", "spayed female"]):
        assert not re.search(r"\b" + w, t, re.I), (w, re.search(".{40}" + w + ".{30}", t, re.I))
    wrong = r"\b(he|his|him|himself)\b" if sex == "Female" else r"\b(she|her|hers|herself)\b"
    x = re.search(".{0,40}" + wrong + ".{30}", t, re.I)
    assert not x, x


@pytest.mark.parametrize("s", SPECIES)
@pytest.mark.parametrize("state", ["Pregnant or might be", "Nursing"])
def test_pregnancy_and_nursing(s, state):
    kits = SPECIES[s][3]
    r = build(s, with_(s, SPECIES[s][0][3], breeding_status=state if state.startswith("Preg") else f"Nursing {kits}", body_condition="Obese"))
    t = text(s, r)
    assert "activity" not in r["scores"]["areas"] and "Weight-loss plan" not in t and "overweight" not in bands(r) and r["scores"]["areas"]["nutritional"]["score"] == 88 and "days" in t and "No limit shown" in t


@pytest.mark.parametrize("s", SPECIES)
def test_rest_and_an_empty_check(s):
    n = SPECIES[s][0][0]
    r = build(s, with_(s, n, vet_rest="Yes"))
    assert "activity" not in r["scores"]["areas"] and "vet-ordered rest" in text(s, r)
    req = {x["id"] for x in mod(s, "inputs").FIELDS if x["required"]}
    a = {k: v for k, v in load(s, n).items() if k in req}
    a.update(body_condition="Not sure", vet_rest="Yes")
    r = build(s, a)
    assert not r["scores"]["areas"] and "aren't enough answers to score" in text(s, r)


# ---------------- questionnaire ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_question_order(s):
    fields = mod(s, "inputs").FIELDS
    ids, steps = [f["id"] for f in fields], [f["step"] for f in fields]
    assert steps == sorted(steps) and len(ids) == len(set(ids)) and set(steps) == set(mod(s, "inputs").STEP_TITLES)
    assert ids.index("weight_unit") + 1 == ids.index("weight_value") and ids.index("breeding_status") == ids.index("sex") + 2


@pytest.mark.parametrize("s,n", NAMES + [(s, v[1]) for s, v in SPECIES.items()])
def test_samples_run_from_the_keyboard(s, n, monkeypatch, capsys):
    """Type the whole sample through the real prompts and get the same answers back."""
    inp, a, real, replies = mod(s, "inputs"), load(s, n), intake.ask_field, {}

    def spy(f, ans):
        o, v, t = inp.options(f, ans), a.get(f["id"]), f["type"]
        replies["q"] = [""] if v is None else [str(o.index(v) + 1)] if t == "single" else [",".join(str(o.index(x) + 1) for x in v)] if t == "multi" else [str(v["years"]), str(v["months"])] if t == "age" else [v, "1"] if t == "breed" else [", ".join(v)] if t == "textlist" else [str(v)]
        return real(f, ans)
    monkeypatch.setattr(intake, "ask_field", spy)
    monkeypatch.setattr("builtins.input", lambda p="": replies["q"].pop(0) if replies["q"] else "")
    try:
        got = intake.run(s)
    finally:
        intake._use("Dog")
    if n == SPECIES[s][1]:
        assert got["_aborted"]
    else:
        assert {k: v for k, v in got.items() if not k.startswith("_")} == a


@pytest.mark.parametrize("s", SPECIES)
def test_command_line(s, tmp_path, capsys):
    out, n = tmp_path / "x.html", SPECIES[s][0][0]
    cli.main(["--answers", os.path.join(ROOT, "examples", s, n + "-answers.json"), "--out", str(out), "--json"])
    assert f"Health Scorecard: {n.capitalize()}" in out.read_text(encoding="utf-8") and f"your {s}" in out.read_text(encoding="utf-8")
    cli.main(["--rules", "--species", s])
    assert f"| {SPECIES[s][2]}M01 |" in capsys.readouterr().out


# ---------------- content rules ----------------
@pytest.mark.parametrize("s", SPECIES)
def test_sources(s):
    lib, pre = core.library(mod(s, "report")), SPECIES[s][2]
    rules_, u = mod(s, "rules").RULES, mod(s, "urgency")
    assert all(re.fullmatch(pre + r"\d\d", i) and e["claim_supported"] and e["date_checked"] and (e["url"].startswith("https://") or e["tier"] == "Internal") for i, e in lib.items())
    used = {x for r in rules_ for x in r["sources"]} | {x for row in u.U1 + u.ROWS for x in row[-1]} | {v for r in mod(s, "mapping").breeds().values() for k, v in r.items() if k.endswith("_source") and v} | {i for n in SPECIES[s][0] for i in build(s, load(s, n))["content"]["source_ids"]}
    assert used <= set(lib) and set(lib) - used <= DOC_ONLY, set(lib) - used


@pytest.mark.parametrize("s,n", NAMES)
@pytest.mark.parametrize("change", [{}, {"vet_rest": "Yes"}, {"body_condition": "Very thin"}, {"body_condition": "Obese"}])
def test_required_sections_sources_and_no_leftovers(s, n, change):
    r = build(s, with_(s, n, **change))
    c, p, t, lib = r["content"], page(s, r), text(s, r), core.library(mod(s, "report"))
    missing = [x for xs in mod(s, "scorecard").REQUIRED.values() for x in xs if x not in p]
    assert not missing, missing
    assert t.count("What you told us") == 5 and t.count("Something specific going on?") == 5
    cited = core.cited([(a["key"], a["blocks"]) for a in c["areas"]])
    assert len(cited) > 25 and all(src and set(src) <= set(lib) for _, _, src in cited)
    for bad in ("your dog", "your cat", "your hamster", "your rabbit", "mouses", "puppy", "kitten ", "{{", "}}", "()", "..", "; ;", "clinically validated") + (() if s == "ferret" else ("heartworm",)):
        assert bad not in t.replace("kitten food", ""), bad
    leak = LEAK.search(t)
    assert not leak, t[max(0, leak.start() - 60):leak.end() + 40]


@pytest.mark.parametrize("s", SPECIES)
def test_random_answers_never_crash(s):
    rnd, inp, u = random.Random(11), mod(s, "inputs"), mod(s, "urgency")
    kinds = [r["breed"] for r in mod(s, "mapping").breeds().values()]
    seen = set()
    for _ in range(500):
        a = {"species": s.capitalize()}
        for f in inp.FIELDS[1:]:
            if not inp.visible(f, a) or (not f["required"] and rnd.random() < 0.25):
                continue
            t, o = f["type"], inp.options(f, a)
            if t == "breed": v = rnd.choice(kinds)
            elif f["id"] == "concerns": v = rnd.choice([["None"], ["None"], [rnd.choice([x for x in o[1:] if x not in u.SIGNS.emergency])], rnd.sample(o[1:], 2)])
            elif t == "single": v = rnd.choice(o)
            elif t == "multi": v = rnd.sample(o, rnd.randint(1, min(3, len(o))))
            elif t == "number": v = round(rnd.uniform(f["min"], f["max"]), 1)
            elif t == "age": v = {"years": rnd.choice([0, 0, 1, 2, 4, 6, 9]), "months": rnd.randint(0, 11)}
            elif t == "textlist": v = ["Something"]
            else: v = "Sam"
            a[f["id"]] = v
        r = build(s, a)
        t = text(s, r)
        leak = LEAK.search(t)
        assert not leak, (t[max(0, leak.start() - 80):leak.end() + 40], a)
        if not r["aborted"]:
            seen |= set(r["rules_fired"])
            assert all(0 <= v["score"] <= 100 for v in r["scores"]["areas"].values())
    assert {r["id"] for r in mod(s, "rules").RULES} <= seen, {r["id"] for r in mod(s, "rules").RULES} - seen        # every card can appear


@pytest.mark.parametrize("species", ["ferret", "gerbil", "rat", "mouse", "chinchilla"])
def test_a_spayed_female_is_not_asked_about_giving_birth(species):
    signs = importlib.import_module(f"engine.{species}.urgency").SIGNS
    seen = lambda sex, fixed: any("giving birth" in s for s in signs.for_({"sex": sex, "spay_neuter": fixed}))
    assert not seen("Female", "Spayed / Neutered") and not seen("Male", "Not Spayed / Neutered")
    assert all(seen("Female", f) for f in ("Not Spayed / Neutered", "Scheduled", "Not Applicable/Unknown", None)) and seen("Not known", None)


@pytest.mark.parametrize("species", ["gerbil", "rat", "mouse", "chinchilla"])
def test_a_typed_birth_emergency_still_stops_a_spayed_female(species):
    m = importlib.import_module(f"engine.{species}.urgency")
    assert any("giving birth" in s for s in m.SIGNS.selected({"sex": "Female", "spay_neuter": "Spayed / Neutered", "concerns": [], "concerns_other": "a baby is stuck"}))
