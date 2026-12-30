"""Run the dog engine on changed answers and pull out what we compare."""
import copy, functools, json, os, re
from engine.dog import mapping, report, rubric, scorecard
from ..common import ROOT

def _keep_in_memory(module, name):
    """The engine reads its tables from disk on every run. We run it thousands of times, so read each table once. The values are the same."""
    fn = getattr(module, name, None)
    if callable(fn) and not hasattr(fn, "cache_info"):
        setattr(module, name, functools.lru_cache(maxsize=None)(fn))


for _m, _n in ((mapping, "breed_ages"), (mapping, "breeds"), (mapping, "food_catalog"), (report, "library"), (scorecard, "brand_picks"), (scorecard, "screening_tests")):
    _keep_in_memory(_m, _n)

HERE = os.path.dirname(os.path.abspath(__file__))
YOUNG_ADULT = 36   # the reference age, in months


@functools.lru_cache(maxsize=None)
def _read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def load(path):
    return json.loads(_read(path))


def milo():
    return load(os.path.join(ROOT, "examples", "dog", "milo-answers.json"))


def ayden():
    return load(os.path.join(HERE, "cases", "ayden-answers.json"))


def typical():
    """Milo's answers with an ideal body condition. Food is given in kcal and no brand, so a food label never gets in the way."""
    a = milo()
    a.update(pet_name="Test", body_condition="Ideal", food_units="kcal/day", food_quantity=1000)
    a.pop("food_brand"), a.pop("food_product")
    for k in ("bcs_ribs", "bcs_waist", "bcs_tuck"):   # the three body checks would win over "Ideal"
        a.pop(k, None)
    return a


def breed_table():
    """Dr. Anil's 120 breeds, in file order."""
    return list(mapping.breed_ages().values())


def lifespan(breed):
    """(low, high) usual years from Dr. Anil's file, or None. Takes the app name or the engine name."""
    n = (breed or "").lower()
    for r in breed_table():
        if n in (r["breed"].lower(), r["engine_breed"].lower()):
            return int(r["lifespan_min_yr"]), int(r["lifespan_max_yr"])
    return None


def adult_lb(row):
    return round(float(row["avg_adult_kg"]) * mapping.KG_TO_LB, 1)


def age(months):
    return {"years": months // 12, "months": months % 12}


def age_text(months):
    y, m = divmod(months, 12)
    return f"{m} months" if not y else f"{y}y" if not m else f"{y}y {m}m"


def dog(breed=None, months=None, lb=None, base=None, feed="matched", **changes):
    """One test dog. feed: 'matched' = the owner feeds exactly this dog's meal target; a number = that many kcal; None = as in the base answers."""
    a = copy.deepcopy(base or typical())
    if breed:
        a.update(breed_type="Purebred", breed=breed)
    if months is not None:
        a["age"] = age(months)
    if lb is not None:
        a["weight"] = {"value": lb, "unit": "lb"}
    a.update(changes)
    if feed == "matched":
        n = Run(a).nutrition
        if n:
            a.update(food_units="kcal/day", food_quantity=n["meal_kcal_exact"])
    elif feed is not None:
        a.update(food_units="kcal/day", food_quantity=feed)
    return Run(a)


def _strings(o):
    if isinstance(o, str):
        yield o
    elif isinstance(o, dict):
        for v in o.values():
            yield from _strings(v)
    elif isinstance(o, (list, tuple)):
        for v in o:
            yield from _strings(v)


class Run:
    def __init__(self, answers):
        self.answers = answers
        self.raw = report.build(answers, allow_web=False)
        self.profile, self.aborted = self.raw["profile"], self.raw["aborted"]
        self.stage = self.profile.get("life_stage")
        self.months = self.profile.get("age_months")
        u = self.raw["content"]["urgency"]
        self.band = u["verdict"]["band"]
        self.findings = {f["id"]: f["band"] for f in u["findings"]}
        s = self.scores = self.raw["scores"] or {}
        self.overall, self.peer = s.get("overall"), s.get("peer_overall")
        self.areas = {k: v["score"] for k, v in s.get("areas", {}).items()}
        self.target = s.get("activity_target_min")
        self.nutrition = s.get("nutrition") or {}
        self.kcal, self.water = self.nutrition.get("total_kcal"), self.nutrition.get("water_floz")
        self.penalties = {} if self.aborted else penalties(self.raw["rubric_answers"], s)

    def area_text(self, key):
        area = next(x for x in self.raw["content"]["areas"] if x["key"] == key)
        return "\n".join(_strings([area["driver"], area["intro"], area["blocks"]]))

    def owner_text(self):
        """Everything the owner reads, without the source list."""
        return "\n".join(_strings({k: v for k, v in self.raw["content"].items() if k != "sources"}))

    def mirror_ok(self):
        """The point breakdown below must add up to the engine's own area scores. If not, the engine's scoring changed and this file needs an update."""
        return all(self.areas[k] == max(0, rubric.PEER[k] - sum(self.penalties.get(k, {}).values())) for k in self.areas)


def penalties(r, s):
    """Points lost in each area, by reason. Mirrors engine/dog/rubric.py, so each score change can be traced to a reason."""
    areas = s["areas"]
    out = {k: {} for k in areas}

    def add(area, reason, pts):
        if area in out and pts:
            out[area][reason] = pts

    add("medical", "heartworm", min(12, 3 * r.get("heartworm_months_missed", 0)))
    add("medical", "vaccines", 10 if r.get("core_vaccines_current") is False else 0)
    add("medical", "fleas and ticks", 5 if r.get("flea_tick_current") is False else 0)
    limit = 6 if r.get("life_stage") in ("Senior", "Geriatric") else 12
    add("medical", "exam overdue", 5 if r.get("months_since_wellness_exam", 0) > limit else 0)
    add("medical", "joint-risk breed", 4 if r.get("joint_risk_breed") and not r.get("joint_plan") else 0)
    add("medical", "reported signs", r.get("concern_points", 0))
    if "nutritional" in areas:
        add("nutritional", "body condition", rubric.weight_penalty(r))
        add("nutritional", "food not complete", 8 if r.get("complete_balanced_food") is False else 0)
        add("nutritional", "treats", 4 if r.get("treats_over_10pct") else 0)
        add("nutritional", "food life stage", 5 if r.get("food_stage_mismatch") else 0)
        n = s.get("nutrition") or {}
        if n.get("kcal_fed") and abs(n["kcal_fed"] - n["meal_kcal_exact"]) / n["meal_kcal_exact"] > 0.15:
            add("nutritional", "food amount", 8)
    if "activity" in areas:
        add("activity", "activity target", rubric.activity(r)[0])
    if "behavioral" in areas:
        add("behavioral", "behavior", rubric.behavioral(r))
    if "hygiene" in areas:
        add("hygiene", "hygiene", rubric.hygiene(r))
    return out


# Reasons the engine states and gives a source for. A score change from these is fair.
STATED = {"exam overdue": "seniors need an exam every 6 months (AAHA)", "joint-risk breed": "breed is prone to joint problems",
          "food life stage": "food label does not match the life stage"}


def score_gap(a, b):
    """(total change b - a, change with no stated reason, {reason: points}) in overall points, before rounding."""
    tw = sum(rubric.WEIGHTS[k] for k in b.areas)
    by = {}
    for k in b.areas:
        for reason in sorted(set(a.penalties.get(k, {})) | set(b.penalties.get(k, {}))):
            d = (a.penalties.get(k, {}).get(reason, 0) - b.penalties.get(k, {}).get(reason, 0)) * rubric.WEIGHTS[k] / tw
            if d:
                by[reason] = round(by.get(reason, 0) + d, 2)
    return round(sum(by.values()), 2), round(sum(v for k, v in by.items() if k not in STATED), 2), by


def advice(run):
    """What the activity section tells the owner to do."""
    t = run.area_text("activity")
    add, day = re.search(r"Add about \*\*(\d+)\*\* minutes", t), re.search(r"Sample day for .*?\((\d+) min\)", t)
    return {"add": int(add.group(1)) if add else 0, "day": int(day.group(1)) if day else 0,
            "jog": "Jog together" in t, "agility": "Agility or herding-ball" in t, "long_outing": "longer outing" in t,
            "shorter": "shorter, more frequent walks" in t or "keep walks shorter" in t}


def told_to_feed_more(run):
    return re.search(r"Increase gradually toward about ([\d,]+) kcal", run.area_text("nutritional"))


def says_lifespan(run):
    ls = lifespan(run.answers.get("breed"))
    return bool(ls) and f"{ls[0]}-{ls[1]} years" in run.owner_text()
