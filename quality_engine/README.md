# Quality Check Engine

Checks that the health assessment engine treats dogs fairly by age, weight, body condition, breed and size.
It only reads the engine and never changes it. Python 3.9+, standard library only, fixed rules, no AI.

    python3 -m quality_engine                              # run from the pet-health-engine folder; about 10-30 seconds
    python3 -m unittest quality_engine.tests.test_dog      # proves the checks catch real faults

On Windows, use `python` instead of `python3`. The name has an underscore because Python can't run a folder with a space.

| File | What it holds |
|---|---|
| results/dog/report.md | The short report. Start here |
| results/dog/all-results.csv | Every comparison: before, after, what should happen, verdict |
| dog/checks.py | The checks, and what should and should not change |
| dog/fixes.py | Fixes compared for Ayden, worked out on a copy |
| dog/runs.py | Runs the dog engine and traces each lost point to a reason |
| dog/writer.py | Writes the report |
| dog/cases/ayden-answers.json | Ayden's own answers (owner name removed) |
| common.py | Verdicts and testing limits (score 2 points, calories 20%) |

Exit code 1 means a safety problem: a missed emergency, a softer warning for an old dog, or changed engine scoring.
If the scoring in engine/dog/rubric.py is changed on purpose, update `penalties` in dog/runs.py and the Milo numbers in dog/checks.py.
Cats come next, in their own cat/ folder with their own rules.
