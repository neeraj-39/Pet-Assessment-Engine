"""Draft points for fish. ALL numbers are Spencera proposals pending vet review; there is no sample scorecard to calibrate to."""
from ..exotic import core
from . import mapping

PENALTIES = [
    ("medical", "deaths", 12, "two or more fish died in the last month", lambda r: r["deaths"]),
    ("medical", "one_death", 5, "a fish died in the last month", lambda r: r["one_death"]),
    ("medical", "no_quarantine", 10, "new fish aren't kept apart first", lambda r: r["no_quarantine"]),
    ("medical", "short_quarantine", 4, "new fish are kept apart for under 30 days", lambda r: r["short_quarantine"]),
    ("medical", "new_mixed", 6, "a new fish went straight into the tank", lambda r: r["new_mixed"]),
    ("medical", "otc", 8, "antibiotics used without a vet", lambda r: r["otc"]),
    ("medical", "no_vet", 4, "no vet who treats fish yet", lambda r: r["no_vet"]),
    ("nutritional", "leftovers", 10, "often more food than the fish can finish", lambda r: r["leftovers"]),
    ("nutritional", "often", 6, "fed 4 or more times a day", lambda r: r["often"]),
    ("nutritional", "one_food", 5, "always the same food", lambda r: r["one_food"]),
    ("nutritional", "old_food", 4, "dry food open for over 2 months", lambda r: r["old_food"]),
    ("behavioral", "bullied", 10, "chased or nipped by other fish", lambda r: r["bullied"]),
    ("behavioral", "small_school", 8, "a schooling fish in a group under 5", lambda r: r["small_school"]),
    ("behavioral", "no_hiding", 8, "nowhere to hide", lambda r: r["no_hiding"]),
    ("behavioral", "light", 8, "lights on day and night", lambda r: r["light"]),
    ("behavioral", "sun", 4, "tank in direct sun", lambda r: r["sun"]),
    ("behavioral", "pacing", 5, "swims up and down the glass for hours", lambda r: r["pacing"]),
    ("hygiene", "ammonia", 14, "ammonia or nitrite in the water", lambda r: r["w"]["ammonia"] or r["w"]["nitrite"]),
    ("hygiene", "nofilter", 12, "no filter", lambda r: r["nofilter"]),
    ("hygiene", "filter_off", 6, "filter switched off at times", lambda r: r["filter_off"]),
    ("hygiene", "no_conditioner", 12, "tap water not treated for chlorine", lambda r: r["no_conditioner"]),
    ("hygiene", "some_conditioner", 6, "tap water not always treated for chlorine", lambda r: r["sometimes_conditioner"]),
    ("hygiene", "change_never", 12, "water topped up but never changed", lambda r: r["change_never"]),
    ("hygiene", "change_late", 8, "water changed less often than monthly", lambda r: r["change_late"]),
    ("hygiene", "change_all", 6, "all the water changed at once", lambda r: r["change_all"]),
    ("hygiene", "test_never", 8, "water never tested", lambda r: r["test_never"]),
    ("hygiene", "test_late", 4, "water not tested for over a month", lambda r: r["test_late"]),
    ("hygiene", "temp", 8, "water temperature outside the target", lambda r: r["w"]["temp"] > 0),
    ("hygiene", "ph", 5, "pH outside the target", lambda r: r["w"]["ph"]),
    ("hygiene", "gravity", 6, "salt level outside the target", lambda r: r["w"]["gravity"]),
    ("hygiene", "nitrate", 5, "high nitrate", lambda r: r["w"]["nitrate"]),
]
SPACE_MOST = 30        # most points lost for a small tank. VALIDATE


def scored(area, r):
    return {"medical": r["medical_answered"], "nutritional": r["bcs"] is not None, "activity": r["gallons"] is not None and r["need"] is not None and not r["activity_unscored"], "behavioral": r["behavior_answered"], "hygiene": r["hygiene_answered"]}[area]


def extra(area, r):
    pts = core.shortfall(r["gallons"], r["need"], SPACE_MOST) if area == "activity" else 0
    return [(pts, f"{r['gallons']:g} of the {r['need']:g} gallons these fish need")] if pts else []


def targets(r):
    return {"gallons": r["need"], "test": "every day until ammonia and nitrite stay at 0" if r["new_tank"] or r["w"]["ammonia"] or r["w"]["nitrite"] else "every week", "change": "10-25% every 2 weeks", "nitrate": mapping.NITRATE_LIMIT[r["water"]] + " mg/L"}
