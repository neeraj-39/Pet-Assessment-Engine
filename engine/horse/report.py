"""Horse: build the Health Scorecard (Output format) from app answers: profile -> rubric -> rules -> render.

The horse counterpart of engine/cat/report.py. build() and aborted() return the same dict, with content["animal"] = "horse".
The source list holds exactly the sources behind the cards, tables and findings that are shown.
"""
import csv, datetime, os
from .. import render
from . import careplan, inputs, mapping, rubric, rules, scorecard, urgency

AREAS = ["medical", "nutritional", "activity", "behavioral", "hygiene"]
PREG_WORDS = {"pregnant": "in foal", "nursing": "nursing a foal", "both": "in foal and nursing"}


def library():
    with open(os.path.join(mapping.DATA, "horse-reference-library.csv"), newline="", encoding="utf-8") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


class Ctx:
    def __init__(self, a, p, r, s):
        self.a, self.p, self.r, self.s = a, p, r, s
        self.name = a.get("pet_name") or "Your horse"
        mare = a.get("sex") == "Mare"
        self.he, self.his, self.him, self.He = ("she", "her", "her", "She") if mare else ("he", "his", "him", "He")
        self.stallion = a.get("sex") == "Stallion"
        self.months = p.get("age_months", 96)
        self.age_text = scorecard._age_text(self.months)
        self.senior = self.months >= mapping.SENIOR_MONTHS
        self.repro = mapping.repro(a)
        self.infoal, self.nursing = self.repro in ("pregnant", "both"), self.repro in ("nursing", "both")
        self.preg = self.infoal or self.nursing
        self.preg_words = PREG_WORDS.get(self.repro, "")
        self.rest = r.get("activity_unscored") == "rest" or a.get("vet_rest") == "Yes"
        self.hold = [x for x in mapping.conditions(a) if x in mapping.EXERCISE_HOLD]      # the vet sets the exercise plan
        self.kind = {"Pony": "pony", "Miniature horse": "miniature horse"}.get(p["horse_type"], "horse")
        self.weight = round(p["weight_lb"]) if p.get("weight_lb") else None
        self.conds, self.beh, self.sel = mapping.conditions(a), a.get("behaviors") or [], urgency.concerns(a)
        b = p["display_breed"]
        self.mixed = b == "Mixed breed"
        base = b.split(" (")[0]
        self.breed_plural = f"mixed-breed {self.kind}s" if self.mixed else base[:-1] + "ies" if base.endswith("y") else base if base.endswith("s") else base + "s"
        self.heavy = (r.get("bcs") or 0) >= 7 and not self.preg          # a body condition of 7 is fine for a broodmare
        self.sugar_risk = mapping.insulin_risk(a) or self.heavy
        self.sex_word = _sex_word(a, self.months)

    def life(self, *v):
        return any(x in (self.a.get("lifestyle") or []) for x in v)


def _sex_word(a, m):
    s = a.get("sex")
    if s == "Mare":
        return "filly" if m < 48 else "mare"
    if s == "Stallion":
        return "colt" if m < 48 else "stallion"
    return (s or "").lower()


def _breed_text(c):
    return f"mixed-breed {c.kind}" if c.mixed else c.p["display_breed"]


def _subtitle(a, p, c, now):
    y, m = divmod(c.months, 12)
    age = f"{y} year{'s' if y != 1 else ''}" if y else f"{m} month{'s' if m != 1 else ''}"
    parts = [_breed_text(c)[:1].upper() + _breed_text(c)[1:], age, c.sex_word + (f", {c.preg_words}" if c.preg else ""), f"{a['height_hands']:g} hands" if a.get("height_hands") else "",
             (f"about {c.weight:,} lb" if p.get("weight_estimated") else f"{c.weight:,} lb") if c.weight else "", f"assessed {now:%b %d, %Y}"]
    return age, " · ".join(x for x in parts if x)


def aborted(a, now=None):
    """Any U1 finding: the report is the emergency and nothing else."""
    now = now or datetime.datetime.now()
    p = mapping.profile(a)
    fs = [f for f in urgency.findings(a, p) if f["band"] == "U1"]
    if not fs:
        return None
    c = Ctx(a, p, {}, {})
    _, sub = _subtitle(a, p, c, now)
    fmt = dict(name=c.name, him=c.him, he=c.he)
    tips = [urgency.EXTRA_TIPS[f["id"]].format(**fmt) for f in fs if f["id"] in urgency.EXTRA_TIPS] + [t.format(**fmt) for t in urgency.WHILE_YOU_WAIT]
    content = {"animal": "horse", "aborted": True, "status": urgency.ABORT_STATUS, "pet": {"name": c.name, "subtitle": sub},
               "urgency": {"verdict": {"band": "U1", "label": urgency.BANDS["U1"]}, "findings": fs, "gaps": [], "headline": urgency.EMERGENCY_HEADLINE.format(**fmt), "message": urgency.EMERGENCY_MESSAGE,
                           "reported": list(dict.fromkeys(m for f in fs for m in f["matched"])), "tips_title": urgency.TIPS_TITLE, "on_the_way": tips, "resume": urgency.RESUME_NOTE.format(**fmt)},
               "data_as_of": f"{now:%b %d, %Y, %I:%M %p}"}
    return {"content": content, "profile": p, "rubric_answers": {}, "scores": None, "rules_fired": [f["id"] for f in fs], "aborted": True}


def _unscored(k, r, c):
    if k == "activity" and r.get("activity_unscored"):
        return f"Not scored while {c.name} is " + ("on vet-ordered rest" if r["activity_unscored"] == "rest" else c.preg_words)
    if k == "nutritional":
        return "Not scored: body condition isn't known yet"
    return "Not scored: there weren't enough answers in this area"


def _notes(r, s, c):
    out = []
    if s.get("label_capped_by"):
        names = scorecard._join([render.TITLES[k].lower() for k in s["label_capped_by"]])
        out.append(f"{c.name}'s total looks fair, but {names} scored under {rubric.CAP_BELOW}. Because one weak area can cause serious illness in a horse, the overall label is \"{rubric.CAP_LABEL}\".")
    if "bcs" not in r:
        out.append("Nutrition is not scored because body condition isn't known. Feel along the ribs, or ask your vet or farrier, then add it.")
    u = r.get("activity_unscored")
    if u == "rest":
        out.append(f"Activity is not scored while {c.name} is on vet-ordered rest.")
    elif u:
        out.append(f"Activity is not scored while {c.name} is {c.preg_words}: {c.he} is expected to do less. It is scored again after the foal is weaned.")
    fo = r.get("forage") or {}
    if fo.get("status") == "unknown" and fo.get("why") and "bcs" in r:
        out.append(f"The amount of forage isn't scored because {fo['why']}.")
    return out


def build(a, now=None, allow_web=True):
    now = now or datetime.datetime.now()
    a = dict(a)
    if inputs.stop_message(a):
        raise ValueError(inputs.stop_message(a))
    ab = aborted(a, now)
    if ab:
        return ab
    p = mapping.profile(a)
    r = mapping.rubric_answers(a, p)
    s = rubric.main(r)
    c = Ctx(a, p, r, s)
    fired = {}
    for ru in rules.RULES:
        body = ru["fn"](c)
        if body:
            fired[ru["id"]] = body
    plan = careplan.build(c)
    secs = scorecard.build(c, fired, plan, AREAS)
    areas = []
    for k in AREAS:
        if k in s["areas"]:
            txt = "; ".join(why for _, why in rubric.hits(k, r)) or "no gaps found in your answers"
        else:
            txt = _unscored(k, r, c)
        dr = txt[:1].upper() + txt[1:]
        areas.append({"key": k, "driver": dr, "why": dr + ".", "intro": secs[k]["intro"], "blocks": secs[k]["blocks"]})
    age, subtitle = _subtitle(a, p, c, now)
    fs, gs = urgency.findings(a, p), urgency.gaps(a)
    used = {i for _, _, src in scorecard.cited(secs) for i in src} | {i for f in fs for i in f["sources"]}
    lib, src = library(), []
    for i in sorted(used, key=lambda z: int(z[1:])):
        e = lib[i]
        src.append((f"[{e['source']}]({e['url']})" if e["url"] else e["source"]) + f" · checked {e['date_checked']} ({e['read_status']}) {{{{red}}}}")
    peer = _breed_text(c)
    peer_label = f"{age.replace(' ', '-').replace('years', 'year').replace('months', 'month')}-old {peer}"
    lead = None
    if not s["areas"]:
        lead = f"There aren't enough answers to score {c.name}'s care yet. Fill in the missing answers listed above and run the check again."
    elif s["gap"] <= 0:
        lead = f"{c.name} scores <b>".replace("<b>", "**") + f"{s['overall']}** out of 100, level with a healthy {peer_label} ({s['peer_overall']}). No gaps found in your answers."
    content = {
        "animal": "horse", "disclaimer": scorecard.DISCLAIMER, "lead": lead, "hide_scores": not s["areas"], "sources_open": True,   # open, so the source list prints
        "pet": {"name": c.name, "subtitle": subtitle, "peer_label": peer_label, "peer_label_short": peer, "pronoun_poss": c.his, "notes": _notes(r, s, c)},
        "urgency": {"verdict": urgency.verdict(fs, gs), "findings": fs, "gaps": gs},
        "careplan": {"cards": plan, "note": ""}, "scores": s if s["areas"] else dict(s, overall=0, peer_overall=0, gap=0, band="Not scored", biggest_gap_area="medical"),
        "areas": areas, "sources": src, "source_ids": sorted(used), "data_as_of": f"{now:%b %d, %Y, %I:%M %p}",
    }
    return {"content": content, "profile": p, "rubric_answers": r, "scores": s, "rules_fired": list(fired), "findings": [f["id"] for f in fs], "aborted": False}


def to_html(result):
    return render.render(result["content"])
