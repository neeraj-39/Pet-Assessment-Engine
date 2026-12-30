"""Ferret: app answers -> profile -> rubric answers. Logic document: Clinical Review Small Mammals 2 v1.0, sections 3 and 4. Numbers marked VALIDATE are proposals."""
from ..exotic import core, pocket

DATA = pocket.data_dir(__file__)
STAGES = [("Kit", 0), ("Young", 4), ("Adult", 12), ("Senior", 72)]                  # FR04; VALIDATE: senior from 6 years
SENIOR, YOUNG = 72, "kits"
CAGE = (36, 36, 24)                                                         # FR03: inches, at least 3 ft wide, 3 ft deep and 2 ft high
OUT_HOURS = 2                                                               # VALIDATE: FR03 says 2-4 hours, FR17 about 2
OFTEN_FROM = 36                                                             # VALIDATE: check-ups every 6 months from 3 years (FR13, FR17)
LATE = ("Overdue", "Never given")
DRY = ("Dry ferret food", "Dry cat or kitten food")


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "ferret-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def profile(a):
    """Ferrets have coat colors, not breeds with different risks, so the table is by sex."""
    return pocket.profile(a, breeds()["female" if a.get("sex") == "Female" else "male"], STAGES, YOUNG)


def rubric_answers(a, p):
    r = pocket.flags(a, p)
    fo, beh = a.get("foods") or [], a.get("behaviors") or []
    r["medical_answered"] = r["medical_answered"] or any(a.get(k) for k in ("vac_rabies", "vac_distemper", "heartworm"))
    r["vaccine"], r["heartworm"] = a.get("vac_rabies") in LATE or a.get("vac_distemper") in LATE, a.get("heartworm") in ("Some months", "No")
    r["no_dry"] = bool(fo) and not any(x in DRY for x in fo)
    r["sweets"], r["raw"], r["set_meals"] = "Fruit, sweets or dairy" in fo, "Raw or whole prey" in fo, a.get("food_always") == "No, set meals"
    size = [a.get(k) for k in ("cage_length", "cage_width", "cage_height")]
    if all(size):
        r["cage"] = [float(x) for x in size]
        r["small_cage"] = a.get("enclosure") != "Free-roam room" and any(x < need for x, need in zip(sorted(r["cage"][:2]) + r["cage"][2:], CAGE))
    if a.get("out_hours") is not None:
        r["out_hours"] = float(a["out_hours"])
    r["activity_answered"] = "cage" in r or "out_hours" in r
    r["not_proofed"], r["chews_rubber"], r["bites"] = a.get("proofed") in ("Partly", "No"), "Chews or swallows rubber, foam or fabric" in beh, "Bites hard" in beh
    r["behavior_answered"] = r["behavior_answered"] or bool(a.get("proofed"))
    r["wire"], r["bad_litter"] = a.get("floor") == "Bare wire", a.get("litter") in ("Clumping or clay", "Wood chips")
    r["litter_late"], r["wash_late"] = a.get("litter_clean") in ("A few times a week", "Weekly or less"), a.get("bedding_washed") in ("Every 2 weeks", "Less often")
    r["ears"] = any(x in (a.get("ears") or []) for x in ("Dark or crumbly wax", "Bad odor"))
    return r
