"""Gerbil: app answers -> profile -> rubric answers. Logic document: Clinical Review Small Mammals 2 v1.0, sections 3 and 4. Numbers marked VALIDATE are proposals."""
from ..exotic import core, pocket

DATA = pocket.data_dir(__file__)
STAGES = [("Pup", 0), ("Young", 1), ("Adult", 3), ("Senior", 22)]                   # VALIDATE: senior from 22 months
SENIOR, YOUNG = 22, "pups"
TANK_GAL, EXTRA_GAL = 20, 5                                                 # VALIDATE: 20 gallons for up to two (GB08), 5 more for each extra one (GB03)
PELLETS = "Pellets or lab blocks"


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "gerbil-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def profile(a):
    db = breeds()
    return pocket.profile(a, db.get((a.get("breed") or "").strip().lower()) or db["not sure"], STAGES, YOUNG)


def rubric_answers(a, p):
    r = pocket.flags(a, p)
    fo, beh = a.get("foods") or [], a.get("behaviors") or []
    pellets, seeds = PELLETS in fo or "Seed and pellet mix" in fo, "Seeds only" in fo
    r["seeds_only"], r["mix"] = bool(fo) and not pellets, "Seed and pellet mix" in fo and PELLETS not in fo
    r["seeds"] = seeds
    r["sugary"], r["bowl"] = "Sugary treats" in fo, a.get("food_amount") == "More, or the bowl is always full"
    r["tail_lift"] = a.get("pick_up") == "By the tail"
    n = int(a.get("group_size") or 1)
    r["tank_need"] = TANK_GAL + EXTRA_GAL * max(0, n - 2)
    if a.get("tank_gallons"):
        r["tank"] = float(a["tank_gallons"])
    r["no_wheel"], r["wire_wheel"] = a.get("wheel") == "No wheel", a.get("wheel") == "Slatted, wire or mesh"
    r["activity_answered"] = bool(a.get("wheel")) or "tank" in r
    r["alone_fights"] = r["alone"] and a.get("alone_why") == "Yes"                # a gerbil kept alone because it fights loses no points
    r["alone"] = r["alone"] and not r["alone_fights"]
    r["thin_bedding"], r["bars"], r["bites"] = a.get("burrow") == "A thin layer", "Chews the bars" in beh or "Digs in one corner for hours" in beh, "Bites" in beh
    r["damp"], r["bad_bedding"], r["wire"] = a.get("humidity") == "50% or more", a.get("bedding") == "Pine or cedar", a.get("floor") == "Wire or mesh"
    r["no_sand"], r["clean_late"] = a.get("sand_bath") == "Never", a.get("full_clean") == "Less often"
    r["hygiene_answered"] = r["hygiene_answered"] or bool(a.get("humidity") or a.get("sand_bath"))
    return r
