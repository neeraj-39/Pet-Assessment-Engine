"""Rat: app answers -> profile -> rubric answers. Logic document: Clinical Review Small Mammals 2 v1.0, sections 3 and 4. Numbers marked VALIDATE are proposals."""
from ..shared import core, pocket

DATA = pocket.data_dir(__file__)
STAGES = [("Pup", 0), ("Young", 1), ("Adult", 3), ("Senior", 20)]                   # VALIDATE: senior from 20 months
SENIOR, YOUNG = 20, "pups"
CAGE_FLOOR, CAGE_HEIGHT, EXTRA_FLOOR = 24 * 24, 24, 288                      # RT11: 24 x 24 x 24 inches. VALIDATE: 2 square feet more for each rat after the second
OUT_MINUTES = 30                                                            # RT12
PELLETS = "Pellets or lab blocks"


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "rat-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def profile(a):
    db = breeds()
    return pocket.profile(a, db.get((a.get("breed") or "").strip().lower()) or db["not sure"], STAGES, YOUNG)


def rubric_answers(a, p):
    r = pocket.flags(a, p)
    fo, beh = a.get("foods") or [], a.get("behaviors") or []
    r["no_pellets"], r["seeds_only"], r["seeds_too"] = bool(fo) and PELLETS not in fo, "Seed mix" in fo and PELLETS not in fo, "Seed mix" in fo and PELLETS in fo
    r["sugary"], r["bowl"] = "Sugary or fatty treats" in fo, a.get("food_amount") == "More, or the bowl is always full"
    r["smoke"] = a.get("smoke") == "Yes"
    r["floor_need"] = CAGE_FLOOR + EXTRA_FLOOR * max(0, int(a.get("group_size") or 1) - 2)
    if a.get("cage_length") and a.get("cage_width"):
        r["cage_sqin"] = round(float(a["cage_length"]) * float(a["cage_width"]))
        r["cage_share"] = min(1.0, r["cage_sqin"] / r["floor_need"], float(a.get("cage_height") or CAGE_HEIGHT) / CAGE_HEIGHT)      # the smaller of floor and height
    if a.get("out_minutes") is not None:
        r["out_minutes"] = float(a["out_minutes"])
    r["activity_answered"] = "cage_sqin" in r or "out_minutes" in r or bool(a.get("wheel"))
    r["wire_wheel"], r["small_wheel"] = a.get("wheel") == "Wire or mesh", a.get("wheel") == "Smooth, but smaller"
    r["pulls_fur"], r["bites"] = "Pulls out its own or another rat's fur" in beh, "Bites" in beh
    r["bad_bedding"], r["glass"], r["wire"] = a.get("bedding") in ("Aspen or other wood shavings", "Pine or cedar"), a.get("enclosure") == "Glass tank or plastic bin", a.get("floor") == "Wire or mesh"
    r["clean_late"] = a.get("full_clean") in ("Every 2 weeks", "Less often")
    return r
