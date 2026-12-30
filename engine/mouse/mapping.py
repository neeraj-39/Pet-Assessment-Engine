"""Mouse: app answers -> profile -> rubric answers. Logic document: Clinical Review Small Mammals 2 v1.0, sections 3 and 4. Numbers marked VALIDATE are proposals."""
from ..exotic import core, pocket

DATA = pocket.data_dir(__file__)
STAGES = [("Pup", 0), ("Young", 1), ("Adult", 3), ("Senior", 18)]                   # VALIDATE: senior from 18 months
SENIOR, YOUNG = 18, "pups"
CAGE_FLOOR, EXTRA_FLOOR = 18 * 18, 100                                       # MS03: 18 x 18 inches for up to three mice. VALIDATE: 100 square inches for each extra mouse
PELLETS = "Pellets or lab blocks"


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "mouse-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def profile(a):
    db = breeds()
    return pocket.profile(a, db.get((a.get("breed") or "").strip().lower()) or db["not sure"], STAGES, YOUNG)


def rubric_answers(a, p):
    r = pocket.flags(a, p)
    fo, beh = a.get("foods") or [], a.get("behaviors") or []
    co = a.get("company")
    r["no_pellets"], r["seeds_only"], r["seeds_too"] = bool(fo) and PELLETS not in fo, "Seed mix" in fo and PELLETS not in fo, "Seed mix" in fo and PELLETS in fo
    r["sugary"], r["bowl"] = "Sugary or fatty treats" in fo, a.get("food_amount") == "More, or the bowl is always full"
    r["both_sexes"] = co == "Yes, males and females together" and a.get("spay_neuter") != "Spayed / Neutered"
    r["floor_need"] = CAGE_FLOOR + EXTRA_FLOOR * max(0, int(a.get("group_size") or 1) - 3)
    if a.get("cage_length") and a.get("cage_width"):
        r["cage_sqin"] = round(float(a["cage_length"]) * float(a["cage_width"]))
    r["activity_answered"] = "cage_sqin" in r or bool(a.get("wheel"))
    r["no_wheel"], r["wire_wheel"] = a.get("wheel") == "No wheel", a.get("wheel") == "Wire or mesh"
    r["fights"] = "Fights" in beh
    r["male_alone"], r["alone"] = r["alone"] and a.get("sex") == "Male", r["alone"] and a.get("sex") == "Female"      # a male alone loses no points
    r["no_nest"] = r["no_hide"] or a.get("nesting") == "No"
    r["pulls_fur"], r["quiet_nights"] = "Chews fur off itself or another mouse" in beh, "Barely comes out at night" in beh
    r["bad_bedding"], r["wire"] = a.get("bedding") == "Pine or cedar", a.get("floor") == "Wire or mesh"
    r["clean_late"] = a.get("full_clean") in ("Every 2 weeks", "Less often")
    return r
