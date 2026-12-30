"""Shared plumbing for ferrets, gerbils, rats, mice and chinchillas. No clinical numbers live here.

Each package (engine/ferret, engine/gerbil, engine/rat, engine/mouse, engine/chinchilla) holds its own questions, signs, points, rules, tables, data and sources.
This module turns those lists into findings, cards and report sections, so a change from the vet is one line in one place. engine/exotic/core.py runs the assessment.
"""
import os
from . import core, small
from .core import F, FIX_OPTIONS, R, _list, cap, card, close, fix_label, fix_words, older, pairs, told  # noqa: F401 (some are used by the packages)

BONES = {"Very thin": "Very thin: spine and hip bones stick out", "Thin": "Thin: spine bumps are easy to feel under a thin cover", "Ideal": "Ideal: spine is easy to feel, and hip bones with light pressure",
         "Overweight": "Overweight: you must press to feel the spine and hips", "Obese": "Obese: hip bones can't be felt; the belly drags or bulges at the sides", "Not sure": "Not sure"}   # hamster wording, Dr. Anil 29 Dec 2026
STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Feeding, space and exercise", 4: "Step 4 of 4: Health background"}


def data_dir(file):
    return os.path.join(os.path.dirname(os.path.abspath(file)), "data")


# ---------------- questions ----------------
def dam_asked(from_month):
    """Right after spay status: any female not known to be spayed, old enough to breed."""
    return lambda a: a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered" and older(from_month)(a)


def body_condition(section, labels=BONES):
    q = "Which description fits best?"
    return F("body_condition", 3, section, q, "single", list(labels), True, label_fn=lambda a: q, labels_fn=lambda a: labels)


def concerns(section, signs):
    return [F("concerns", 2, section, "Anything worrying you today? (pick all that apply)", "multi", ["None"] + signs.all, True, options_fn=lambda a: ["None"] + signs.for_(a),
              help="Signs marked as an emergency stop the assessment so you can get help first."),
            F("concerns_other", 2, section, "Anything else worrying you? (type it, optional)", "text")]


# ---------------- profile ----------------
def expecting(a, young):
    if a.get("sex") != "Female" or a.get("spay_neuter") == "Spayed / Neutered":
        return None
    return {"Pregnant or might be": "pregnant", "Nursing " + young: "nursing"}.get(a.get("breeding_status"))


def profile(a, row, stages, young):
    p = dict(row, joint_risk=False, expecting=expecting(a, young))
    if "age" in a:
        p["age_months"] = core.months(a)
        p["life_stage"] = [n for n, m in stages if p["age_months"] >= m][-1]
    return p


def flags(a, p):
    """The answers every one of these animals shares. Each species adds its own in mapping.rubric_answers."""
    beh, sk = a.get("behaviors") or [], a.get("skin") or []
    r = dict(age_months=p.get("age_months", 12), expecting=p["expecting"], weight_lb=core.weight_lb(a), bcs=core.BCS_FROM_CHOICE.get(a.get("body_condition")))
    r["medical_answered"] = any(a.get(k) for k in ("last_vet_visit", "conditions", "weighing"))
    r["exam"], r["weighing"] = core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12, a.get("weighing") == "Rarely or never"
    r["treats"], r["water"] = a.get("treats") == "Every day", a.get("water") == "Sometimes runs out"
    if p["expecting"] or a.get("vet_rest") == "Yes":
        r["activity_unscored"] = p["expecting"] or "rest"
    r["behavior_answered"] = bool(a.get("company") or beh or a.get("hiding_place"))
    r["fights"], r["alone"] = a.get("company") == "Yes, and they fight", a.get("company") == "No, lives alone"
    r["mixed"] = (a.get("company") or "").startswith("Shares with")
    r["no_hide"], r["no_chews"] = a.get("hiding_place") == "No", a.get("chews") == "No"
    r["hygiene_answered"] = any(a.get(k) for k in ("spot_clean", "full_clean", "bedding", "nails", "litter_clean"))
    r["spot"], r["nails"], r["dirty"] = a.get("spot_clean") in ("A few times a week", "Weekly or less"), a.get("nails") == "Overgrown or not sure", "Wet or dirty bottom" in sk
    return r


# ---------------- points ----------------
def penalties(rows):
    """[(area, id, points, reason)]: the points are lost when the answer flag with that id is true."""
    return [(ar, id, pts, why, lambda r, id=id: bool(r.get(id))) for ar, id, pts, why in rows]


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": bool(r.get("activity_answered")) and not r.get("activity_unscored"),
            "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


# ---------------- urgency ----------------
def ans(a, label, field, *values):
    """["Label: answer"] for each of the given answers that the owner picked."""
    v = a.get(field)
    return [f"{label}: {x[:1].lower() + x[1:]}" for x in ((v if isinstance(v, list) else [v]) if v else []) if x in values]


# Answers, besides a ticked sign, that raise a finding. Keyed by the finding's id; a species adds or replaces entries.
WHEN = {
    "less": lambda a, p: ans(a, "Appetite", "appetite", "Eating less"),
    "teeth": lambda a, p: ans(a, "Teeth and mouth", "teeth", "Drooling or wet chin", "Eating slowly or dropping food", "Overgrown teeth") + (["Appetite: picky, drops food"] if (a.get("appetite") or "").startswith("Picky") else []),
    "runs": lambda a, p: ans(a, "Skin", "skin", "Wet or dirty bottom"),
    "eye": lambda a, p: ans(a, "Eyes", "eyes", *small.SORE_EYES, *small.RUNNY_EYES),
    "tilt": lambda a, p: ans(a, "Ears", "ears", "Head tilt or balance problems"),
    "quiet": lambda a, p: ans(a, "Behavior", "behaviors", "Less active than before", "Sleeps much more than before"),
    "very_thin": lambda a, p: ans(a, "Body condition", "body_condition", "Very thin"),
    "weight": lambda a, p: ans(a, "Body condition", "body_condition", "Thin"),
    "overweight": lambda a, p: [] if p.get("expecting") else ans(a, "Body condition", "body_condition", "Overweight", "Obese"),
    "lump": lambda a, p: ans(a, "Skin", "skin", "A lump"),
    "skin": lambda a, p: ans(a, "Skin", "skin", "Hair loss", "Flaky skin", "Itching", "Fleas or parasites"),
    "mites": lambda a, p: ans(a, "Ears", "ears", "Wax or discharge", "Scabs", "Head shaking or scratching", "Red or hot"),
    "fights": lambda a, p: ans(a, "Company", "company", "Yes, and they fight"),
    "exam": lambda a, p: ["Last check-up: " + a["last_vet_visit"].lower()] if core.MONTHS_SINCE.get(a.get("last_vet_visit"), 0) > 12 else [],
    "pregnant": lambda a, p: ["Breeding status: pregnant or might be"] if p.get("expecting") == "pregnant" else [],
}
TYPED = {     # phrase lists shared by these animals; a phrase in [brackets] is checked for a "no" or "never" just before it
    "air_u1": ["can't breathe", "struggling to breathe", "trouble breathing", "difficulty breathing", "gasping", "not breathing"],
    "down_u1": ["[collapsed]", "gone limp", "went limp", "is limp", "[unconscious]", "[unresponsive]", "can't stand", "not moving", "won't wake up"],
    "fit_u1": ["[seizure]", "[seizures]", "[convulsions]"], "toxic_u1": ["[poison]", "[poisoned]", "rat bait"], "pee_u1": ["can't pee", "not peeing"],
    "heat_u1": ["heat stroke", "[heatstroke]", "[overheated]"], "pink_u1": ["[prolapse]", "pink sticking out", "pink thing sticking out"],
    "eye_u1": ["eye popped out", "eye came out", "eye is bulging", "eye is out"], "choke_u1": ["is choking", "[choking]", "keeps gagging"],
    "fall_u1": ["bitten by a dog", "bitten by a cat", "attacked by", "was dropped", "got stepped on", "was stepped on", "stepped on", "fell off", "cat got", "dog got", "dog bit"],
    "bleed_u1": ["bleeding heavily", "won't stop bleeding", "is bleeding"], "smoke_u1": ["breathed smoke", "smoke in the room", "teflon fumes"], "flystrike_u1": ["[maggots]", "[maggot]"],
    "birth_u1": ["pup is stuck", "kit is stuck", "baby is stuck", "can't give birth"],
    "nodrop": ["no droppings", "no poop", "not pooping", "hasn't pooped"], "fasting": ["hasn't eaten today", "not eating at all", "stopped eating", "won't eat anything", "hasn't eaten since"]}


def fits(sign, a):
    """Leaves out a sign that the owner's earlier answers already rule out."""
    fixed, state = a.get("spay_neuter"), a.get("breeding_status")
    if sign.startswith("Pregnant for more than"):
        return fixed != "Spayed / Neutered" and state in (None, "Pregnant or might be")
    if "in a spayed female" in sign:
        return fixed != "Not Spayed / Neutered"
    if sign.startswith("Trouble giving birth"):
        return fixed != "Spayed / Neutered"
    return True


class Signs(core.Signs):
    """The owner's list leaves out signs that don't fit the earlier answers. A typed emergency still counts, in case an earlier answer was wrong."""
    def for_(self, a):
        return [s for s in super().for_(a) if fits(s, a)]


def signs(u1, rows, typed, toxins, allowed):
    """core.Signs from the two lists of a species. u1: [(id, signs, short sign, what to do, tip, sources)], rows: [(id, band, signs, short sign, what to do, sources)]."""
    names = {id: ns for id, ns, *_ in u1}
    names.update({id: ns for id, _, ns, *_ in rows if ns})
    phrases = {k: v for k, v in dict(TYPED, **typed).items() if k in names}
    return Signs(u1, [n for _, _, ns, *_ in rows for n in ns], [(names[k][0], v) for k, v in phrases.items()], toxins, allowed)


def findings(a, p, sg, rows, when, bands, more_u1=()):
    """more_u1: [(id, matched answers)] for an emergency that an answer, not a ticked sign, raises."""
    f, out = core.Findings(sg, a, bands), set()
    f.emergencies()
    out = {x["id"] for x in f.out}
    for id, matched in more_u1:
        if matched and id not in out:
            _, _, short, guide, _, src = next(x for x in sg.u1 if x[0] == id)
            f.add(id, "U1", short, guide, matched, src)
    for id, band, names, short, guide, src in rows:
        m = f.pick(*names) + (when[id](a, p) if id in when else [])
        if m:
            f.add(id, band, short, guide, m, src)
    return f.done()


# ---------------- advice rules ----------------
def say(text, c, fill=None):
    ours = text.endswith("^")                       # our own wording or number, waiting for the vet
    words = dict(name=c.name, he=c.he, his=c.his, him=c.him, He=c.He, His=c.His, **{k: f(c) for k, f in (fill or {}).items() if "{" + k + "}" in text})
    return text.rstrip("^").format(**words) + (R if ours else "")


def rules(fill):
    """RULES and add(id, area, title, when, sources, *lines, show=test). A line is text, (test, text), or a function that returns ready lines.
    {name}, {he}, {his} and {him} are filled in, and so are the species' own words in fill."""
    table_, rule = core.rule_table()

    def add(id, area, title, when, sources, *lines, show=None):
        def body(c):
            if show and not show(c):
                return None
            out = []
            for x in lines:
                if callable(x):
                    out += x(c) or []
                elif not isinstance(x, tuple):
                    out.append(say(x, c, fill))
                elif x[0](c):
                    out.append(say(x[1], c, fill))
            return out or None
        rule(id, area, title, when, sources)(body)
    return table_, add


def due(c):
    return c.r.get("exam")


# ---------------- report ----------------
class Ctx(core.Ctx):
    months_until = 24                               # ages below this are shown in months: these lives are short

    def setup(self):
        self.breed_text = self.p["peer"]
        self.age_label = f"{self.months} months" if 0 < self.months < self.months_until and self.months != 1 else None
        self.senior, self.rest = self.months >= self.senior_from, self.a.get("vet_rest") == "Yes"
        self.known = self.female or self.male
        self.fix_text = fix_words(self.a).get(self.a.get("spay_neuter")) if self.known else None
        self.sex_text = (self.a.get("sex", "").lower() if self.known else "sex not known") + (f", {self.fixed}" if self.is_fixed and self.known else "")
        self.ate = self.a.get("foods") or []


def unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + (c.expecting_text if c.expecting else "on vet-ordered rest")
    return "Not scored: body condition isn't known yet" if k == "nutritional" else "Not scored: there weren't enough answers in this area"


def notes(r, c, young, space=None):
    out = []
    if r["bcs"] is None:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the spine and hips, or ask your vet, then add it.")
    if r.get("activity_unscored"):
        out.append(f"Activity is not scored while {c.name} is {c.expecting_text if c.expecting else 'on vet-ordered rest'}" + (f": she is expected to do less. It is scored again after the {young} are weaned." if c.expecting else "."))
    elif space:
        out.append(space)
    return out


def value(x, item):
    label, get = item
    v = get(x) if callable(get) else x.a.get(get)
    return label, _list(v) if isinstance(v, list) else v


def section(prefix, intro, told_, top, bottom, end, first=()):
    """One area of the report: what the owner told us, the main tables, every card of the area in rule order, more tables, and the closing blocks."""
    def build(x):
        b = [told([y for item in told_ for y in (item(x) if callable(item) else [value(x, item)])])]
        b += [t for f in top for t in [f(x)] if t]
        b += pairs(x.these(*first) + x.rest(prefix))
        b += [t for f in bottom for t in [f(x)] if t]
        b += close(*(end(x.c) if callable(end) else end))
        return say(intro(x.c) if callable(intro) else intro, x.c), b
    return build


def history(x):
    a, c = x.a, x.c
    return [("Last check-up", a.get("last_vet_visit")), ("Weighed", a.get("weighing")), (c.fix.capitalize() + " status", c.fix_text), ("Breeding status", None if a.get("breeding_status") == "No" else a.get("breeding_status")),
            *small.told_history(a, _list), ("Kind of home", a.get("enclosure")), ("Where", a.get("living")), *small.told_home(a, _list)]


def required(animal, rules_, tables):
    """Sections that can never be left out: every "Always" card and the main tables."""
    out = {"top": ["Before you read this report", "Overall Care Score", "What's pulling the score down", f"Have a specific health question about your {animal}?"],
           "every_area": ["What you told us", "Something specific going on?", "Make it easier on you", "Spencera training videos", "Our Trusted & Recommended Brands"], "tables": tables}
    for r in rules_:
        if r["when"].startswith("Always") and "unless" not in r["when"]:
            out.setdefault(r["area"], []).append(r["title"])
    return out
