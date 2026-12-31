"""Questions and small helpers shared by rabbits, guinea pigs and hamsters. The question lists come from Dr. Anil's options review (21 November 2026)
and his review of Small Mammals v1.0 (29 December 2026)."""
from .core import F, R

ALLERGIES = ["None", "Medication reaction", "Bedding or dust reaction", "Not sure"]
EYES = ["Healthy / clean", "Watery eyes", "Redness", "Discharge", "Swelling", "Vision concerns", "Tear staining", "Cloudy", "Squinting or pawing at the eye", "Not sure"]
SORE_EYES = ("Redness", "Swelling", "Vision concerns", "Cloudy", "Squinting or pawing at the eye")
RUNNY_EYES = ("Watery eyes", "Discharge", "Tear staining")
SKIN = ["Good", "Hair loss", "Flaky skin", "Itching", "Wet or dirty bottom", "A lump", "Fleas or parasites"]
TEETH = ["Normal", "Drooling or wet chin", "Eating slowly or dropping food", "Not sure"]
DROPPINGS = ["Normal", "Fewer or smaller", "None in 12 hours"]
APPETITE = ["Normal", "Eating less", "Eating more", "Picky: drops or refuses hard food"]
NOT_REAL = ("None", "Not sure", "None of these", "No other animals", "Good", "Healthy / clean", "Normal")


def real(a, k):
    """The answers that say something: without None, Not sure and the healthy options."""
    return [x for x in (a.get(k) or []) if x not in NOT_REAL]


MEDICINE_ASK = ("name, amount and reason for use", "name, amount and reason for use")


def history(H, conditions, surgeries, only_female=(), only_male=(), ask=MEDICINE_ASK):
    """Active and past conditions, surgeries, allergies, medicines and notes. only_female, only_male: options the other sex is never offered. ask: what to type for each medicine and supplement."""
    fit = lambda opts: (lambda a: [x for x in opts if not (x in only_female and a.get("sex") == "Male") and not (x in only_male and a.get("sex") == "Female")])
    return [
        F("conditions", 4, H, "Active conditions now (pick all that apply)", "multi", conditions, options_fn=fit(conditions), allow_other=True),
        F("past_conditions", 4, H, "Past conditions that are now resolved (pick all that apply)", "multi", conditions, options_fn=fit(conditions), allow_other=True),
        F("surgeries", 4, H, "Past injuries or surgeries (pick all that apply)", "multi", surgeries, options_fn=fit(surgeries), allow_other=True),
        F("allergies", 4, H, "Allergies or bad reactions (pick all that apply)", "multi", ALLERGIES, allow_other=True),
        F("allergy_confirmed", 4, H, "Did a vet confirm the allergy?", "single", ["Yes", "Some of them", "No, only suspected"], show_if=lambda a: bool(real(a, "allergies"))),
        F("medications", 4, H, f"Medicines now. For each one: {ask[0]}. Put a comma between medicines", "textlist"),
        F("supplements", 4, H, f"Supplements. For each one: {ask[1]}. Put a comma between supplements", "textlist"),
        F("condition_notes", 4, H, "Anything else in the past we should know?", "text"),
    ]


def home(H, animal):
    """Other animals, wildlife and people at home."""
    return [
        F("other_pets", 4, H, "Other animals at home (pick all that apply)", "multi", ["No other animals", "Dogs", "Cats", "Birds", "Small mammals", "Reptiles or amphibians", "Farm animals"]),
        F("pet_contact", 4, H, f"Do they share space with your {animal}?", "single", ["Direct contact", "Kept apart"], show_if=lambda a: bool(real(a, "other_pets"))),
        F("wildlife", 4, H, "Contact with wildlife (wild rodents or rabbits, birds, insects), indoors or in an outdoor pen", "single", ["Often", "Sometimes", "Rarely or never"]),
        F("household", 4, H, "Anyone at home who needs extra care around animals? (pick all that apply)", "multi", ["None of these", "Children under 5", "Adults over 65", "Someone pregnant", "Someone with a weakened immune system"]),
    ]


def told_history(a, _list):
    return [("Active conditions", _list(a.get("conditions"))), ("Past conditions, resolved", _list(a.get("past_conditions"))), ("Past injuries or surgeries", _list(a.get("surgeries"))), ("Allergies", _list(a.get("allergies"))), ("Allergy confirmed by a vet", a.get("allergy_confirmed")), ("Medicines", _list(a.get("medications"))), ("Supplements", _list(a.get("supplements")))]


def told_home(a, _list):
    return [("Other animals", _list(real(a, "other_pets"))), ("They share space", a.get("pet_contact")), ("Contact with wildlife", a.get("wildlife")), ("People who need extra care", _list(real(a, "household")))]


def ever(c, condition):
    """True when a condition that can come back is active or in the past."""
    return condition in c.conds or condition in real(c.a, "past_conditions")


def picture_guide(folder, name):
    """Extra keys for the body condition question: the help text, and the picture the app shows next to it (a path from the repo folder, never shown to owners)."""
    return dict(help="Compare with the picture guide. Look from above and from the side, then feel with your hands.", picture=f"engine/{folder}/data/{name}-bcs-picture-guide.png")


def on_file(c):
    """The text of the "Conditions and medicines on file" card, or None."""
    out, a = [], c.a
    cond, su, al = [x for x in c.conds if x != "Not sure"], real(a, "surgeries"), real(a, "allergies")
    if cond:
        out.append(f"Active conditions on file: {', '.join(cond)}. **Your vet's plan comes first**; the advice here is general.")
    if real(a, "past_conditions"):
        out.append(f"Past conditions, now resolved: {', '.join(real(a, 'past_conditions'))}. Mention them at every visit, in case one comes back.")
    if su:
        out.append(f"Past injuries or surgeries on file: {', '.join(su)}.")
    if al:
        out.append(f"Allergies or bad reactions on file: {', '.join(al)}. " + ("Mention them at every visit." if a.get("allergy_confirmed") == "Yes" else "Ask your vet to confirm them, and mention them at every visit."))
    m = (a.get("medications") or []) + (a.get("supplements") or [])
    if m:
        out.append(f"Medicines and supplements on file: {', '.join(m)}. Spencera does not change medicines or doses.")
    return out or None


def family(c, rodent):
    """CDC advice for homes with small mammals. rodent: adds the advice about LCMV in pregnancy."""
    who = real(c.a, "household")
    out = [f"**You told us someone at home needs extra care around animals.** Let a healthy adult clean {c.name}'s cage.{R}"] if who else []
    out.append("Healthy-looking small pets can carry germs such as Salmonella and ringworm. **Wash your hands** with soap after touching your pet, the cage, the food or the bedding, and help young children do the same.")
    if rodent:
        out.append("**If anyone at home is pregnant**, someone else should handle the pet and clean the cage. Rodents can carry a virus (LCMV) that can harm an unborn baby.")
    out.append("Don't wash cages or bowls in the kitchen. Wash any bite with warm, soapy water right away, and see a doctor if it is deep, or gets red or swollen.")
    return out


def shared_space(c):
    """A line for the safe-home table when other animals can reach the pet."""
    if c.a.get("pet_contact") == "Direct contact":
        return [f"{c.name} shares space with other animals at home. Keep them apart, or watch every second."]
    return []
