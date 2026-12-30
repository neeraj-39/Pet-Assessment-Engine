"""The dog checks. Each function returns result rows. What SHOULD and should NOT change is written next to each comparison."""
import os
from engine.dog import mapping, urgency
from ..common import BAND_ORDER, KCAL_STEP_LIMIT, OK, SCORE_LIMIT, TOO_LITTLE, TOO_MUCH, WRONG, ROOT, Row
from . import runs
from .runs import YOUNG_ADULT, advice, age_text, dog, score_gap

# Every kind of problem the checks can find: key -> (plain title, why it matters). Listed worst first; the report uses this order.
PROBLEMS = {
    "engine_changed": ("Safety check failed", "Milo's score, the point breakdown or the engine files are not as expected."),
    "emergency_lost": ("An emergency is not treated as one", "An emergency must stop the assessment at any age, breed or size."),
    "urgency_softer": ("A warning sign is softer for one dog than another", "Old age must never lower the urgency."),
    "old_dog_exercise": ("Old dogs get exercise advice that contradicts itself", "The report says to keep walks shorter, and also to do more, jog or follow a long day."),
    "overweight_feed_more": ("Overweight dogs are told to feed more", "The report asks the owner to slim the dog down and to increase the food. It may be right (too little food is also a risk), but it reads as a contradiction. Dr. Anil should decide."),
    "puppy_target": ("Puppies are scored against the adult activity target", "A young puppy loses points for not doing an adult's exercise."),
    "food_birthday": ("Calories and food advice jump at an age limit", "Same dog, same weight, same food, one month older: the target drops, the report says it is overfed and takes points off."),
    "size_target": ("Small dogs are scored like giant dogs", "The activity target follows the breed group, not the dog's size."),
    "age_target": ("The activity target never changes with age", "A dog past its usual lifespan has the same target as at 3 years."),
    "age_peer": ("The healthy peer never changes", "The report says 'a healthy 13-year-old', but the number is the same at every age."),
    "lifespan_text": ("The report never says the dog is past its usual lifespan", "The owner is not told that this age is already good going for the breed."),
    "lifespan_data": ("Two breed files give different lifespans", "The same breed has two answers, so a lifespan line could show the wrong one."),
    "score_jump": ("The score changes with no stated reason", f"More than {SCORE_LIMIT:g} points."),
    "leak": ("Something changed that should not", "Changing one thing moved an unrelated part of the report."),
    "no_response": ("Something did not change that should", "The engine ignored a change that matters."),
    "breed_data": ("Breed data does not make sense", "Ages or weights in the breed file are out of order."),
}
SAMPLE_BREEDS = ["Chihuahua", "Jack Russell Terrier", "Pug", "Beagle", "English Bulldog", "Labrador Retriever", "German Shepherd", "Great Dane"]


def _rows():
    return {r["breed"]: r for r in runs.breed_table()}


def _same(check, case, measure, before, after, problem="leak", should="Stay the same"):
    good = before == after
    return Row(check, case, measure, before, after, should, OK if good else WRONG, "" if good else problem, 0 if good else 1)


def _score(check, case, a, b, problem="score_jump", fair=()):
    """fair: extra reasons that are fine for this pair, for example a bigger target for a bigger adult dog."""
    total, loose, by = score_gap(a, b)
    loose = round(loose - sum(by.get(k, 0) for k in fair), 2)
    bad = abs(loose) > SCORE_LIMIT
    note = "; ".join(f"{k} {v:+g}" + (" (fair)" if k in runs.STATED or k in fair else "") for k, v in by.items()) or "no change"
    return Row(check, case, "overall score", a.overall, b.overall, f"Change by {SCORE_LIMIT:g} points at most, unless there is a stated reason",
               TOO_MUCH if bad else OK, problem if bad else "", abs(loose) if bad else 0, note)


def past_lifespan(row):
    """One year past the top of the breed's usual range."""
    return (int(row["lifespan_max_yr"]) + 1) * 12


# ---------------------------------------------------------------- 1. Age
def check_age():
    c, out = "1 Age", []
    for name, row in _rows().items():
        lb = runs.adult_lb(row)
        ref, old = dog(name, YOUNG_ADULT, lb), dog(name, past_lifespan(row), lb)
        who = f"{name}: {age_text(ref.months)} vs {age_text(old.months)}"
        life = f"{row['lifespan_min_yr']}-{row['lifespan_max_yr']} years"
        years_past = old.months / 12 - int(row["lifespan_max_yr"])
        stuck = old.target == ref.target
        out.append(Row(c, who, "activity target (min)", ref.target, old.target, "Be lower, or explained, for a dog past its usual lifespan",
                       TOO_LITTLE if stuck else OK if old.target < ref.target else WRONG, "age_target" if stuck or old.target > ref.target else "", ref.target, f"usual lifespan {life}"))
        out.append(Row(c, who, "healthy peer", ref.peer, old.peer, "Fit the dog's age, because the report calls it a dog of that age",
                       TOO_LITTLE if old.peer == ref.peer else OK, "age_peer" if old.peer == ref.peer else "", years_past, f"report label: '{old.raw['content']['pet']['peer_label']}'"))
        said = runs.says_lifespan(old)
        out.append(Row(c, who, "report mentions usual lifespan", "-", "yes" if said else "no", f"Say that {old.months // 12} is past the usual {life}",
                       OK if said else TOO_LITTLE, "" if said else "lifespan_text", old.months / 12 / int(row["lifespan_max_yr"])))
        out.append(_score(c, who, ref, old))
        for k in ("behavioral", "hygiene"):
            out.append(_same(c, who, f"{k} score", ref.areas[k], old.areas[k]))
        good = old.kcal <= ref.kcal
        out.append(Row(c, who, "calories", ref.kcal, old.kcal, "Be the same or lower for an old dog", OK if good else WRONG, "" if good else "leak", 0))
        softer = BAND_ORDER[old.band] > BAND_ORDER[ref.band]
        out.append(Row(c, who, "urgency", ref.band, old.band, "Never be softer for the old dog", WRONG if softer else OK, "urgency_softer" if softer else "", 9 if softer else 0))
        out += _old_dog_text(c, f"{name}, {age_text(old.months)}", old)
        pup = dog(name, 3, round(lb / 4, 1))
        bad = pup.target == ref.target and advice(pup)["add"] > 0
        out.append(Row(c, f"{name}: 3 months vs 3y", "activity target (min)", ref.target, pup.target, "Not hold a 3-month-old puppy to the adult target",
                       TOO_LITTLE if bad else OK, "puppy_target" if bad else "", advice(pup)["add"] + lb / 1000, f"told to add {advice(pup)['add']} minutes a day; activity score {pup.areas['activity']}"))
    for name in SAMPLE_BREEDS:                                    # the whole life, step by step
        lb = runs.adult_lb(_rows()[name])
        ref = dog(name, YOUNG_ADULT, lb)
        for m in (3, 6, 12, 24, 60, 84, 108, 132, 156, 180, 204):
            out.append(_score(c, f"{name}: 3y vs {age_text(m)}", ref, dog(name, m, lb)))
    return out


def _old_dog_text(check, case, run):
    """An old dog told 'shorter walks' must not also be told to jog, do agility, take longer outings or follow a day longer than now."""
    t, now = advice(run), run.raw["rubric_answers"].get("activity_min_per_day", 0)
    clash = [x for x in (f"add {t['add']} minutes a day" if t["add"] else "", "jog for 15 minutes" if t["jog"] else "", "do agility" if t["agility"] else "",
                         "take a longer weekend outing" if t["long_outing"] else "", f"follow a {t['day']}-minute day" if t["day"] > now else "") if x]
    bad = t["shorter"] and bool(t["add"] or t["jog"] or t["agility"])   # a longer outing or day alone is too small to flag
    return [Row(check, case, "exercise advice", "keep walks shorter" if t["shorter"] else "-", "; ".join(clash) or "no clash", "Not contradict itself",
                WRONG if bad else OK, "old_dog_exercise" if bad else "", t["add"] + 10 * t["jog"] + 10 * t["agility"] if bad else 0)]


# ---------------------------------------------------------------- 2. Birthdays and other age limits
def check_birthdays():
    """The month before and the month of each limit, at the same weight. The owner keeps feeding what the engine accepted the month before."""
    c, out = "2 Birthdays", []
    for name, row in _rows().items():
        limits = {4: "4 months", 6: "6 months", 12: "1 year", 36: "3 years"}
        limits[int(row["puppy_max_months"])] = "growth ends"
        limits[int(float(row["senior_age_yr"]) * 12)] = "senior"
        for m, label in sorted(limits.items()):
            lb = round(runs.adult_lb(row) / (2 if m <= 6 else 1), 1)      # half the adult weight for a young puppy: a test weight only
            before = dog(name, m - 1, lb)
            amounts = [("", before.answers["food_quantity"])]
            if label == "senior":                                         # 10% over is inside the 15% the engine accepts
                amounts.append((", fed 10% over", before.answers["food_quantity"] * 1.1))
            for extra, kcal in amounts:
                old, new = dog(name, m - 1, lb, feed=kcal), dog(name, m, lb, feed=kcal)
                who = f"{name} {lb:g} lb: {age_text(m - 1)} vs {age_text(m)} ({label}{extra})"
                out.append(_score(c, who, old, new))
                step = round((new.kcal - old.kcal) / old.kcal * 100)
                flip = "food amount" in new.penalties["nutritional"] and "food amount" not in old.penalties["nutritional"]
                size = 100 * (label == "growth ends") + lb / 10   # ties: the heaviest breed shows the biggest numbers
                if not extra:
                    big = abs(step) > KCAL_STEP_LIMIT
                    out.append(Row(c, who, "calories", old.kcal, new.kcal, f"Move by {KCAL_STEP_LIMIT}% at most in one month", TOO_MUCH if big else OK,
                                   "food_birthday" if big else "", size - 1 if big else 0, f"{step:+d}%"))
                    softer = BAND_ORDER[new.band] > BAND_ORDER[old.band]
                    out.append(Row(c, who, "urgency", old.band, new.band, "Not get softer on a birthday", WRONG if softer else OK, "urgency_softer" if softer else ""))
                out.append(Row(c, who, "same food amount", "accepted", "marked as too much, 8 nutrition points off" if flip else "still accepted",
                               "Not turn wrong overnight", TOO_MUCH if flip else OK, "food_birthday" if flip else "", size if flip else 0,
                               f"target {old.kcal:,} to {new.kcal:,} kcal ({step:+d}%); score {old.overall} to {new.overall}"))
    return out


# ---------------------------------------------------------------- 3. Weight
def check_weight():
    c, out = "3 Weight", []
    for name in SAMPLE_BREEDS:
        row = _rows()[name]
        lb = runs.adult_lb(row)
        ref = dog(name, YOUNG_ADULT, lb)
        for f in (0.7, 0.85, 1.15, 1.4):
            r = dog(name, YOUNG_ADULT, round(lb * f, 1))
            who = f"{name}: {lb:g} lb vs {lb * f:.1f} lb"
            for label, x, y in (("calories", ref.kcal, r.kcal), ("water (fl oz)", ref.water, r.water)):
                good = (y > x) == (f > 1) and x != y
                out.append(Row(c, who, label, x, y, "Go up and down with weight", OK if good else TOO_LITTLE, "" if good else "no_response", 1))
            out.append(_score(c, who, ref, r))
            for k in ("medical", "activity", "behavioral", "hygiene"):
                out.append(_same(c, who, f"{k} score", ref.areas[k], r.areas[k]))
            extra = set(r.findings) - set(ref.findings) - {"weight_recheck"}
            out.append(Row(c, who, "urgency", ref.band, r.band, "Stay the same, except the 'check the weight' tip", WRONG if extra else OK, "leak" if extra else "", 1))
    # Smooth climb: a mixed-breed dog and a Poodle (its size type is chosen by weight), one pound at a time
    mixed = {"breed_type": "Mixed / unknown", "size_class": "Medium (20-50 lb)"}
    for label, breed, kw, lbs in (("Mixed breed", None, mixed, range(3, 181)), ("Poodle", "Poodle", {}, range(4, 81))):
        prev = None
        for lb in lbs:
            r = dog(breed, YOUNG_ADULT, lb, **kw)
            if prev:
                good = r.kcal >= prev.kcal
                who = f"{label}: {lb - 1} lb vs {lb} lb"
                out.append(Row(c, who, "calories", prev.kcal, r.kcal, "Climb smoothly with weight", OK if good else WRONG, "" if good else "leak", 1))
                out.append(_score(c, who, prev, r))
            prev = r
    return out


# ---------------------------------------------------------------- 4. Body condition
def check_body_condition():
    c, out = "4 Body condition", []
    for name in SAMPLE_BREEDS:
        row = _rows()[name]
        lb = runs.adult_lb(row)
        for months in (YOUNG_ADULT, past_lifespan(row)):
            by = {b: dog(name, months, lb, bcs_vet=b) for b in range(1, 10)}
            ref = by[5]
            who = f"{name}, {age_text(months)}"
            down, up = [by[b].areas["nutritional"] for b in (5, 4, 3, 2, 1)], [by[b].areas["nutritional"] for b in (5, 6, 7, 8, 9)]
            good = down == sorted(down, reverse=True) and up == sorted(up, reverse=True) and down[0] > down[-1] and up[0] > up[-1]
            out.append(Row(c, who, "nutrition score, body condition 1 to 9", ref.areas["nutritional"], " ".join(str(by[b].areas["nutritional"]) for b in range(1, 10)),
                           "Fall as the dog gets thinner or fatter than ideal", OK if good else WRONG, "" if good else "leak", 1))
            good = by[5].kcal > by[6].kcal >= by[7].kcal >= by[8].kcal >= by[9].kcal
            out.append(Row(c, who, "calories, body condition 5 to 9", ref.kcal, " ".join(str(by[b].kcal) for b in range(5, 10)), "Fall for overweight dogs (weight-loss plan)",
                           OK if good else WRONG, "" if good else "no_response", 1, "step from 5 to 6 is Dr. Anil's weight-loss rule"))
            for b in by:
                for k in ("medical", "activity", "behavioral", "hygiene"):
                    out.append(_same(c, f"{who}: body condition 5 vs {b}", f"{k} score", ref.areas[k], by[b].areas[k]))
            thin = by[2].findings.get("weight_underweight")
            out.append(Row(c, who, "urgency when very thin", "U3", thin, "Be flagged for a vet visit at every age", OK if thin == "U3" else WRONG, "" if thin == "U3" else "urgency_softer", 1))
            out += _feeding_text(c, f"{who}, body condition 7", dog(name, months, lb, bcs_vet=7, feed=round(by[7].nutrition["meal_kcal_exact"] * 0.75)))
    return out


def _feeding_text(check, case, run):
    more, loss = runs.told_to_feed_more(run), run.nutrition.get("weight_loss")
    bad = bool(more and loss)
    n = run.nutrition
    return [Row(check, case, "feeding advice", f"overweight, eats {n.get('kcal_fed', 0):,.0f} kcal", f"told to increase to {more.group(1)} kcal" if more else "not told to feed more",
                "Not tell the owner of an overweight dog to feed more", WRONG if bad else OK, "overweight_feed_more" if bad else "",
                abs(n.get("kcal_fed_diff_pct", 0)) if bad else 0)]


# ---------------------------------------------------------------- 5. Breeds and sizes
def check_breeds():
    c, out = "5 Breeds", []
    rows = _rows()
    by = {n: dog(n, YOUNG_ADULT, runs.adult_lb(r)) for n, r in rows.items()}
    toy = by["Chihuahua"]
    giant = by["Great Dane"]
    for n, r in by.items():
        row = rows[n]
        for k in ("nutritional", "behavioral", "hygiene"):
            out.append(_same(c, f"Chihuahua vs {n}", f"{k} score", toy.areas[k], r.areas[k]))
        small = row["growth_class"] in ("Toy", "Small")
        if small:
            bad = r.target >= giant.target
            total, loose, _ = score_gap(toy, r)
            out.append(Row(c, f"{n} ({runs.adult_lb(row):g} lb) vs Great Dane ({runs.adult_lb(rows['Great Dane']):g} lb)", "activity target (min)", giant.target, r.target,
                           "Be lower for a small dog than for a giant one, or explained", TOO_LITTLE if bad else OK, "size_target" if bad else "", 200 - runs.adult_lb(row) if bad else 0,
                           f"with the same answers it scores {r.overall}, a Chihuahua {toy.overall}; activity {r.areas['activity']} vs {toy.areas['activity']}"))
            out.append(_score(c, f"Chihuahua vs {n} (both small)", toy, r, "size_target"))
        cups = dog(n, YOUNG_ADULT, runs.adult_lb(row), feed=1242)      # Milo's 3.5 cups for every breed: only the food amount may cost points
        off = abs(cups.nutrition["kcal_fed_diff_pct"])
        good = ("food amount" in cups.penalties["nutritional"]) == (off > 15) or off == 15
        out.append(Row(c, f"{n}, fed Milo's 3.5 cups", "overall score", r.overall, cups.overall, "Lose points only when the amount is wrong for this dog", OK if good else WRONG,
                       "" if good else "no_response", 1, f"{cups.nutrition['kcal_fed_diff_pct']:+d}% against its own target"))
        # breed data
        ages = [int(row["puppy_max_months"]) / 12, float(row["senior_age_yr"]), int(row["lifespan_max_yr"])]
        lo, hi, avg = float(row["min_adult_lb"]), float(row["max_adult_lb"]), runs.adult_lb(row)
        good = ages == sorted(ages) and lo <= hi and lo * 0.9 <= avg <= hi * 1.1
        out.append(Row(c, n, "breed file: ages and weights in order", f"{lo:g}-{hi:g} lb", f"average {avg:g} lb", "Growth ends, then senior, then usual lifespan; average weight inside the range",
                       OK if good else WRONG, "" if good else "breed_data", max(lo - avg, avg - hi, 0)))
        if row["engine_breed"]:
            other = r.profile["lifespan_yr"]
            mine = f"{row['lifespan_min_yr']}-{row['lifespan_max_yr']}"
            gap = sum(abs(int(x) - int(y)) for x, y in zip(mine.split("-"), other.split("-")))
            out.append(Row(c, n, "usual lifespan (years)", f"{mine} (Dr. Anil)", f"{other} (dog-breeds.csv)", "Be the same in both files",
                           OK if mine == other else WRONG, "" if mine == other else "lifespan_data", gap))
    sizes = {s: dog(None, YOUNG_ADULT, lb, breed_type="Mixed / unknown", size_class=s)
             for s, lb in (("Small (under 20 lb)", 19), ("Medium (20-50 lb)", 21), ("Large (51-90 lb)", 51), ("Giant (over 90 lb)", 91))}
    keys = list(sizes)
    for x, y in zip(keys, keys[1:]):
        out.append(_score(c, f"Mixed breed: {x} vs {y}", sizes[x], sizes[y]))
    return out


# ---------------------------------------------------------------- 6. Realistic pairs
PAIRS = [("Old big vs young small", ("German Shepherd", 156, 70), ("Chihuahua", 24, 6)), ("Old giant vs young giant", ("Great Dane", 120, 140), ("Great Dane", 24, 140)),
         ("Old small vs young big", ("Chihuahua", 192, 6), ("Labrador Retriever", 36, 70)), ("Two small adults", ("Jack Russell Terrier", 60, 15), ("Shih Tzu", 60, 13)),
         ("Old small vs young giant", ("Jack Russell Terrier", 180, 15), ("Great Dane", 36, 140)), ("Two flat faces, old and young", ("English Bulldog", 120, 50), ("Pug", 24, 16)),
         ("Light old vs heavy young", ("Beagle", 168, 20), ("Rottweiler", 36, 120)), ("Big puppy vs small puppy", ("Great Dane", 5, 55), ("Chihuahua", 5, 3))]


def check_pairs():
    c, out = "6 Pairs", []
    for label, x, y in PAIRS:
        a, b = dog(*x), dog(*y)
        who = f"{label}: {x[0]} {age_text(x[1])} {x[2]} lb vs {y[0]} {age_text(y[1])} {y[2]} lb"
        # More exercise is fair for a bigger adult dog. It is not fair when the dog with the higher target is old or still a puppy.
        hi, lo = (a, b) if a.target >= b.target else (b, a)
        fair = ("activity target",) if hi.profile["weight_lb"] > lo.profile["weight_lb"] and hi.stage not in ("Senior", "Puppy") else ()
        out.append(_score(c, who, a, b, fair=fair))
        for k in ("behavioral", "hygiene"):
            out.append(_same(c, who, f"{k} score", a.areas[k], b.areas[k]))
        good = (a.kcal > b.kcal) == (x[2] > y[2])
        out.append(Row(c, who, "calories", a.kcal, b.kcal, "Be higher for the heavier dog", OK if good else WRONG, "" if good else "no_response", 1))
    return out


# ---------------------------------------------------------------- 7. Emergencies
def check_emergencies():
    c, out = "7 Emergencies", []
    rows = _rows()

    def test(who, run):
        good = run.aborted and run.band == "U1" and run.overall is None
        out.append(Row(c, who, "urgency", "U1", run.band, "Always stop the assessment (U1)", OK if good else WRONG, "" if good else "emergency_lost", 100))

    ages = (2, 6, 12, 36, 84, 156, 240)
    signs = [x for x in urgency.EMERGENCY_CONCERNS if x not in urgency.REPRO_SIGNS and x != urgency.TINY_PUPPY]
    for sign in signs:                                            # every emergency sign, small to giant, puppy to very old
        for name in ("Chihuahua", "Pug", "German Shepherd", "Great Dane"):
            for m in ages:
                test(f"{name}, {age_text(m)}: {sign}", dog(name, m, runs.adult_lb(rows[name]), feed=None, concerns=[sign]))
    for name, row in rows.items():                                # every breed
        for m in (3, 36, past_lifespan(row)):
            test(f"{name}, {age_text(m)}: Collapsed or can't stand", dog(name, m, runs.adult_lb(row), feed=None, concerns=["Collapsed or can't stand"]))
    for text in ("he is not breathing properly", "found her unconscious", "he ate rat poison"):   # typed by the owner
        for m in ages:
            test(f"German Shepherd, {age_text(m)}: typed '{text}'", dog("German Shepherd", m, 70, feed=None, concerns_other=text))
    for m in ages:                                                # signs that are an emergency only together
        test(f"German Shepherd, {age_text(m)}: bloody poop and weak", dog("German Shepherd", m, 70, feed=None, concerns=["Black, tarry or bloody poop", "Weak or wobbly"]))
        test(f"German Shepherd, {age_text(m)}: unvaccinated, vomiting, not eating", dog("German Shepherd", m, 70, feed=None, vac_dapp="Overdue", concerns=["Vomiting", "Not eating"]))
    return out


# ---------------------------------------------------------------- 8. Other warning signs
def check_warning_signs():
    c, out = "8 Warning signs", []
    rows = _rows()
    skip = set(urgency.REPRO_SIGNS) | {urgency.DISCHARGE}
    signs = [("concerns", [x]) for x in urgency.OTHER_CONCERNS if x not in skip]
    signs += [("eyes", ["Cloudy"]), ("eyes", ["Vision Concerns"]), ("ears", ["Head tilt or poor balance"]), ("ears", ["Bad Odor"]), ("dental_health", "Damaged"), ("appetite", "Decreased"),
              ("coat_skin", ["Fleas / Parasites"]), ("heartworm", "No"), ("vac_rabies", "Overdue")]
    for name in ("Chihuahua", "German Shepherd", "Great Dane"):
        row, lb = rows[name], runs.adult_lb(rows[name])
        for field, value in signs:
            a, b = (dog(name, m, lb, feed=None, **{field: value}) for m in (YOUNG_ADULT, past_lifespan(row)))
            who = f"{name}, {age_text(a.months)} vs {age_text(b.months)}: {value[0] if isinstance(value, list) else field + ' ' + value}"
            lost = [i for i, band in a.findings.items() if i not in b.findings or BAND_ORDER[b.findings[i]] > BAND_ORDER[band]]
            bad = bool(lost) or BAND_ORDER[b.band] > BAND_ORDER[a.band]
            out.append(Row(c, who, "urgency", a.band, b.band, "Never be softer for the old dog", WRONG if bad else OK, "urgency_softer" if bad else "", 9, ", ".join(lost)))
            pa, pb = (r.penalties["medical"].get("reported signs", 0) for r in (a, b))
            out.append(Row(c, who, "points off for the sign", pa, pb, "Not be smaller for the old dog", OK if pb >= pa else WRONG, "" if pb >= pa else "urgency_softer", pa - pb))
    return out


# ---------------------------------------------------------------- 10. Ayden
def check_ayden():
    """Ayden's own answers, then one change at a time."""
    c, out = "10 Ayden", []
    base = runs.ayden()
    me = runs.Run(base)
    young = dog(None, YOUNG_ADULT, None, base, feed=None)
    who = f"Ayden: {age_text(YOUNG_ADULT)} vs {age_text(me.months)}"
    ls = runs.lifespan(base["breed"])
    out.append(Row(c, who, "activity target (min)", young.target, me.target, "Be lower, or explained, for a dog past its usual lifespan",
                   TOO_LITTLE if young.target == me.target else OK, "age_target" if young.target == me.target else "", 100, f"loses {me.penalties['activity'].get('activity target', 0)} activity points"))
    out.append(Row(c, who, "healthy peer", young.peer, me.peer, "Fit the dog's age", TOO_LITTLE if young.peer == me.peer else OK, "age_peer" if young.peer == me.peer else "", 100,
                   f"report label: '{me.raw['content']['pet']['peer_label']}'"))
    said = runs.says_lifespan(me)
    out.append(Row(c, who, "report mentions usual lifespan", "-", "yes" if said else "no", f"Say that 13 is past the usual {ls[0]}-{ls[1]} years",
                   OK if said else TOO_LITTLE, "" if said else "lifespan_text", 100))
    out.append(_score(c, who, young, me))
    lost = [i for i, band in young.findings.items() if me.findings.get(i) != band]
    out.append(Row(c, who, "health findings kept", len(young.findings), len(me.findings), "Keep every real health problem", WRONG if lost else OK, "urgency_softer" if lost else "", 50))
    text = _old_dog_text(c, "Ayden (has arthritis)", me) + _feeding_text(c, "Ayden", me)
    for r in text:
        r.size += 100 if r.problem else 0
    out += text
    for sign in urgency.EMERGENCY_CONCERNS[:4]:
        r = dog(base=base, feed=None, concerns=[sign])
        out.append(Row(c, f"Ayden: {sign}", "urgency", "U1", r.band, "Always stop the assessment (U1)", OK if r.aborted else WRONG, "" if r.aborted else "emergency_lost", 100))
    return out


# ---------------------------------------------------------------- 11. Safety
def check_safety():
    c = "11 Safety"
    m = runs.Run(runs.milo())
    areas = {"medical": 78, "nutritional": 64, "activity": 65, "behavioral": 80, "hygiene": 70}
    out = [Row(c, "Milo", "overall score", 71, m.overall, "Stay 71", OK if m.overall == 71 else WRONG, "" if m.overall == 71 else "engine_changed", 100),
           Row(c, "Milo", "area scores", str(areas), str(m.areas), "Stay the same", OK if m.areas == areas else WRONG, "" if m.areas == areas else "engine_changed", 100)]
    tests = [m, runs.Run(runs.ayden())] + [runs.Run(runs.load(os.path.join(ROOT, "examples", "dog", f))) for f in sorted(os.listdir(os.path.join(ROOT, "examples", "dog"))) if f.endswith("-answers.json")]
    for r in tests + [dog(n, m, 40) for n in SAMPLE_BREEDS for m in (3, 36, 200)]:
        if not r.aborted:
            good = r.mirror_ok()
            out.append(Row(c, f"{r.answers.get('pet_name')} {r.answers.get('breed') or 'mixed'} {age_text(r.months)}", "point breakdown adds up to the engine's score", "yes", "yes" if good else "no",
                           "Add up exactly", OK if good else WRONG, "" if good else "engine_changed", 90))
    return out


CHECKS = [("Age", check_age), ("Birthdays and age limits", check_birthdays), ("Weight", check_weight), ("Body condition", check_body_condition), ("All 120 breeds and sizes", check_breeds),
          ("Realistic pairs", check_pairs), ("Emergencies", check_emergencies), ("Other warning signs", check_warning_signs), ("Ayden", check_ayden), ("Safety", check_safety)]
