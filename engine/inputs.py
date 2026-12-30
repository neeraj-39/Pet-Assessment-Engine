"""Input fields for the Pet Parent App health assessment, Animal type: Dog.

Mirrors the "Input fields" document (app screens Step 1-3) plus the scorecard inputs the
screens do not collect yet (source "Proposed"). Each field:
  id, step, section, label, type, options, required, show_if(answers)->bool, source, help, min, max
Types: text, textlist, single, multi, number, age, weight, breed
A field may have options_fn(answers) -> options, to filter a list by earlier answers.
"""
from . import mapping, urgency

YES_NO = ["Yes", "No"]
CORE_STATUS = ["Up to date", "Overdue", "Not sure"]
NA = "Not Applicable/Unknown"


def _is(field, *values):
    return lambda a: a.get(field) in values


def _has(field, value):
    return lambda a: value in (a.get(field) or [])


def _female_intact(a):
    return a.get("sex") == "Female" and a.get("spay_neuter") in ("Not Spayed / Neutered", "Scheduled")


def _age_in_months(a):
    v = a.get("age") or {}
    return int(v.get("years") or 0) * 12 + int(v.get("months") or 0) if isinstance(v, dict) else None


def _may_be_pregnant(a):
    """Asked on the first screen, right after sex and spay / neuter status: any female that is not known to be spayed
    (unknown status counts, because rescue and foster animals often arrive with no history). Skipped under 6 months:
    the first heat usually comes at 6-12 months (Dr. Anil)."""
    if a.get("sex") != "Female" or a.get("spay_neuter") == "Spayed / Neutered":
        return False
    m = _age_in_months(a)
    return m is None or m >= 6


def _recent_heat_asked(a):
    """The heat, pregnancy and nursing question comes first; this follows only when none of those applies now."""
    return _may_be_pregnant(a) and not mapping.repro_states(a)


def _bcs_asked(a):
    return mapping.repro(a) not in ("pregnant", "nursing")


def _bcs_checks(a):
    return _bcs_asked(a) and a.get("bcs_vet") in (None, "")


def _fix_words(a):
    """Spay / neuter wording for the pet's own sex (the stored answer values stay the same)."""
    w = "spayed" if a.get("sex") == "Female" else "neutered"
    return {"Spayed / Neutered": w.capitalize(), "Not Spayed / Neutered": "Not " + w, "Scheduled": "Surgery scheduled"}


_fix_label = lambda a: "Spay status" if a.get("sex") == "Female" else "Neuter status"


FIELDS = [
    # ---------------- Step 1: pet profile (schema; screen not shared) ----------------
    dict(id="species", step=1, section="Pet profile", label="Animal type", type="single", options=["Dog"], required=True, source="Schema",
         help="Only the dog model exists so far."),
    dict(id="pet_name", step=1, section="Pet profile", label="Pet name", type="text", required=True, source="Schema"),
    dict(id="owner_name", step=1, section="Pet profile", label="Owner name", type="text", required=False, source="Schema"),
    dict(id="breed_type", step=1, section="Pet profile", label="Breed type", type="single",
         options=["Purebred", "Crossbreed (known parents)", "Mixed / unknown"], required=True, source="Schema"),
    dict(id="breed", step=1, section="Pet profile", label="Breed (type to search)", type="breed", required=True, source="Schema",
         show_if=lambda a: a.get("breed_type") in ("Purebred", "Crossbreed (known parents)")),
    dict(id="breed_secondary", step=1, section="Pet profile", label="Second breed (type to search)", type="breed", required=False, source="Schema",
         show_if=_is("breed_type", "Crossbreed (known parents)")),
    dict(id="size_class", step=1, section="Pet profile", label="Size when grown", type="single",
         options=["Small (under 20 lb)", "Medium (20-50 lb)", "Large (51-90 lb)", "Giant (over 90 lb)"], required=True, source="Schema",
         show_if=lambda a: a.get("breed_type") in ("Mixed / unknown", "Crossbreed (known parents)") or a.get("breed") == "Other / not listed"),
    dict(id="age", step=1, section="Pet profile", label="Age", type="age", required=True, source="Schema", help="0-30 years"),
    dict(id="sex", step=1, section="Pet profile", label="Sex", type="single", options=["Male", "Female"], required=True, source="Schema"),
    dict(id="spay_neuter", step=1, section="Pet profile", label="Spay / Neuter Status", label_fn=_fix_label, labels_fn=_fix_words, type="single",
         options=["Spayed / Neutered", "Not Spayed / Neutered", "Scheduled", NA], required=False, source="Screen (moved to the first screen 22 Dec 2026)"),
    dict(id="pregnant", step=1, section="Pet profile", label="Is she in heat (estrus), pregnant (or might be) or nursing now? (pick all that apply)", type="multi",
         options=["No", "In heat (estrus)", "Pregnant or might be", "Nursing puppies"],
         required=False, source="Dr. Anil's heat, pregnancy and nursing guide; order and tick-all from Abhishek, 22 Dec 2026", show_if=_may_be_pregnant),
    dict(id="recent_heat", step=1, section="Pet profile", label="Was she in heat in the last two months?", type="single", options=["Yes", "No", "Not sure"],
         required=False, source="Dr. Anil's heat guide (pyometra often develops in the two months after heat); added by Neeraj, 23 Dec 2026", show_if=_recent_heat_asked),
    dict(id="weight", step=1, section="Pet profile", label="Current weight", type="weight", required=True, source="Proposed range",
         min=0.5, max=250, help="0.5-250 lb (0.2-113 kg)"),

    # ---------------- Step 2: Anything worrying you today? (Clinical Review v1.2, section 4.2) ----------------
    dict(id="concerns", step=2, section="Concerns today", label="Anything worrying you today? (pick all that apply)", type="multi",
         options=["None"] + urgency.CONCERNS, options_fn=lambda a: ["None"] + urgency.concerns_for(a), required=True,
         source="Clinical Review v1.2",
         help="Signs marked as an emergency stop the assessment so you can get help first."),
    dict(id="concerns_other", step=2, section="Concerns today", label="Anything else worrying you? (type it, optional)", type="text", required=False,
         source="Review meeting 19 Dec 2026", help="If this describes an emergency, the health check stops so you can get help first."),

    dict(id="med_check", step=2, section="Concerns today", label=urgency.MED_QUESTION, type="single", options=urgency.MED_OPTIONS, required=True,
         source="Decided by Neeraj, 24 Dec 2026", help="By accident, or not sure, stops the assessment so you can get help first.",
         show_if=lambda a: urgency.med_pending(a, "concerns_other")),

    # ---------------- Step 3: Diet & Activity (screen) ----------------
    dict(id="diet_type", step=3, section="Diet & Activity", label="Diet type (pick all that apply)", type="multi",
         options=["Kibble", "Wet Food", "Fresh Food", "Raw", "Freeze-dried raw", "Home Cooked", "Prescription", "Mixed Diet", "Other", "Not Sure"],
         required=True, source="Screen + Clinical Review v1.2"),
    dict(id="rx_diet_type", step=3, section="Diet & Activity", label="Which prescription diet?", type="single",
         options=["Kidney (renal)", "Digestive (GI)", "Hypoallergenic or skin", "Weight management", "Urinary", "Other", "Not sure"],
         required=False, source="Review meeting 19 Dec 2026 (Dr. Anil)", show_if=_has("diet_type", "Prescription")),
    dict(id="diet_other", step=3, section="Diet & Activity", label="Describe the diet", type="text", required=False, source="Screen",
         show_if=_has("diet_type", "Other")),
    dict(id="food_units", step=3, section="Diet & Activity", label="How do you measure the daily food? (units)", type="single",
         options=["cups/day", "grams/day", "ounces/day", "cans/day", "scoops/day", "kcal/day"], required=True, source="Screen + Proposed"),
    dict(id="food_quantity", step=3, section="Diet & Activity", label="Daily food quantity", type="number", unit_field="food_units", required=True, source="Screen",
         min=0.01, max=5000),
    dict(id="food_brand", step=3, section="Diet & Activity", label="Current food brand / company", type="text", required=False, source="Proposed"),
    dict(id="food_product", step=3, section="Diet & Activity", label="Exact product name (as on the bag)", type="food_product", required=False, source="Proposed",
         show_if=lambda a: bool(a.get("food_brand"))),
    dict(id="appetite", step=3, section="Diet & Activity", label="Appetite", type="single",
         options=["Decreased", "Normal", "Increased", "Picky", "Not Sure"], required=True, source="Screen"),
    dict(id="activity_level", step=3, section="Diet & Activity", label="Activity level", type="single",
         options=["Low", "Moderate", "High", "Very High", "Not Sure"], required=True, source="Screen"),
    # Body condition (Dr. Anil's guide): three plain checks, and the app works out the 1-9 score. Not asked while pregnant or nursing.
    dict(id="bcs_vet", step=3, section="Diet & Activity", label="Body condition score from your vet (1-9), if you have a recent one", type="number", required=False,
         source="Dr. Anil, overweight and BCS guide", min=1, max=9, show_if=_bcs_asked),
    dict(id="bcs_ribs", step=3, section="Diet & Activity", label="Ribs: run your hands along the chest. What do you see and feel?", type="single",
         options=list(mapping.BCS_RIBS) + ["Not sure"], required=True, source="Dr. Anil, overweight and BCS guide", show_if=_bcs_checks),
    dict(id="bcs_waist", step=3, section="Diet & Activity", label="Waist: look from above, behind the ribs", type="single",
         options=list(mapping.BCS_WAIST) + ["Not sure"], required=True, source="Dr. Anil, overweight and BCS guide", show_if=_bcs_checks),
    dict(id="bcs_tuck", step=3, section="Diet & Activity", label="Belly: look from the side", type="single",
         options=list(mapping.BCS_TUCK) + ["Not sure"], required=True, source="Dr. Anil, overweight and BCS guide", show_if=_bcs_checks),
    dict(id="complete_balanced", step=3, section="Diet & Activity", label="Does the food label say 'complete and balanced'? (home cooked: was the recipe made by a veterinary nutritionist?)",
         type="single", options=["Yes", "No", "Not sure"], required=False, source="Proposed"),
    dict(id="treats", step=3, section="Diet & Activity", label="Treats a day", type="single",
         options=["None", "One or two", "Three to five", "More than five", "Table food often", "Not sure"], required=False, source="Clinical Review v1.2"),
    dict(id="activity_minutes", step=3, section="Diet & Activity", label="Minutes of walks and active play per day (Enter = estimate from activity level)",
         type="number", required=False, source="Proposed", min=0, max=600),

    # ---------------- Step 4: Health Background (screen; every card optional) ----------------
    dict(id="conditions", step=4, section="Known Medical Conditions", label="Active conditions", type="multi", allow_other=True,
         options=["None", "Allergies/skin", "Joint/arthritis", "Heart", "Kidney", "Diabetes", "Thyroid", "Seizures", "Active cancer or on treatment", "Cancer history"], required=False, source="Screen + Schema seed list"),
    dict(id="past_injuries", step=4, section="Known Medical Conditions", label="Past injuries / surgeries (comma-separated)", type="textlist", required=False, source="Screen"),
    dict(id="allergy_types", step=4, section="Known Medical Conditions", label="Known allergies", type="multi",
         options=["Food", "Environmental", "Medication"], required=False, source="Screen"),
    dict(id="allergies", step=4, section="Known Medical Conditions", label="Allergy items (comma-separated)", type="textlist", required=False, source="Screen",
         show_if=lambda a: bool(a.get("allergy_types"))),
    dict(id="condition_notes", step=4, section="Known Medical Conditions", label="Notes", type="text", required=False, source="Screen"),
    dict(id="med_check_notes", step=4, section="Known Medical Conditions", label=urgency.MED_QUESTION, type="single", options=urgency.MED_OPTIONS, required=True,
         source="Decided by Neeraj, 24 Dec 2026", show_if=lambda a: urgency.med_pending(a, "condition_notes")),
    dict(id="medications", step=4, section="Current Medications", label="Medications, one by one (comma-separated names)", type="textlist", required=False, source="Screen"),
    dict(id="supplements", step=4, section="Current Supplements", label="Supplements (comma-separated)", type="textlist", required=False, source="Screen"),
    dict(id="vaccine_records", step=4, section="Vaccines", label="Vaccination records", type="single",
         options=["Uploaded", "Adding them now", "Unknown", "Never vaccinated"], required=False, source="Clinical Review v1.2"),
    dict(id="vac_dapp", step=4, section="Vaccines", label="DAPP / DHPP (distemper-parvo)", type="single", options=CORE_STATUS, required=False, source="Schema + Proposed"),
    dict(id="vac_rabies", step=4, section="Vaccines", label="Rabies", type="single", options=CORE_STATUS, required=False, source="Schema + Proposed"),
    dict(id="vac_lepto", step=4, section="Vaccines", label="Leptospirosis", type="single", options=CORE_STATUS, required=False, source="Schema + Proposed"),
    dict(id="vac_lifestyle", step=4, section="Vaccines", label="Lifestyle vaccines given", type="multi",
         options=["Bordetella", "Canine influenza", "Lyme", "None / not sure"], required=False, source="Schema"),
    dict(id="lifestyle", step=4, section="Lifestyle & Home", label="Lifestyle", type="multi",
         options=["Indoor only", "Yard", "Hiking/trails", "Dog parks", "Daycare/boarding/grooming", "Travel", "Hunting/working",
                  "Swimming/water", "Lives with other pets", "Shelter/rescue origin"], required=False, source="Schema"),
    dict(id="living", step=4, section="Lifestyle & Home", label="Where does your dog live?", type="single",
         options=["Indoors only", "Mostly indoors", "Indoors and outdoors", "Mostly outdoors", "Barn or pasture"], required=False, source="Clinical Review v1.2"),
    dict(id="hours_alone", step=4, section="Lifestyle & Home", label="Hours alone on a typical day", type="number", required=False, source="Proposed", min=0, max=24),
    dict(id="alone_behaviors", step=4, section="Lifestyle & Home", label="When alone or stressed, does your dog...", type="multi",
         options=["None", "Chews/destroys things", "Howls/drools/scratches doors", "Barks a lot", "House-training accidents", "Fear or aggression"],
         required=False, source="Proposed"),
    dict(id="crate_trained", step=4, section="Lifestyle & Home", label="Crate trained", type="single", options=["Yes", "No", "Not needed"], required=False, source="Proposed"),
    dict(id="training_level", step=4, section="Lifestyle & Home", label="Training", type="single", options=["Basic obedience", "Some", "None"], required=False, source="Proposed"),
    dict(id="flea_tick", step=4, section="Preventative Care", label="Flea & Tick prevention", type="single", options=YES_NO, required=False, source="Screen"),
    dict(id="heartworm", step=4, section="Preventative Care", label="Heartworm prevention", type="single", options=YES_NO, required=False, source="Screen"),
    dict(id="hw_months_missed", step=4, section="Preventative Care", label="Months of heartworm prevention missed in the last 12", type="number",
         required=False, source="Proposed", min=0, max=12, show_if=_is("heartworm", "Yes")),
    dict(id="dental_health", step=4, section="Preventative Care", label="Dental Health", type="single",
         options=["Clean", "Minor Buildup", "Significant Buildup", "Damaged", "Healthy Gums", "Bleeding Gums", "Inflamed Gums", NA], required=False, source="Screen"),
    dict(id="coat_skin", step=4, section="Preventative Care", label="Coat & Skin", type="multi",
         options=["Good", "Dry Skin", "Excessive Shedding", "Itching / Scratching", "Redness or Irritation", "Fleas / Parasites", NA], required=False, source="Screen"),
    dict(id="ears", step=4, section="Preventative Care", label="Ears", type="multi",
         options=["Healthy / Clean", "Mild Wax Build-up", "Bad Odor", "Redness / Irritation", "Ear Discharge", "Head shaking",
                  "Head tilt or poor balance", NA], required=False, source="Screen + Clinical Review v1.2"),
    dict(id="eyes", step=4, section="Preventative Care", label="Eyes", type="multi",
         options=["Healthy / Clean", "Watery Eyes", "Redness", "Discharge", "Swelling", "Vision Concerns", "Cloudy", "Squinting",
                  "Tear staining", NA], required=False, source="Screen + Clinical Review v1.2"),
    dict(id="coat_type", step=4, section="Preventative Care", label="Coat type", type="single",
         options=["Short", "Medium", "Long or double", "Curly (poodle-type)", "Hairless"], required=False, source="Proposed"),
    dict(id="coat_brushing", step=4, section="Preventative Care", label="Coat brushing sessions per week", type="number", required=False, source="Proposed", min=0, max=21),
    dict(id="nails", step=4, section="Preventative Care", label="Nail trims", type="single", options=["Up to date", "Overdue/unsure"], required=False, source="Proposed"),
    dict(id="ear_shape", step=4, section="Preventative Care", label="Ear shape", type="single", options=["Floppy", "Upright", "Not sure"], required=False, source="Proposed"),
    dict(id="ear_checks", step=4, section="Preventative Care", label="How often do you check the ears?", type="single", options=["Weekly", "Occasionally", "Never"], required=False, source="Proposed"),
    dict(id="dental_routine", step=4, section="Preventative Care", label="Home dental care", type="multi",
         options=["Brushing", "Water additive", "Dental chews", "None"], required=False, source="Proposed"),
    dict(id="joint_plan", step=4, section="Preventative Care", label="Joint-care plan agreed with your vet (weight, exercise, supplements)?", type="single",
         options=YES_NO, required=False, source="Proposed", show_if=lambda a: a.get("_joint_risk", False)),
    dict(id="vet_name", step=4, section="Primary Vet / Clinic", label="Primary vet or clinic", type="text", required=False, source="Screen"),
    dict(id="last_vet_visit", step=4, section="Primary Vet / Clinic", label="Last wellness exam", type="single",
         options=["Within 6 months", "6-12 months ago", "1-2 years ago", "Over 2 years ago", "Never / not sure"], required=False, source="Proposed"),

]

STEP_TITLES = {1: "Step 1 of 4: Pet profile", 2: "Step 2 of 4: Anything worrying you today?", 3: "Step 3 of 4: Diet & Activity", 4: "Step 4 of 4: Health Background"}


def options(field, answers):
    f = field.get("options_fn")
    return f(answers) if f else field.get("options")


def visible(field, answers):
    f = field.get("show_if")
    return True if f is None else bool(f(answers))
