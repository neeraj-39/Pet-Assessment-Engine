"""Writes the short plain report for dogs."""
import datetime
from ..common import KCAL_STEP_LIMIT, OK, SCORE_LIMIT, TOO_LITTLE, TOO_MUCH, WRONG
from .checks import PROBLEMS
from .fixes import TEST_PEER_DROP
from .runs import breed_table

# (check, words in the measure, sentence). Shown under "What is fine" only when every matching row is OK.
FINE = [
    ("7 Emergencies", "urgency", "Emergencies: all {n} tests stopped the assessment, at every age, breed and size."),
    ("8 Warning signs", "", "Warning signs: never softer for an old dog ({n} comparisons)."),
    ("3 Weight", "calories", "Weight: calories go up smoothly with weight ({n} comparisons)."),
    ("3 Weight", "score", "Weight alone does not change the score ({n} comparisons)."),
    ("4 Body condition", "score", "Body condition changes only nutrition, and in the right direction ({n} comparisons)."),
    ("1 Age", "overall score", "Age alone never moves the score by more than the limit without a stated reason ({n} comparisons)."),
    ("5 Breeds", "breed file", "Breed file: ages and weights are in a sensible order for all {n} breeds."),
    ("11 Safety", "", "Safety: Milo is still 71/100, and the engine files were not changed."),
]


def problems(rows):
    """[(key, worst row, all rows of that problem)] in order of importance."""
    out = []
    for key in PROBLEMS:
        hit = [r for r in rows if r.problem == key]
        if hit:
            out.append((key, max(hit, key=lambda r: r.size), hit))
    return out


def _breeds(hit):
    """Number of different breeds in a list of rows. Each case starts with the breed; "Chihuahua vs X" is about X."""
    names = sorted((r["breed"] for r in breed_table()), key=len, reverse=True)
    cases = [r.case[len("Chihuahua vs "):] if r.case.startswith("Chihuahua vs ") else r.case for r in hit]
    return len({n for c in cases for n in [next((n for n in names if c.startswith(n)), None)] if n})


def report(rows, fix):
    count = {v: sum(r.verdict == v for r in rows) for v in (OK, TOO_LITTLE, TOO_MUCH, WRONG)}
    now, found = fix["now"], problems(rows)
    L = ["# Dog fairness report", "", f"Run on {datetime.date.today():%d %b %Y}. {len(rows):,} comparisons: {count[OK]:,} OK, {count[TOO_LITTLE]:,} too little change, "
         f"{count[TOO_MUCH]:,} too much change, {count[WRONG]:,} wrong.", "",
         "One cause can fail for every breed, so look at the list below, not at the totals.", "", "## What is fine", ""]
    for check, words, text in FINE:
        hit = [r for r in rows if r.check == check and words in r.measure]
        if hit and all(r.verdict == OK for r in hit):
            L.append("- " + text.format(n=f"{len(hit):,}"))
    L += ["", f"## What is unfair: the worst {min(10, len(found))} cases", "", "| # | Problem | Worst case | Numbers | Found in |", "|---|---|---|---|---|"]
    for i, (key, w, hit) in enumerate(found[:10], 1):
        n = _breeds(hit)
        where = f"{n} breeds" if n > 1 else f"{len(hit)} test{'s' if len(hit) > 1 else ''}"
        nums = f"{w.measure}: {w.before} -> {w.after}" + (f"; {w.note}" if w.note else "")
        L.append(f"| {i} | **{PROBLEMS[key][0]}.** {PROBLEMS[key][1]} | {w.case} | {nums} | {where} |".replace("\n", " "))
    if len(found) > 10:
        L.append(f"\n{len(found) - 10} more in all-results.csv.")
    real = [(n, p) for n, p in fix["lost"] if n != "activity below target"]
    act = next((p for n, p in fix["lost"] if n == "activity below target"), 0)
    L += ["", "## Ayden (German Shepherd, 13 years 6 months)", "",
          f"He scores {now['overall']}, a healthy peer {now['peer']}. His most urgent finding is {now['band']}.", "",
          f"- About {sum(p for _, p in real):.0f} of the points he loses come from his care answers, not his age: " + ", ".join(f"{n} {p:g}" for n, p in real) + ". Age should not hide these. (The food amount points are case 2 above.)",
          f"- About {act:g} points come from the {now['target']}-minute activity target. This is the only part of his score that age could fairly change.", "",
          "## Fixes compared (nothing applied)", "",
          "The minutes and the peer change are test values, not proposals. Real ones need a US source and Dr. Anil's approval.", "",
          "| Fix | Ayden's score | Peer | Gap | What it does |", "|---|---|---|---|---|", f"| Now | {now['overall']} | {now['peer']} | {now['gap']} | - |"]
    for t in fix["targets"][1:]:
        L.append(f"| (a) Activity target {t['minutes']} min | {t['overall']} | {now['peer']} | {t['gap']} | Activity {now['areas']['activity']} to {t['activity']} |")
    e, s = fix["peer_in_engine"], fix["peer_shown_only"]
    L += [f"| (b1) Peer {TEST_PEER_DROP} points lower, inside the engine | {e['overall']} | {e['peer']} | {e['gap']} | **Unfair:** his own score falls too, because each area starts at the peer score |",
          f"| (b2) Peer {TEST_PEER_DROP} points lower, only where it is shown | {s['overall']} | {s['peer']} | {s['gap']} | Smaller gap, same score |",
          f"| (c) Add the line \"{fix['line']}\" | {now['overall']} | {now['peer']} | {now['gap']} | Tells the owner his age is unusual; score and urgency stay |", "",
          "**Suggested order**", "",
          "1. (c) first. It uses lifespans we already have from Dr. Anil. Read them from dog-breed-ages.csv only, because the other file disagrees for some breeds.",
          "2. Remove the clashing exercise advice for old dogs. No new medical number is needed.",
          "3. (a) next, once Dr. Anil approves the minutes by age.",
          "4. (b) last. We have no source for a peer score by age and breed. Until then, call it \"healthy dog reference\", not \"healthy 13-year-old\".", "",
          "## Questions for Dr. Anil", "",
          "1. How many minutes a day for an old dog, a puppy, and a small dog in an active breed group (for example a Jack Russell)?",
          "   Starting point, not approved: [PetMD](https://www.petmd.com/dog/wellness/evr_dg_exercise_for_your_senior_dog) (US, written by a vet) says 30 to 60 minutes a day for senior dogs, and that a 20-minute walk can be enough for one with mobility problems.",
          "2. Should calories step down over a few weeks when growth ends or a dog becomes a senior, instead of on one day?",
          "3. If an overweight dog already eats less than the weight-loss target, should the report say \"increase the food\" or \"ask your vet\"?", "",
          "## How results are marked", "",
          f"- Score: more than {SCORE_LIMIT:g} points with no stated reason is \"too much\". Calories: more than {KCAL_STEP_LIMIT}% in one month is \"too much\". These are testing limits, not medical numbers.",
          "- Activity target and peer: only the direction is checked, because there are no approved numbers yet.",
          "- Test dogs use Milo's answers with an ideal body condition, the breed's average weight from Dr. Anil's file, and food matched to the dog.", ""]
    return "\n".join(L)
