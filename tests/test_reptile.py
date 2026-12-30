"""Reptile engine tests (turtles and tortoises, snakes, lizards). Run with: python3 -m pytest -q tests"""
import datetime, html as h, json, os, random, re
import pytest
from engine import intake
from engine import __main__ as cli
from engine.shared import core
from engine.reptile import inputs, mapping, report, rubric, rules, scorecard, urgency

ROOT = os.path.join(os.path.dirname(__file__), "..")
NOW = datetime.datetime(2026, 12, 30, 9, 0)
NAMES = ["spike", "noodle", "shelly", "pebble", "mitsu"]
LEAK = re.compile(r"\b(None|nan|True|False)\b|[{}]|\*\*|reptiless")
LIB = core.library(report)


def load(n, **k):
    a = json.load(open(os.path.join(ROOT, "examples", "reptile", n + "-answers.json"), encoding="utf-8"))
    a.update(k)
    return {x: v for x, v in a.items() if v is not None}


build = lambda a: report.build(a, now=NOW)
page = lambda r: h.unescape(report.to_html(r))
text = lambda r: re.sub(r"\s+", " ", h.unescape(re.sub(r"<style>.*?</style>|<[^>]+>", " ", report.to_html(r), flags=re.S)))
bands = lambda n, **k: {f["id"]: f["band"] for f in build(load(n, **k))["content"]["urgency"]["findings"]}
area = lambda n, k, **c: build(load(n, **c))["scores"]["areas"].get(k, {}).get("score")

SCORES = {"spike": ([88, 88, 85, 85, 85], 87, "Doing well"), "noodle": ([68, 78, 72, 81, 47], 70, "Needs attention"), "shelly": ([63, 64, 62, 85, 40], 63, "Needs attention"),
          "pebble": ([88, 88, 85, 81, 85], 86, "Doing well"), "mitsu": ([69, 68, 59, 80, 78], 70, "Good, a few to-dos")}
FAMILY_SAMPLE = {"snake": "noodle", "lizard": "spike", "water": "shelly", "land": "pebble"}


def sample_for(sign):
    """A sample animal this sign applies to."""
    for n in ("noodle", "spike", "shelly", "pebble", "mitsu"):
        if urgency.SIGNS.allowed(sign, load(n)):
            return n


@pytest.mark.parametrize("n", NAMES)
def test_sample_scores(n):
    sc = build(load(n))["scores"]
    areas, overall, label = SCORES[n]
    assert [sc["areas"].get(k, {}).get("score") for k in core.AREAS] == areas and (sc["overall"], sc["band"]) == (overall, label)


def test_emergency_page():
    r = build(load("ziggy"))
    t = text(r)
    assert r["aborted"] and "Ziggy needs a vet now" in t and "On the way to the vet" in t and "arav.org" in t and "Don't push it back in" in t and "Overall Care Score" not in t and "aborted" not in t.lower()


@pytest.mark.parametrize("sign", urgency.SIGNS.emergency)
def test_every_emergency_sign_stops(sign):
    r = build(load(sample_for(sign), concerns=[sign]))
    assert r["aborted"] and sign in page(r)


@pytest.mark.parametrize("sign", urgency.SIGNS.other)
def test_every_other_sign_gives_a_finding(sign):
    r = build(load(sample_for(sign), concerns=[sign]))
    assert not r["aborted"] and sign in page(r) and any(sign in f["matched"] for f in r["content"]["urgency"]["findings"])


def test_signs_follow_the_kind():
    snake, lizard, turtle, tort, male = (urgency.SIGNS.for_(load(n)) for n in ("noodle", "spike", "shelly", "pebble", "spike"))
    assert urgency.SHELL in turtle and urgency.SHELL not in snake and urgency.SHELL not in lizard and urgency.FLOAT in turtle and urgency.FLOAT not in tort
    assert urgency.PYRAMID in tort and urgency.PYRAMID not in turtle and urgency.SCALE in snake and urgency.SCALE not in lizard
    assert urgency.SHED_S in snake and urgency.SHED_L in lizard and not {urgency.SHED_S, urgency.SHED_L} & set(turtle)
    assert not {urgency.BONE_L, urgency.BONE_T, urgency.EYES, urgency.LEGS, urgency.TAIL} & set(snake) and urgency.BLEED_S in snake and urgency.BLEED_T not in snake
    assert urgency.EGG not in male and urgency.EGG in snake and 12 <= len(snake) <= 25 and 12 <= len(lizard) <= 25 and 12 <= len(turtle) <= 25


def test_questions_follow_the_group():
    """Each group gets its own questions and its own option lists."""
    def asked(n, **k):
        a = load(n, **k)
        return {f["id"]: inputs.options(f, a) for f in inputs.FIELDS if inputs.visible(f, a)}
    snake, lizard, water, land = (asked(FAMILY_SAMPLE[k]) for k in ("snake", "lizard", "water", "land"))
    assert {"length_ft", "feed_every", "feed_where", "prey_size", "humid_hide", "shed", "enclosure"} <= set(snake) and not {"calcium", "greens", "multivitamin", "shell", "beak", "length_in", "land_enclosure"} & set(snake)
    assert {"calcium", "greens", "humid_hide", "shed", "enclosure", "length_in"} <= set(lizard) and not {"shell", "beak", "feed_every", "prey_size", "water_gal"} & set(lizard)
    assert {"water_gal", "basking_dock", "water_heater", "filter", "water_change", "shell", "beak", "water_f"} <= set(water) and not {"shed", "humid_hide", "cool_f", "humidity", "enclosure", "water"} & set(water)
    assert {"land_enclosure", "shell", "beak", "calcium"} <= set(land) and not {"shed", "water_gal", "enclosure", "filter"} & set(land)
    assert "Live mice or rats" in snake["foods"] and "Live insects" not in snake["foods"] and "Turtle pellets" in water["foods"] and "Grass or hay" in land["foods"]
    assert "Cuttlebone to nibble" in land["calcium"] and "Cuttlebone to nibble" not in lizard["calcium"] and "Eats every meal offered" in snake["appetite"]
    assert "Soaks in the water bowl all the time" in snake["behaviors"] and "Basks all day and won't go in the water" in water["behaviors"] and "Bare floor" in water["substrate"]
    assert "Inclusion body disease" in snake["conditions"] and "Shell rot" not in snake["conditions"] and "Pyramiding" in land["conditions"]


def test_kind_is_a_pick_list():
    f = next(f for f in inputs.FIELDS if f["id"] == "breed")
    assert f["type"] == "single"
    snakes = inputs.options(f, {"reptile_group": "Snake"})
    lizards = inputs.options(f, {"reptile_group": "Lizard"})
    turtles = inputs.options(f, {"reptile_group": "Turtle or tortoise"})
    assert snakes[0] == "Ball python" and snakes[-1] == "Other snake" and "Bearded dragon" not in snakes and 6 <= len(snakes) <= 15
    assert lizards[0] == "Bearded dragon" and lizards[-1] == "Other lizard" and 6 <= len(lizards) <= 15
    assert "Red-eared or yellow-bellied slider" in turtles and "Sulcata tortoise" in turtles and "Other water turtle" in turtles and 6 <= len(turtles) <= 15
    t = text(build(load("noodle", breed="Other snake", breed_other="Rainbow boa")))
    assert "Rainbow boa" in t or "rainbow boa" in t


def test_snake_length_is_in_feet():
    assert mapping.length_in(load("mitsu")) == 72 and "6 feet" in text(build(load("mitsu")))


@pytest.mark.parametrize("n,typed", [("noodle", "he is gasping"), ("noodle", "she went limp this morning"), ("spike", "had a seizure last night"), ("shelly", "the shell is cracked"), ("noodle", "something is hanging out of her vent"),
                                     ("noodle", "I think she is egg bound"), ("spike", "the cat sprayed bug spray near the tank"), ("pebble", "he ate some rat poison"), ("noodle", "it was bitten by the rat")])
def test_typed_emergencies_stop(n, typed):
    assert build(load(n, concerns_other=typed))["aborted"]


def test_egg_words_never_stop_a_male():
    assert not build(load("spike", concerns_other="I think he is egg bound"))["aborted"]


@pytest.mark.parametrize("typed", ["never had a seizure", "not limp, just sleepy", "he ate a pill bug", "loves hornworms", "had mites last year, fine now", "no bleeding after the toe injury"])
def test_ordinary_notes_do_not_stop(typed):
    assert not build(load("spike", condition_notes=typed))["aborted"]


def test_temperatures():
    assert bands("spike", warm_f=125)["too_hot"] == "U2" and bands("spike", warm_f=114)["warm_hot"] == "U3" and "warm_hot" not in bands("spike", warm_f=111)
    assert bands("spike", warm_f=90)["warm_cold"] == "U3" and bands("spike", warm_f=80)["warm_cold"] == "U2" and "warm_cold" not in bands("spike", warm_f=94)
    assert bands("spike", cool_f=70)["cool_cold"] == "U4" and bands("spike", cool_f=99)["flat"] == "U4"
    assert bands("spike", breed="Crested gecko", warm_f=81, cool_f=70)["too_hot"] == "U2"                    # crested geckos: never over 80°F
    assert bands("shelly", water_f=72)["water_temp"] == "U3" and "water_temp" not in bands("shelly", water_f=78)
    assert area("spike", "hygiene", humidity=60) < area("spike", "hygiene")
    # unknown kinds are not judged
    assert not {"too_hot", "warm_cold", "warm_hot"} & set(bands("spike", breed="Other lizard", warm_f=140))


def test_space():
    need = lambda n, **k: {w: (have, nd) for w, have, nd, _ in build(load(n, **k))["rubric_answers"]["space"]}
    assert need("shelly")["water"] == (40, 80) and need("shelly", length_in=3)["water"] == (40, 40)              # 10 gallons per inch of shell, 40 at least
    assert need("noodle", length_ft=5)["length"] == (36, 60) and area("noodle", "activity", length_ft=5) < area("noodle", "activity", length_ft=2.5)
    assert need("spike", age={"years": 0, "months": 6})["enclosure"] == (120, 20) and need("spike")["enclosure"] == (120, 60)
    assert need("spike", breed="Veiled chameleon", sex="Male", height_in=24)["height"] == (24, 36)
    assert need("pebble", length_in=3)["floor"] == (864, 648) and need("pebble")["floor"] == (864, 864) and need("pebble", breed="Sulcata tortoise", length_in=14)["floor"] == (864, 2304)
    assert need("shelly", breed="Musk or mud turtle", length_in=4)["water"] == (40, 40)
    r = build(load("spike", breed="Other lizard"))
    assert "activity" not in r["scores"]["areas"] and "no size guide" in text(r)
    assert "activity" not in build(load("spike", vet_rest="Yes"))["scores"]["areas"]


def test_not_eating():
    assert bands("noodle", refusing_for="Under 2 weeks")["not_eating"] == "U4" and bands("noodle", refusing_for="Over a month")["not_eating"] == "U3"
    assert bands("spike", appetite="Refusing food", refusing_for="2-4 weeks")["not_eating"] == "U2" and bands("spike", appetite="Refusing food", refusing_for="Under 2 weeks")["not_eating"] == "U3"
    assert bands("noodle", weight_change="Losing weight")["not_eating_thin"] == "U2"
    b = bands("spike", appetite="Refusing food", refusing_for="Over a month", brumation="Yes, without a vet check")
    assert b["brumation_food"] == "U4" and b["brumation"] == "U4" and "not_eating" not in b


def test_diet_light_and_bedding():
    assert area("pebble", "nutritional", foods=["Leafy greens and vegetables", "Live insects"]) < area("pebble", "nutritional")       # no animal protein for plant eaters
    assert bands("spike", uvb="No UVB light")["no_uvb"] == "U3" and "no_uvb" not in bands("noodle")                                     # snakes: UVB helpful, not required
    assert bands("pebble", uvb_glass="Yes")["uvb_glass"] == "U3" and bands("spike", heat="Heat rock")["burn_risk"] == "U3"
    assert area("spike", "hygiene", substrate="Calcium sand, walnut shell or corncob") < area("spike", "hygiene", substrate="Sand") < area("spike", "hygiene")
    assert area("noodle", "hygiene", substrate="Pine or cedar shavings") < area("noodle", "hygiene")
    assert bands("spike", insects=["Crickets", "Wild-caught bugs"])["wild_bugs"] == "U4" and area("noodle", "nutritional", feed_every="Every few days") < area("noodle", "nutritional")
    assert bands("pebble", shell="Soft spots")["soft_shell"] == "U2" and bands("pebble", shell="Pits, white patches or a bad smell")["shell_rot"] == "U3" and area("pebble", "nutritional", shell="Bumpy, pyramid-shaped plates") < area("pebble", "nutritional")
    assert bands("noodle", behaviors=["Soaks in the water bowl all the time"])["soaking"] == "U3"
    assert bands("noodle", housing_with="With others of its kind")["together"] == "U3" and "together" not in bands("spike", housing_with="With others of its kind", males_together="No")
    t = text(build(load("spike", breed="Panther chameleon", water="Water bowl only")))
    assert "won't drink from a bowl" in t


def test_turtles_snakes_and_lizards_stay_apart():
    snake, turtle, lizard = (text(build(load(n))).split("Sources ")[0] for n in ("noodle", "shelly", "spike"))
    assert "thawed frozen" in snake and "calcium powder" not in snake.lower().split("what you told us")[0] and "10 gallons of water for every inch" not in snake
    assert "10 gallons of water for every inch of shell" in turtle and "Turtles under 4 inches" in turtle and "stretch out fully" not in turtle and "Last shed" not in turtle
    assert "UVB light to use calcium" in lizard and "Turtles under 4 inches" not in lizard


@pytest.mark.parametrize("n", NAMES)
@pytest.mark.parametrize("change", [{}, {"vet_rest": "Yes"}, {"body_condition": "Thin"}, {"body_condition": "Overweight"}, {"body_condition": "Not sure"}, {"thermometer": "I don't measure", "warm_f": None, "cool_f": None}])
def test_required_sections_sources_and_no_leftovers(n, change):
    r = build(load(n, **change))
    c, p, t = r["content"], page(r), text(r)
    missing = [x for xs in scorecard.REQUIRED.values() for x in xs if x not in p]
    assert not missing, missing
    assert t.count("What you told us") == 5 and t.count("Something specific going on?") == 5
    cited = core.cited([(a["key"], a["blocks"]) for a in c["areas"]])
    assert len(cited) > 25 and all(src and set(src) <= set(LIB) for _, _, src in cited)
    assert set(c["source_ids"]) == {i for _, _, x in cited for i in x} | {i for f in c["urgency"]["findings"] for i in f["sources"]}
    for bad in ("your dog", "your cat", "your fish", "puppy", "kitten", "{{", "}}", "()", "..", "; ;", "clinically validated"):
        assert bad not in t, bad
    leak = LEAK.search(t.replace("None of these", ""))
    assert not leak, t[max(0, leak.start() - 60):leak.end() + 40]


def test_sources_fit_the_kind():
    """A turtle report should not cite the snake or lizard care sheets, and the other way round."""
    snake_sheets, lizard_sheets = {"RP09", "RP12", "RP13", "RP21", "RP22", "RP29", "RP31", "RP32", "RP33"}, {"RP11", "RP14", "RP18", "RP19", "RP20", "RP23", "RP34", "RP35", "RP36", "RP37", "RP38"}
    turtle_sheets = {"RP16", "RP17", "RP24", "RP25", "RP26", "RP27", "RP28", "RP39", "RP40", "RP41"}
    ids = lambda n: set(build(load(n))["content"]["source_ids"])
    assert not ids("shelly") & (snake_sheets | lizard_sheets) and not ids("noodle") & (lizard_sheets | turtle_sheets) and not ids("spike") & (snake_sheets | (turtle_sheets - {"RP16"}))


def test_every_kind_builds_and_every_number_has_a_source():
    nums = ("lifespan_yr", "adult_size", "warm_low_f", "warm_high_f", "cool_low_f")
    for row in mapping.breeds().values():
        known = row["review_status"] == "source_checked"
        assert row["group"] in mapping.FAMILY and row["diet"] in rules.DIETS and row["uvb"] in ("required", "helpful")
        if known:
            assert all(row[k] for k in nums) and row["care_source"] in LIB and row["life_source"] in LIB and row["care_url"].startswith("https://"), row["breed"]
            assert row["min_gal_adult"] or row["min_height_adult_in"] or row["min_floor_adult_sqin"] or row["group"] == "Aquatic turtle", row["breed"]
            assert float(row["warm_low_f"]) < float(row["warm_high_f"]) and float(row["cool_low_f"]) < float(row["warm_high_f"]), row["breed"]
        else:
            assert not any(row[k] for k in nums + ("care_source", "min_gal_adult", "min_floor_adult_sqin")), row["breed"]
        base = {"turtle": "pebble" if row["group"] != "Aquatic turtle" else "shelly", "snake": "noodle", "lizard": "spike"}[mapping.FAMILY[row["group"]]]
        assert mapping.row(load(base, breed=row["breed"]))["breed"] == row["breed"]
        t = text(build(load(base, breed=row["breed"])))
        assert not LEAK.search(t.replace("None of these", "")), row["breed"]


def test_every_library_source_is_used():
    used = {x for r in rules.RULES for x in r["sources"]} | {x for *_, src in urgency.SIGNS.u1 for x in src} | {i for n in NAMES for i in build(load(n))["content"]["source_ids"]}
    used |= {v for r in mapping.breeds().values() for k, v in r.items() if k.endswith("_source") and v}
    assert used == set(LIB) and all(e["claim_supported"] and e["date_checked"] and (e["url"].startswith("https://") or e["tier"] == "Internal") for e in LIB.values())


def test_rule_ids():
    ids = [r["id"] for r in rules.RULES]
    want = {"RM": "medical", "RN": "nutritional", "RA": "activity", "RB": "behavioral", "RH": "hygiene"}
    assert len(ids) == len(set(ids)) and all(want[r["id"][:2]] == r["area"] and set(r["sources"]) <= set(LIB) for r in rules.RULES)


def test_random_answers_never_crash():
    rnd = random.Random(7)
    for _ in range(600):
        a = {"species": "Reptile"}
        for f in inputs.FIELDS[1:]:
            if not inputs.visible(f, a) or (not f["required"] and rnd.random() < 0.25):
                continue
            t, o = f["type"], inputs.options(f, a)
            if f["id"] == "concerns": v = rnd.choice([["None"], ["None"], rnd.sample(urgency.SIGNS.other, 2), rnd.sample(o[1:], 2)])
            elif t == "single": v = rnd.choice(o)
            elif t == "multi": v = rnd.sample(o, rnd.randint(1, min(3, len(o))))
            elif t == "number": v = round(rnd.uniform(f["min"], f["max"]), 1)
            elif t == "age": v = {"years": rnd.choice([0, 1, 5, 40]), "months": rnd.randint(1, 11)}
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
        return intake.run("reptile"), asked
    finally:
        intake._use("Dog")


@pytest.mark.parametrize("n", NAMES)
def test_samples_are_valid_questionnaire_answers(n, monkeypatch, capsys):
    got, _ = _drive(monkeypatch, load(n))
    assert {k: v for k, v in got.items() if k != "_joint_risk"} == load(n)


def test_intake_stops_at_an_emergency(monkeypatch, capsys):
    got, asked = _drive(monkeypatch, load("ziggy"))
    assert got["_aborted"] and asked[-1] == "concerns"


def test_command_line(tmp_path, capsys):
    out = tmp_path / "x.html"
    cli.main(["--answers", os.path.join(ROOT, "examples", "reptile", "spike-answers.json"), "--out", str(out), "--json"])
    assert "Health Scorecard: Spike" in out.read_text(encoding="utf-8")
    cli.main(["--rules", "--species", "reptile"])
    assert "| RM01 |" in capsys.readouterr().out


FREQUENCY = ["feed_every", "greens", "calcium", "multivitamin", "water", "refusing_for", "uvb_age", "last_vet_visit", "fecal", "weighing", "light", "spot_clean", "deep_clean", "water_change"]


def test_how_often_questions_offer_other():
    by_id = {f["id"]: f for f in inputs.FIELDS}
    assert all(by_id[k].get("allow_other") for k in FREQUENCY)


@pytest.mark.parametrize("field", ["spot_clean", "deep_clean", "weighing", "fecal", "uvb_age", "light", "calcium", "multivitamin"])
def test_typed_other_answer_is_shown_and_not_penalised(field):
    n = "spike"
    base = build(load(n))["scores"]["overall"]
    r = build(load(n, **{field: "Twice a month, give or take"}))
    assert not r["aborted"] and r["scores"]["overall"] >= base - 1 and "Twice a month, give or take" in text(r)


def test_not_sure_answers_are_allowed():
    r = build(load("spike", uvb="Not sure", enclosure="Not sure", gutload="Not sure what this means"))
    t = text(r)
    assert "weren't sure if it has UVB" in t and "activity" not in r["scores"]["areas"] and "Gut-loading" in t
