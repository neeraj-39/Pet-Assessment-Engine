"""Turn the scorecard content into HTML. Every animal uses this module; the look lives in engine/design/ (made from "Assessment Scorecard Final", 31 Dec 2026).

render(content)          the full report, for a computer screen or a PDF (engine/design/web.py)
render(content, "mobile") the phone version, with one screen for each area (engine/design/mobile.py)

content comes from a report module (engine/<animal>/report.py): pet, scores, areas (each a list of blocks), urgency, sources, data_as_of.
content["pet"]["photo"] may hold the path of the owner's photo; without one the cover shows a drawing of the animal.
The fixed copy (AI Care Summary text, reminders, footer) is kept here so every report says the same thing.
Inline text: **bold**, *italic*, [label](https://url). {{red}} and {{blue}} are old review marks in the rules; they are always removed.
"""
import html, re

TITLES = {"medical": "Medical", "nutritional": "Nutritional", "activity": "Activity", "behavioral": "Behavioral", "hygiene": "Hygiene"}
ORDER = ["medical", "nutritional", "activity", "behavioral", "hygiene"]

# U1-U5 are internal. Owners only ever see High, Medium or Low (Neeraj, 30 Dec 2026)
PRIORITY = {"U1": "High", "U2": "High", "U3": "Medium", "U4": "Low", "U5": "Low"}

APP = "**Spencera AI Care Summary & Insights**"
CTA = (f"For questions like {{examples}}, start with {APP} in the Spencera app. It reviews your {{animal}}'s history and answers, tells you how urgent it looks, "
       "and can connect you to a Spencera Remote Vet or a nearby clinic. It's a starting point, not a diagnosis.")
REMIND = ("Let Spencera remember for you. Open **Reminders** in the Spencera app, tap **+**, and add these with their repeat schedule. "
          "You'll get a nudge on your phone when each one is due, and you can tick it off when it's done.")
SIGNS_NOTE = "High: act today. Medium: book a vet visit or fix it soon. Low: a tip, or something for the next checkup."
COPYRIGHT = "© 2026 Spencera Inc. All rights reserved. Proprietary and Confidential. Not to be distributed without prior written consent of Spencera Inc."

# For each animal: what the owner may be seeing, emergency signs in the question box, emergency signs in the footer
_DOG = ("a limp, itchy skin, a change in appetite or thirst, a reaction after a vaccine", "trouble breathing, collapse, a swollen belly, a seizure or suspected poisoning", "trouble breathing, collapse, a swollen belly, suspected poisoning")
_CAT = ("vomiting or hairballs, itchy skin, a change in appetite or thirst, peeing outside the litter box", "trouble breathing or open-mouth breathing, collapse, straining to pee with little or nothing coming out, a seizure or suspected poisoning (including lilies)",
        "trouble breathing, collapse, straining to pee with little or nothing coming out, suspected poisoning")
_HORSE = ("a cough, a swollen leg, dropped feed, an itchy tail", "colic, trouble breathing, choke, a deep wound, a horse that can't get up or won't put weight on a leg", "colic, trouble breathing, choke, a deep wound, a horse that can't get up or won't put weight on a leg")
# Small exotics: (what the owner may be seeing, emergency signs)
_EXOTIC = {
    "rabbit": ("eating a little less, a runny nose, a messy bottom, scratching", "not eating, no droppings or fewer than usual, trouble breathing, a head tilt, maggots, collapse, or dragging the back legs"),
    "guinea pig": ("eating less, crusty eyes, hair loss, a sore foot", "not eating, no droppings or fewer than usual, trouble breathing, a bloated belly, not being able to pee, or collapse"),
    "bird": ("fluffed feathers, a change in droppings, plucking, less talking", "trouble breathing or tail bobbing, sitting on the cage floor, bleeding, or breathing in fumes from a nonstick pan"),
    "hamster": ("eating less, a new lump, sneezing, running less at night", "trouble breathing, collapse, a seizure, bleeding, or something pink sticking out of the bottom"),
    "ferret": ("hair loss on the tail, itching, less energy, drooling", "trouble breathing, collapse, a seizure, weak back legs, not being able to pee, or swallowing rubber or foam"),
    "gerbil": ("a sore nose, sneezing, a lump, less digging", "trouble breathing, collapse, a long seizure, or bleeding"),
    "rat": ("sneezing, red-brown stains around the eyes, a new lump, scratching", "trouble breathing, collapse, a seizure, or bleeding"),
    "mouse": ("sneezing, a lump, scratching, less activity at night", "trouble breathing, bluish feet or gums, collapse, a seizure, or bleeding"),
    "chinchilla": ("eating less, a wet chin, bald patches, watery eyes", "not eating, no droppings, overheating, trouble breathing, a swollen belly, or not being able to pee"),
    "fish": ("spots, clamped fins, less appetite, odd swimming", "gasping at the surface, several fish dying at once, spinning, or a chemical in the water"),
    "reptile": ("skipped meals, a runny nose, swollen eyes, weight loss", "struggling to breathe, going limp, a seizure, bleeding, or tissue sticking out of the vent"),
}
_PLURAL = {"fish": "fish", "mouse": "mice"}


def copy(d):
    """The fixed copy for this animal: question heading, question text, footer, and the text under the score table."""
    k = d.get("animal", "dog")
    if k in _EXOTIC:
        see, now = _EXOTIC[k]
        foot = now
        vet = f"or find a vet near you who treats {_PLURAL.get(k, k + 's')}"
        go, go_foot = ("fix the water and call a fish vet right away",) * 2 if k == "fish" else ("go straight to a vet", "go to a vet now")
    else:
        see, now, foot = {"dog": _DOG, "cat": _CAT, "horse": _HORSE}[k]
        vet = "or find an equine vet near you" if k == "horse" else "or get directions to an in-person vet"
        go, go_foot = ("call an emergency vet straight away", "call an emergency vet now") if k == "horse" else ("go straight to an emergency vet", "go to an emergency vet now")
    return {
        "animal": k,
        "ask_title": f"Have a specific health question about your {k}?",
        "ask": (f"Start with {APP} in the app. Describe what you're seeing ({see}) and it summarizes your {k}'s history and answers, explains what may matter, and tells you how soon to act. "
                f"From there you can connect with a Spencera Remote Vet, {vet}. **It's a starting point, not a diagnosis.** For emergencies such as {now}, {go}."),
        "footer": ("**A care guide based on your answers, not a diagnosis.** For a specific medical question, start with Spencera AI Care Summary & Insights in the Spencera app, "
                   f"then a Spencera Remote Vet or your own veterinarian. Spencera does not prescribe medicines or doses. If anything looks urgent ({foot}), {go_foot}."),
        "score_note": ("Score guide: 85-100 Doing well · 70-84 Good, a few to-dos · 50-69 Needs attention · under 50 Talk to your vet. The overall score is the weighted average of the areas. "
                       f"\"Healthy {k}\" is an example, not real-world data: what an ideal-weight {k} of the same {'breed' if k in ('dog', 'cat', 'horse') else 'kind'} and age with full preventive care would score on these questions. "
                       "The score is a guide, not a diagnosis."),
    }


def source_line(e):
    """One line of the Sources list, from a reference library row. Our own documents and reviewer notes are internal, so they return None and are never listed."""
    if "internal" in (e.get("tier") or "").lower():
        return None
    return f"[{e['source']}]({e['url']})" if e.get("url") else e["source"]


def inline(s):
    """The small markup used in the rules, as safe HTML."""
    s = html.escape(re.sub(r"\s*\{\{(red|blue)\}\}", "", str(s)), quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)\*(?![\w*])", r"<i>\1</i>", s)
    s = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<a href="{m[2].replace(chr(34), "%22")}" rel="noopener">{m[1]}</a>', s)
    return s.replace("&amp;middot;", "&middot;")


def render(content, view="web"):
    from .design import mobile, web
    return (mobile if view == "mobile" else web).page(content)
