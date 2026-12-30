"""Shared by every animal: the result row, the verdicts, the testing limits and the engine fingerprint."""
import csv, hashlib, os
from dataclasses import asdict, dataclass, fields

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

OK, TOO_LITTLE, TOO_MUCH, WRONG = "OK", "Too little change", "Too much change", "Wrong"

# Testing limits. These are NOT medical numbers: they only decide what gets flagged.
SCORE_LIMIT = 2.0      # points out of 100 with no stated reason (agreed with Neeraj, 23 Dec 2026)
KCAL_STEP_LIMIT = 20   # % change in calories overnight; same width as the +/-20% range the engine prints

BAND_ORDER = {"U1": 1, "U2": 2, "U3": 3, "U4": 4, "U5": 5, None: 6}


@dataclass
class Row:
    check: str          # which check, for example "2 Birthdays"
    case: str           # the animal and what was changed
    measure: str        # what was compared
    before: object
    after: object
    should: str         # what should happen
    verdict: str
    problem: str = ""   # key in the PROBLEMS table when the verdict is not OK
    size: float = 0.0   # how big the problem is; only used to pick the worst case
    note: str = ""


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=[x.name for x in fields(Row)])
        w.writeheader()
        w.writerows(asdict(r) for r in rows)


def engine_fingerprint():
    """One hash over every engine .py and .csv file, taken before and after a run to prove nothing was changed."""
    h = hashlib.sha256()
    for folder, dirs, files in os.walk(os.path.join(ROOT, "engine")):
        dirs[:] = sorted(d for d in dirs if d != "__pycache__")
        for name in sorted(files):
            if name.endswith((".py", ".csv")):
                p = os.path.join(folder, name)
                h.update(os.path.relpath(p, ROOT).replace(os.sep, "/").encode())
                with open(p, "rb") as f:
                    h.update(f.read())
    return h.hexdigest()
