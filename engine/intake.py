"""Interactive intake: asks every visible field in screen order, with cascades and validation.
Press Enter to skip an optional field. Type 'back' is not supported; re-run to change answers."""
import importlib
from . import food_lookup, inputs, mapping, urgency

# The animal is picked at the start of run(). These four names are swapped to the cat versions for a cat (engine/cat/*).
_DOG = dict(food_lookup=food_lookup, inputs=inputs, mapping=mapping, urgency=urgency)
ANIMALS = ["Dog", "Cat", "Horse", "Rabbit", "Guinea pig", "Hamster", "Bird", "Fish", "Ferret", "Gerbil", "Rat", "Mouse", "Chinchilla", "Reptile"]


def _use(species):
    """Point the module-level helpers at the modules of the chosen animal."""
    global food_lookup, inputs, mapping, urgency
    if species == "Cat":
        from .cat import food_lookup as f, inputs as i, mapping as m, urgency as u
        food_lookup, inputs, mapping, urgency = f, i, m, u
    elif species in ("Horse", "Rabbit", "Guinea pig", "Hamster", "Bird", "Fish", "Ferret", "Gerbil", "Rat", "Mouse", "Chinchilla", "Reptile"):
        food_lookup, inputs, mapping, urgency = (importlib.import_module(f".{species.lower().replace(' ', '_')}.{k}", __package__) for k in ("food_lookup", "inputs", "mapping", "urgency"))
    else:
        food_lookup, inputs, mapping, urgency = (_DOG[k] for k in ("food_lookup", "inputs", "mapping", "urgency"))


_EOF = False   # set when the input ends, so a required question stops with an error instead of asking forever


def _ask(prompt):
    global _EOF
    try:
        return input(prompt).strip()
    except EOFError:
        _EOF = True
        return ""


def _required_again():
    if _EOF:
        raise SystemExit("\nThe input ended before a required question was answered. Nothing was saved.")
    print("   This one is required.")


def _choose(f, multi=False):
    opts = f["options"] + (["Other (type it)"] if f.get("allow_other") else [])
    labels = f.get("labels") or {}   # display wording only; the stored answer stays the option value
    for i, o in enumerate(opts, 1):
        print(f"   {i}. {labels.get(o, o)}")
    hint = "numbers separated by commas" if multi else "a number"
    while True:
        raw = _ask(f"   Choose {hint}{'' if f['required'] else ' (Enter to skip)'}: ")
        if not raw:
            if f["required"]:
                _required_again()
                continue
            return None
        picks = [x.strip() for x in raw.split(",")] if multi else [raw]
        out, ok = [], True
        for x in picks:
            if x.isdigit() and 1 <= int(x) <= len(opts):
                out.append(opts[int(x) - 1])
            else:
                m = [o for o in opts if o.lower() == x.lower()]
                if m:
                    out.append(m[0])
                else:
                    ok = False
        if not ok:
            print("   Please pick from the list.")
            continue
        if "Other (type it)" in out:
            out.remove("Other (type it)")
            out += [t.strip() for t in _ask("   Type it (comma-separated): ").split(",") if t.strip()]
            if not out:
                print("   Please type it, or pick from the list.")
                continue
        return out if multi else out[0]


def _number(f, prompt="   Value"):
    while True:
        raw = _ask(f"{prompt}{'' if f['required'] else ' (Enter to skip)'}: ")
        if not raw:
            if f["required"]:
                _required_again()
                continue
            return None
        try:
            v = float(raw)
        except ValueError:
            print("   Please enter a number.")
            continue
        if not (f.get("min", float("-inf")) <= v <= f.get("max", float("inf"))):
            print(f"   Please enter {f.get('min')} to {f.get('max')}.")
            continue
        return int(v) if v.is_integer() else v


def ask_field(f, answers):
    if f.get("options_fn"):
        f = dict(f, options=inputs.options(f, answers))
    if f.get("label_fn"):
        f = dict(f, label=f["label_fn"](answers), labels=f["labels_fn"](answers))
    unit = answers.get(f.get("unit_field")) if f.get("unit_field") else None   # units are asked first, so the quantity question can name them
    print(f"\n{f['label']}" + (f"  (in {unit})" if unit else "") + ("" if f["required"] else "  [optional]") + (f"  ({f['help']})" if f.get("help") else ""))
    t = f["type"]
    if t == "single":
        if len(f["options"]) == 1:
            print(f"   {f['options'][0]}")
            return f["options"][0]
        return _choose(f)
    if t == "multi":
        return _choose(f, multi=True)
    if t == "number":
        return _number(f)
    if t == "text":
        while True:
            v = _ask("   > ")
            if v or not f["required"]:
                return v or None
            _required_again()
    if t == "textlist":
        v = _ask("   > ")
        return [x.strip() for x in v.split(",") if x.strip()] or None
    if t == "age":
        y = _number(dict(required=True, min=0, max=f.get("max_years", 30)), "   Years")
        m = _number(dict(required=False, min=0, max=11), "   Months")
        return {"years": y, "months": m or 0}
    if t == "weight":
        unit = _choose(dict(options=["lb", "kg"], required=True))
        lo, hi = (f["min"], f["max"]) if unit == "lb" else f.get("kg_range", (0.2, 113))
        return {"value": _number(dict(required=True, min=lo, max=hi), f"   Weight in {unit}"), "unit": unit}
    if t in ("food_product", "food_product2"):
        q = _ask("   > ")
        if not q:
            return None
        row, status, alts = food_lookup.resolve(answers.get("food2_brand" if t == "food_product2" else "food_brand"), q)
        if status == "ambiguous":
            opts = [f"{h['product']} - {h['variant']}" for h in alts] + ["None of these"]
            print("   More than one product matches. Which one is on the bag?")
            pick = _choose(dict(options=opts, required=True))
            if pick == "None of these":
                return q
            row, status = alts[opts.index(pick)], "catalog"
            q = pick
        if row:
            print(f"   Found: {row.get('kcal_per_cup') or '-'} kcal/cup, {row.get('kcal_per_kg') or '-'} kcal/kg ({row['verified']}; {row['source']})")
        else:
            print({"no_key": "   Not in the food catalog, and web lookup is off (no ANTHROPIC_API_KEY). Feeding amount won't be scored.",
                   "not_found": "   Couldn't find calorie data for that product. Feeding amount won't be scored."}.get(status, f"   Lookup failed ({status}). Feeding amount won't be scored."))
        return q
    if t == "breed":
        while True:
            q = _ask("   Type part of the breed name (or 'other'): ")
            if not q and not f["required"]:
                return None
            if q.lower() in ("other", "not listed"):
                return "Other / not listed"
            hits = mapping.search_breeds(q)
            if len(hits) == 1:
                print(f"   -> {hits[0]}")
                return hits[0]
            if not hits:
                print("   No match. Try fewer letters, or type 'other'.")
                continue
            return _choose(dict(options=hits[:15] + ["Other / not listed"], required=True))
    raise ValueError(t)


def run(species=None):
    """Ask the animal first (see ANIMALS), then the screens for that animal. Pass species (any capitalisation) to skip the question."""
    global _EOF
    _EOF = False
    if species is not None:
        known = {x.lower(): x for x in ANIMALS}
        if str(species).strip().lower() not in known:
            raise ValueError(f"Unknown animal {species!r}. Choose one of: {', '.join(ANIMALS)}.")
        species = known[str(species).strip().lower()]
    else:
        print("Spencera Pet Parent App: Health Assessment\nWhich animal is this assessment for?")
        species = _choose(dict(options=ANIMALS, required=True))
    _use(species)
    answers, step = {"species": species}, 0
    print(f"Spencera Pet Parent App: Health Assessment ({species})\nA care guide based on your answers, not a diagnosis.")
    for f in inputs.FIELDS:
        if f["id"] == "species":
            continue
        if f["step"] != step:
            step = f["step"]
            print("\n" + "=" * 60 + f"\n{inputs.STEP_TITLES[step]}\n" + "=" * 60)
            if step == 4:
                print("Every card here is optional; skipped cards drop out of the score.")
        if not inputs.visible(f, answers):
            continue
        v = ask_field(f, answers)
        if v not in (None, [], ""):
            answers[f["id"]] = v
        stop = getattr(inputs, "stop_message", lambda a: None)(answers)   # an animal this engine does not cover (donkeys and mules)
        if stop:
            print("\n" + stop)
            answers["_stopped"] = True
            return answers
        if f["id"] == "pregnant" and any(x != "No" and not x.startswith("In heat") for x in (v if isinstance(v, list) else [v] if v else [])):
            print("   Noted. The activity, food, behavior and grooming advice will be adjusted for this.")
        if f["id"] in ("breed", "breed_secondary", "size_class"):
            answers["_joint_risk"] = mapping.profile(answers)["joint_risk"]
        # A medicine word gets its own question next, so it must not stop the assessment yet. Any other emergency still does.
        waiting = {urgency.MED_FIELDS[k]: urgency.MED_OK for k in getattr(urgency, "MED_FIELDS", {}) if urgency.med_pending(answers, k)}
        if f["id"] in ("eating", "concerns", "concerns_other", "med_check", "condition_notes", "med_check_notes") and urgency.emergency_selected(dict(answers, **waiting)):
            name = answers.get("pet_name") or "Your pet"
            print("\n" + "!" * 60 + "\n" + urgency.EMERGENCY_HEADLINE.format(name=name).upper() + "\n" + urgency.EMERGENCY_MESSAGE)
            print("Your answers are saved. " + urgency.RESUME_NOTE.format(name=name) + "\n" + "!" * 60)
            answers["_aborted"] = True
            return answers
    return answers
