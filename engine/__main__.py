"""Usage:
  python -m engine                          asks which animal first, then the questions -> output/<pet>-scorecard.html (other animals: output/cat/, output/horse/, ...)
  python -m engine --answers file.json      run from saved answers (Input File format)
  python -m engine --rules                  print the dog rule table (add --species cat, horse, rabbit, guinea-pig, hamster, bird, fish, ferret, gerbil, rat, mouse, chinchilla or reptile for the others)
Options: --out PATH, --save-answers PATH, --photo PATH (the pet's photo for the cover), --json (also write the scores and rules fired)
Each run writes two files: <pet>-scorecard.html (computer screen, tablet, PDF) and <pet>-scorecard-mobile.html (phone).
"""
import argparse, datetime, importlib, json, os, sys
from . import intake, render


def _species(a):
    s = str(a.get("species") or "Dog").strip().capitalize()
    if s not in intake.ANIMALS:
        raise SystemExit(f"Unknown animal {a.get('species')!r} in the answers. Choose one of: {', '.join(intake.ANIMALS)}.")
    return s


def _module(species, name):
    """engine/<species>/<name>.py, for example engine/guinea_pig/report.py."""
    return importlib.import_module(f".{species.lower().replace(' ', '_').replace('-', '_')}.{name}", __package__)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="engine")
    ap.add_argument("--answers")
    ap.add_argument("--out")
    ap.add_argument("--save-answers")
    ap.add_argument("--photo", help="picture file for the cover; without it the report shows a drawing of the animal")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--rules", action="store_true")
    ap.add_argument("--species", choices=["dog", "cat", "horse", "rabbit", "guinea-pig", "hamster", "bird", "fish", "ferret", "gerbil", "rat", "mouse", "chinchilla", "reptile"], default="dog", help="used with --rules")
    x = ap.parse_args(argv)
    if x.rules:
        for r in _module(x.species, "rules").RULES:
            print(f"| {r['id']} | {r['area']} | {r['title']} | {r['when']} | {', '.join(r['sources']) or '-'} |")
        return
    a = json.load(open(x.answers)) if x.answers else intake.run()
    if a.get("_stopped"):
        return
    species = _species(a)
    if species not in ("Dog", "Cat"):
        a["species"] = species
        stop = getattr(_module(species, "inputs"), "stop_message", lambda a: None)(a)
        if stop:
            print(stop)
            return
    else:
        if species == "Cat":
            a["species"] = "Cat"
        a["_joint_risk"] = _module(species, "mapping").profile(a)["joint_risk"]
    rep = _module(species, "report")
    folder = os.path.join("output", species.lower().replace(" ", "-")) if species != "Dog" else "output"
    if x.save_answers or not x.answers:
        path = x.save_answers or os.path.join(folder, f"{(a.get('pet_name') or 'pet').lower()}-answers.json")
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        json.dump({k: v for k, v in a.items() if not k.startswith("_")}, open(path, "w"), indent=1)
        print(f"\nAnswers saved: {path}")
    res = rep.build(a)
    out = x.out or os.path.join(folder, f"{(a.get('pet_name') or 'pet').lower()}-scorecard.html")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    photo = x.photo or a.get("photo")
    if photo:
        if not os.path.isfile(photo):
            raise SystemExit(f"Photo not found: {photo}")
        res["content"]["pet"]["photo"] = photo
    mobile = out.rsplit(".", 1)[0] + "-mobile.html"
    for path, view in ((out, "web"), (mobile, "mobile")):
        with open(path, "w", encoding="utf-8") as f:
            f.write(render.render(res["content"], view))
    u = res["content"]["urgency"]
    if res.get("aborted"):
        print(f"\n{a.get('pet_name')}: status {res['content']['status']} (internal). Owner sees: {u['headline']}. No score or care plan.")
    else:
        sc = res["scores"]
        print(f"\n{a.get('pet_name')}: {sc['overall']}/100 ({sc['band']}), healthy peer {sc['peer_overall']}, biggest gap {sc['biggest_gap_area']}")
        print("Areas: " + ", ".join(f"{k} {v['score']}" for k, v in sc["areas"].items()))
    for f in u["findings"]:
        print(f"  {render.PRIORITY[f['band']]}: {f['sign']}: {f['guidance']}")
    print(f"Report: {out}\nPhone version: {mobile}")
    if x.json:
        j = out.rsplit(".", 1)[0] + ".json"
        json.dump({k: res.get(k) for k in ("profile", "rubric_answers", "scores", "rules_fired", "findings", "aborted")}, open(j, "w"), indent=1, default=str)
        print(f"Details: {j}")


if __name__ == "__main__":
    main()
