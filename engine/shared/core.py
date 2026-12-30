"""Shared plumbing for the rabbit, guinea pig, hamster, ferret, gerbil, rat, mouse, chinchilla, bird, fish and reptile engines. No clinical content lives here.

Each species package (engine/rabbit, engine/guinea_pig, engine/hamster, engine/ferret, engine/gerbil, engine/rat, engine/mouse, engine/chinchilla, engine/bird, engine/fish, engine/reptile) holds its own questions, urgency signs, points, rules, sections, data and sources.
This module only runs them: typed-emergency matching, scoring maths, cards with sources, and report assembly.
"""
import csv, datetime, os, re
from .. import render
from ..dog import rubric as dog_rubric, scorecard as dog_card, urgency as dog_urgency

R = " {{red}}"                                              # marks text that needs vet review
AREAS = ["medical", "nutritional", "activity", "behavioral", "hygiene"]
WEIGHTS, PEER, band, rnd = dog_rubric.WEIGHTS, dog_rubric.PEER, dog_rubric.band, dog_rubric.rnd
CAP_BELOW, CAP_LABEL = 50, "Needs attention"
LB = {"pounds": 1.0, "ounces": 1 / 16, "grams": 1 / 453.592, "kilograms": 2.20462}
LAST_DONE = ["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"]
MONTHS_SINCE = dict(zip(LAST_DONE, (3, 9, 18, 30, 30)))
FIX_OPTIONS = ["Spayed / Neutered", "Not Spayed / Neutered", "Scheduled", "Not Applicable/Unknown"]
BCS_PEN = {1: 40, 2: 28, 3: 16, 4: 0, 5: 0, 6: 0, 7: 16, 8: 28, 9: 40}      # VALIDATE: same steps as the horse draft
BCS_FROM_CHOICE = {"Very thin": 2, "Thin": 3, "Ideal": 5, "Overweight": 7, "Obese": 8}

_join, _list, _age_text, told, pairs, links = dog_card._join, dog_card._list, dog_card._age_text, dog_card.told, dog_card.pairs, dog_card.links


def cap(s):
    return s[:1].upper() + s[1:]


# ---------------- questions ----------------
def F(id, step, section, label, type, options=None, required=False, show_if=None, **kw):
    d = dict(id=id, step=step, section=section, label=label, type=type, required=required, **kw)
    if options is not None:
        d["options"] = options
    if show_if:
        d["show_if"] = show_if
    return d


def is_(field, *values):
    return lambda a: a.get(field) in values


def has(field, *values):
    return lambda a: any(v in (a.get(field) or []) for v in values)


def months(a):
    v = a.get("age")
    if v is None:
        return None
    return int(v.get("years") or 0) * 12 + int(v.get("months") or 0) if isinstance(v, dict) else int(v)


def older(m):
    return lambda a: months(a) is None or months(a) >= m


def fix_label(a):
    return "Spay status" if a.get("sex") == "Female" else "Neuter status"


def fix_words(a):
    w = "spayed" if a.get("sex") == "Female" else "neutered"
    return {"Spayed / Neutered": cap(w), "Not Spayed / Neutered": "Not " + w, "Scheduled": "Surgery scheduled", "Not Applicable/Unknown": "Not sure"}


def options(field, answers):
    f = field.get("options_fn")
    return f(answers) if f else field.get("options")


def visible(field, answers):
    f = field.get("show_if")
    return True if f is None else bool(f(answers))


# ---------------- data ----------------
def rows(folder, name):
    with open(os.path.join(folder, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def search(names, text):
    t = text.strip().lower()
    exact = [n for n in names if n.lower() == t]
    return exact or [n for n in names if t in n.lower()]


def cups(x):
    """0.75 -> 3/4, 1.5 -> 1 1/2 (quarters only)."""
    whole, q = int(x), {0.25: "1/4", 0.5: "1/2", 0.75: "3/4"}.get(round(x % 1, 2), "")
    return " ".join(p for p in (str(whole) if whole or not q else "", q) if p) + (" cups" if x > 1 else " cup")


def weight_lb(a):
    v, u = a.get("weight_value"), a.get("weight_unit")
    return float(v) * LB[u] if v not in (None, "") and u in LB else None


def weight_text(a):
    v, u = a.get("weight_value"), a.get("weight_unit")
    return None if v in (None, "") or not u else f"{float(v):g} {dict(pounds='lb', ounces='oz', grams='g', kilograms='kg')[u]}"


# ---------------- urgency ----------------
class Signs:
    """Sign lists and typed-emergency matching for one species.

    u1: [(id, (sign, ...), short sign, what to do, tip while travelling or None, sources)]
    text: [(sign, [phrase, ...])], a phrase in [brackets] is checked for a "no" or "never" just before it
    """
    def __init__(self, u1, other, text, toxins, allowed=lambda sign, a: True):
        self.u1, self.other, self.text, self.toxins, self.allowed = u1, other, text, toxins, allowed
        self.emergency = [n for _, names, *_ in u1 for n in names]
        self.all = self.emergency + other
        self.toxic_sign = next(names[0] for i, names, *_ in u1 if i == "toxic_u1")

    def for_(self, a):
        return [s for s in self.all if self.allowed(s, a)]

    def typed(self, text):
        t, found = dog_urgency._norm(text), []
        for sign, phrases in self.text:
            for ph in phrases:
                word = ph.strip("[]")
                i = t.find(f" {word} ")
                if i < 0 or (ph.startswith("[") and dog_urgency.negated(t[:i].split()[-3:])):
                    continue
                found.append((sign, word))
                break
        if not any(s == self.toxic_sign for s, _ in found):
            ate = next((w for w in dog_urgency._ATE + ("eating",) if f" {w} " in t), None)
            tox = next((w for w in self.toxins if f" {w} " in t or f" {w}s " in t), None)
            if ate and tox:
                found.append((self.toxic_sign, f"{ate} ... {tox}"))
        return found

    def hits(self, a):
        out = []
        for k, _ in dog_urgency.TEXT_FIELDS:
            txt = " ".join((a.get(k) or "").split())
            out += [(s, txt if len(txt) <= 120 else txt[:117] + "...") for s, _ in self.typed(txt) if self.allowed(s, a)]
        return out

    def selected(self, a):
        return [x for x in dict.fromkeys(list(a.get("concerns") or []) + [s for s, _ in self.hits(a)]) if x != "None"]


class Findings:
    """Collects findings. bands: band -> owner label."""
    def __init__(self, signs, a, bands):
        self.signs, self.a, self.bands, self.out = signs, a, bands, []
        self.sel, self.words = signs.selected(a), {s: f'You wrote: "{t}"' for s, t in signs.hits(a)}

    def pick(self, *names):
        return [self.words.get(x, x) for x in names if x in self.sel]

    def add(self, id, band_, sign, guidance, matched, sources):
        self.out.append({"id": id, "band": band_, "label": self.bands[band_], "sign": sign, "guidance": guidance, "matched": matched, "sources": sources})

    def emergencies(self):
        for id, names, sign, guide, _, src in self.signs.u1:
            if self.pick(*names):
                self.add(id, "U1", sign, guide, self.pick(*names), src)

    def table(self, rows_):
        """[(id, band, (sign, ...), short sign, what to do, sources)]"""
        for id, b, names, sign, guide, src in rows_:
            if self.pick(*names):
                self.add(id, b, sign, guide, self.pick(*names), src)

    def done(self):
        order = list(self.bands)
        return sorted(self.out, key=lambda f: order.index(f["band"]))


def verdict(fs, gs):
    return {"band": fs[0]["band"], "label": fs[0]["label"]} if fs else {"band": None, "label": dog_urgency.verdict(fs, gs)["label"]}


def common_gaps(a, needed):
    return [label for k, label in needed if a.get(k) in (None, "", [], "Not sure")]


# ---------------- score ----------------
def hits(mod, area, r):
    """[(points, reason)] for one area. mod.PENALTIES = [(area, id, points, reason, test)]; mod.extra(area, r) adds computed ones."""
    out = []
    if area == "nutritional" and not r.get("expecting") and BCS_PEN.get(r.get("bcs"), 0):
        out.append((BCS_PEN[r["bcs"]], ("underweight" if r["bcs"] <= 3 else "overweight" if r["bcs"] == 7 else "well over a healthy weight")))
    return out + list(mod.extra(area, r)) + [(p, why) for ar, _, p, why, test in mod.PENALTIES if ar == area and test(r)]


def score(mod, r):
    out = {"areas": {}}
    for k in WEIGHTS:
        if mod.scored(k, r):
            s = max(0, PEER[k] - sum(p for p, _ in hits(mod, k, r)))
            out["areas"][k] = {"score": s, "peer": PEER[k], "weight": WEIGHTS[k], "band": band(s)}
    ar = out["areas"]
    out["areas_used"] = f"{len(ar)} of 5"
    if ar:
        tw = sum(WEIGHTS[k] for k in ar)
        out["overall"] = rnd(sum(v["score"] * WEIGHTS[k] for k, v in ar.items()) / tw)
        out["peer_overall"] = rnd(sum(v["peer"] * WEIGHTS[k] for k, v in ar.items()) / tw)
        out["gap"], out["band"] = out["peer_overall"] - out["overall"], band(out["overall"])
        low = [k for k, v in ar.items() if v["score"] < CAP_BELOW]
        if low and out["overall"] >= 70:
            out["band"], out["label_capped_by"] = CAP_LABEL, low
        out["biggest_gap_area"] = max(ar, key=lambda k: ar[k]["peer"] - ar[k]["score"])
    return out


def shortfall(value, target, most):
    """Points lost in proportion to how far value falls short of target, up to `most`."""
    return min(most, rnd(max(0.0, (target - value) / target) * most * 1.5))


# ---------------- rules and cards ----------------
def rule_table():
    table_ = []

    def rule(id, area, title, when, sources):
        def wrap(fn):
            table_.append(dict(id=id, area=area, title=title, when=when, sources=sources, fn=fn))
            return fn
        return wrap
    return table_, rule


def card(title, paras=None, bullets=None, src=(), note=None, table=None):
    return dict(dog_card.card(title, paras, bullets, table, note), sources=list(src))


def table(title, columns, rows_, src, **kw):
    return dict({"type": "table", "title": title, "columns": columns, "rows": rows_, "sources": list(src)}, **{k: v for k, v in kw.items() if v})


class S:
    """What the section builders need: the context, the fired rules and what has been shown."""
    def __init__(self, c, fired, rules_):
        self.c, self.a, self.r, self.s, self.fired, self.rules, self.used = c, c.a, c.r, c.s, fired, rules_, set()

    def rule(self, id):
        if id not in self.fired:
            return None
        self.used.add(id)
        ru = next(r for r in self.rules if r["id"] == id)
        return card(ru["title"], self.fired[id], src=ru["sources"])

    def these(self, *ids):
        return [self.rule(i) for i in ids]

    def rest(self, prefix):
        return [self.rule(r["id"]) for r in self.rules if r["id"].startswith(prefix) and r["id"] in self.fired and r["id"] not in self.used]


def close(examples, reminders, videos, brands):
    return [{"type": "cta", "examples": examples}, {"type": "reminders", "items": reminders}, links(videos, brands)]


def cited(areas):
    """[(area, title, sources)] for every card and table shown."""
    out = []
    for k, blocks in areas:
        for b in blocks:
            if b["type"] == "cards":
                out += [(k, cd["title"], cd.get("sources") or []) for cd in b["cards"]]
            elif b["type"] == "table":
                out.append((k, b["title"], b.get("sources") or []))
    return out


def disclaimer(animal, signs):
    d = dog_card.DISCLAIMER[0].replace("pet parents and adopters", animal + " owners and adopters").replace("as the pet parent", "as the owner").replace("your pet's health", f"your {animal}'s health")
    return [d, f"**This report is not for emergencies.** If your {animal} shows life-threatening signs, such as {signs}, contact a vet who treats {animal}s, or the nearest emergency animal hospital, right away."]


# ---------------- context and report ----------------
class Ctx:
    """Names, pronouns and facts used in the text. Species add their own attributes in setup()."""
    animal, expecting_words = "pet", {}

    def __init__(self, a, p, r, s, signs):
        self.a, self.p, self.r, self.s = a, p, r, s
        self.name = a.get("pet_name") or "Your " + self.animal
        self.female, self.male = a.get("sex") == "Female", a.get("sex") == "Male"
        self.he, self.his, self.him = ("she", "her", "her") if self.female else ("he", "his", "him") if self.male else ("it", "its", "it")
        self.He, self.His = cap(self.he), cap(self.his)
        self.fixed, self.fix = ("spayed", "spay") if self.female else ("neutered", "neuter")
        self.is_fixed = a.get("spay_neuter") == "Spayed / Neutered"
        self.months, self.stage = p.get("age_months", 24), p.get("life_stage")
        self.age_text = _age_text(self.months)
        self.expecting = r.get("expecting") or p.get("expecting")
        self.expecting_text = self.expecting_words.get(self.expecting, "")
        self.heavy = (r.get("bcs") or 0) >= 7 and not self.expecting
        self.weight = weight_text(a)
        self.lb = weight_lb(a)
        self.conds = [x for x in (a.get("conditions") or []) if x != "None"]
        self.beh = [x for x in (a.get("behaviors") or []) if x != "None"]
        self.sel = signs.selected(a)
        self.setup()

    def setup(self):
        pass


def build(mod, a, now=None):
    """mod: the species' report module (ANIMAL, Ctx, mapping, rubric, rules, scorecard, urgency, unscored, notes, DISCLAIMER_SIGNS)."""
    now, a = now or datetime.datetime.now(), dict(a)
    stop = getattr(mod.inputs, "stop_message", lambda a: None)(a)
    if stop:
        raise ValueError(stop)
    u, p = mod.urgency, mod.mapping.profile(a)
    stamp = f"{now:%b %d, %Y, %I:%M %p}"
    fs = u.findings(a, p)
    u1 = [f for f in fs if f["band"] == "U1"]
    if u1:
        c = mod.Ctx(a, p, {}, {}, u.SIGNS)
        fmt = dict(name=c.name, him=c.him, he=c.he, his=c.his)
        tip = {i: t for i, _, _, _, t, _ in u.SIGNS.u1}
        tip.update(getattr(u, "EXTRA_TIPS", {}))
        tips = [tip[f["id"]].format(**fmt) for f in u1 if tip.get(f["id"])] + [t.format(**fmt) for t in u.ON_THE_WAY]
        content = {"animal": mod.ANIMAL, "aborted": True, "status": dog_urgency.ABORT_STATUS, "pet": {"name": c.name, "subtitle": _subtitle(mod, a, c, now)[1]},
                   "urgency": {"verdict": {"band": "U1", "label": u.BANDS["U1"]}, "findings": u1, "gaps": [], "headline": u.EMERGENCY_HEADLINE.format(**fmt), "message": u.EMERGENCY_MESSAGE,
                               "reported": list(dict.fromkeys(m for f in u1 for m in f["matched"])), "on_the_way": tips, "resume": u.RESUME_NOTE.format(**fmt)}, "data_as_of": stamp}
        return {"content": content, "profile": p, "rubric_answers": {}, "scores": None, "rules_fired": [f["id"] for f in u1], "aborted": True}
    r = mod.mapping.rubric_answers(a, p)
    s = score(mod.rubric, r)
    s["targets"] = mod.rubric.targets(r)
    c = mod.Ctx(a, p, r, s, u.SIGNS)
    fired = {ru["id"]: body for ru in mod.rules.RULES for body in [ru["fn"](c)] if body}
    x = S(c, fired, mod.rules.RULES)
    areas = []
    for k in AREAS:
        intro, blocks = mod.scorecard.BUILDERS[k](x)
        txt = cap("; ".join(w for _, w in hits(mod.rubric, k, r)) or "no gaps found in your answers") if k in s["areas"] else mod.unscored(k, r, c)
        areas.append({"key": k, "driver": txt, "why": txt + ".", "intro": intro, "blocks": blocks})
    missed = [i for i in fired if i not in x.used]
    assert not missed, f"rules fired but not shown: {missed}"
    gs = u.gaps(a)
    lib = library(mod)
    used = {i for _, _, src in cited([(z["key"], z["blocks"]) for z in areas]) for i in src} | {i for f in fs for i in f["sources"]}
    src = [(f"[{lib[i]['source']}]({lib[i]['url']})" if lib[i]["url"] else lib[i]["source"]) + f" · checked {lib[i]['date_checked']} ({lib[i]['read_status']})" + R for i in sorted(used)]
    age, subtitle = _subtitle(mod, a, c, now)
    peer = c.breed_text
    peer_label = f"{age.replace(' ', '-').replace('years', 'year').replace('months', 'month')}-old {peer}"
    notes = []
    if s.get("label_capped_by"):
        names = _join([render.TITLES[k].lower() for k in s["label_capped_by"]])
        notes.append(f"{c.name}'s total looks fair, but {names} scored under {CAP_BELOW}. One weak area can cause serious illness, so the overall label is \"{CAP_LABEL}\".")
    notes += mod.notes(r, s, c)
    lead = None
    if not s["areas"]:
        lead = f"There aren't enough answers to score {c.name}'s care yet. Fill in the missing answers listed above and run the check again."
    elif s["gap"] <= 0:
        lead = f"{c.name} scores **{s['overall']}** out of 100, level with a healthy {peer_label} ({s['peer_overall']}). No gaps found in your answers."
    elif s["gap"] == 1:
        lead = f"{c.name} scores **{s['overall']}** out of 100, 1 point below a healthy {peer_label} ({s['peer_overall']}). {c.His} biggest gap is {s['biggest_gap_area']}."
    content = {"animal": mod.ANIMAL, "disclaimer": disclaimer(mod.ANIMAL, mod.DISCLAIMER_SIGNS), "lead": lead, "hide_scores": not s["areas"], "sources_open": True,
               "pet": {"name": c.name, "subtitle": subtitle, "peer_label": peer_label, "peer_label_short": peer, "pronoun_poss": c.his, "notes": notes},
               "urgency": {"verdict": verdict(fs, gs), "findings": fs, "gaps": gs},
               "scores": s if s["areas"] else dict(s, overall=0, peer_overall=0, gap=0, band="Not scored", biggest_gap_area="medical"),
               "areas": areas, "sources": src, "source_ids": sorted(used), "data_as_of": stamp}
    return {"content": content, "profile": p, "rubric_answers": r, "scores": s, "rules_fired": list(fired), "findings": [f["id"] for f in fs], "aborted": False}


def _subtitle(mod, a, c, now):
    y, m = divmod(c.months, 12)
    age = getattr(c, "age_label", None) or f"{y} year{'s' if y != 1 else ''}" if y else f"{m} month{'s' if m != 1 else ''}"
    parts = [cap(c.breed_text), age, c.sex_text + (f", {c.expecting_text}" if c.expecting_text else ""), c.weight or "", f"assessed {now:%b %d, %Y}"]
    return age, " · ".join(x for x in parts if x)


def library(mod):
    return {e["id"]: e for e in rows(mod.mapping.DATA, mod.LIBRARY)}
