"""Chinchilla: app answers -> profile -> rubric answers. Logic document: Clinical Review Small Mammals 2 v1.0, sections 3 and 4. Numbers marked VALIDATE are proposals."""
from ..exotic import core, pocket

DATA = pocket.data_dir(__file__)
STAGES = [("Kit", 0), ("Young", 2), ("Adult", 8), ("Senior", 108)]                  # CH06; VALIDATE: senior from 9 years
SENIOR, YOUNG = 108, "kits"
OUT_MINUTES = 60                                                            # VALIDATE: CH01 suggests 2 hours
ALFALFA_TO = 6                                                              # CH07: alfalfa hay only under 6 months, or while nursing


def breeds():
    return {r["breed"].lower(): r for r in core.rows(DATA, "chinchilla-kinds.csv")}


def search_breeds(text):
    return core.search([r["breed"] for r in breeds().values()], text)


def profile(a):
    db = breeds()
    return pocket.profile(a, db.get((a.get("breed") or "").strip().lower()) or db["not sure"], STAGES, YOUNG)


def rubric_answers(a, p):
    r = pocket.flags(a, p)
    fo, beh = a.get("foods") or [], a.get("behaviors") or []
    r["hay_none"], r["hay_short"] = a.get("hay") == "Little or none", (a.get("hay") or "").startswith("Some")
    r["alfalfa"] = a.get("hay_type") == "Alfalfa hay" and r["age_months"] >= ALFALFA_TO and p["expecting"] != "nursing"
    r["pellets_many"], r["pellet_mix"] = (a.get("pellets") or "").startswith("More"), (a.get("pellet_type") or "").startswith("Mix with")
    r["small_cage"], r["flat_cage"] = (a.get("cage_type") or "").startswith("Small"), a.get("cage_type") == "Large, one level"
    r["ball"], r["bad_wheel"] = a.get("ball") == "Used", a.get("wheel") in ("Solid, but smaller", "Wire or mesh")
    if a.get("out_minutes") is not None:
        r["out_minutes"] = float(a["out_minutes"])
    r["activity_answered"] = bool(a.get("cage_type") or a.get("wheel")) or "out_minutes" in r
    r["ring_late"] = a.get("sex") == "Male" and a.get("hair_ring") in ("Longer ago", "Never or not sure")
    r["chews_fur"], r["repeats"] = any(x.startswith("Chews its own") for x in beh), "Repeats the same movement for hours" in beh
    r["hot"], r["no_dust"], r["dust_stays"] = a.get("room_temp") == "Gets hotter", a.get("dust_bath") == "Rarely or never", a.get("dust_bath") == "Dust stays in the cage all the time"
    r["wire"], r["bad_bedding"] = a.get("floor") == "Wire only", a.get("bedding") in ("Cedar or fresh pine", "Wood chips")
    r["clean_late"] = a.get("full_clean") in ("Every 2 weeks", "Less often")
    r["hygiene_answered"] = r["hygiene_answered"] or bool(a.get("dust_bath") or a.get("room_temp"))
    return r
