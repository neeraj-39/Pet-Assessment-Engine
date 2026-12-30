"""Urgency verdict for the dog assessment, from the Spencera Pet Health Assessment Clinical Review v1.2
(sections 3, 4.2, 6.1 and 6.2, plus open questions Q05, Q06, Q09 and Q25).

Every finding has one of five bands. The verdict is the most urgent band found.
Any U1 finding aborts the assessment: the report shows only the emergency message.
Dr. Anil reviewed this list in the Dog v2.1 document (22 Dec 2026) and added the typed emergency words, the wider parvo rule and the
pyometra wording. The heat, pregnancy, birth and nursing signs and their bands are his ("Dog heat, pregnancy and nursing care", 23 Dec 2026).
Signs marked "Merck" come from the Merck Veterinary Manual table "When to See a Veterinarian" and still need his confirmation.
"""
import re


BANDS = {
    "U1": "Go to a vet now",
    "U2": "See a vet today (in-person or tele-advisory)",
    "U3": "Book a vet visit soon",
    "U4": "Mention at the next checkup",
    "U5": "Tip",
}
BAND_MEANING = {
    "U1": "Emergency: possible threat to life.",
    "U2": "Urgent: needs a veterinarian the same day, in person or by tele-advisory.",
    "U3": "Needs a vet examination soon, within about 1-2 weeks.",
    "U4": "Routine: raise it at the next scheduled visit.",
    "U5": "Home-care advice; no visit needed for this alone.",
}
# Internal status only: the owner never sees the word "aborted" (Dr. Anil, review meeting 19 Dec 2026).
ABORT_TITLE = "Assessment aborted"
ABORT_STATUS = "assessment_aborted_emergency"
# Owner-facing wording. DRAFT pending legal review. No "if this is the case": it gives the owner a reason to wait.
EMERGENCY_HEADLINE = "{name} needs an emergency vet now"
EMERGENCY_MESSAGE = "Based on your answers, this may be life-threatening. Go to the nearest emergency vet now. Don't wait to see if it improves."
ON_THE_WAY = [
    "Call the emergency clinic on the way if you can, so they're ready for {name}.",
    "Keep {name} calm and handle {him} gently.",
    "Don't give any food, water or medicine unless a vet tells you to.",
    "If {name} ate something harmful, take the packaging (or a photo of it) with you.",
]
RESUME_NOTE = "When {name} is stable, you can come back and start the health check again."
# Extra tips for specific emergencies, taken from the Clinical Review v1.2 guidance for that sign
EXTRA_TIPS = {}   # tips by sign were removed on 23 Dec 2026 (Neeraj): only the general tips above are shown

# ---- Emergency words in free text (screen 2 "anything else" box, and the Notes box) ----
# Deterministic keyword matching for now; an AI reader can replace this later. When in doubt it aborts.
_NEGATORS = ("no", "not", "never", "without", "isn't", "wasn't", "hasn't", "didn't", "doesn't", "nor")
TEXT_SIGNS = [  # (concern it maps to, phrases); a phrase in [brackets] is checked for a negation just before it
    ("Breathing fast, hard or noisy", ["not breathing", "can't breathe", "cant breathe", "cannot breathe", "unable to breathe", "struggling to breathe",
                                       "trouble breathing", "difficulty breathing", "hard to breathe", "gasping", "[choking]", "blue gums", "turning blue",
                                       "[labored breathing]", "[suffocating]", "[belly pumping]", "neck stretched out to breathe", "[open mouth breathing]",
                                       "[blue tongue]", "[purple gums]", "[purple tongue]"]),
    ("Collapsed or can't stand", ["[collapsed]", "[collapse]", "[unconscious]", "[unresponsive]", "can't stand", "cannot stand", "can't get up", "not moving",
                                  "[passed out]", "[fainted]", "[fainting]", "suddenly fell over", "dropped to the ground", "lost consciousness", "won't wake up",
                                  "cannot wake up", "not responding", "unable to walk", "unable to support body weight", "suddenly unable to move",
                                  "can't bear weight", "suddenly paralyzed", "lying motionless"]),
    ("Seizure", ["[seizure]", "[seizures]", "[seizing]", "[convulsion]", "[convulsions]", "[fitting]", "paddling legs", "pedaling legs",
                 "[uncontrolled movements]", "[drooling heavily]", "eyes rolled back", "not responding to his name", "not responding to her name"]),
    ("Ate something harmful", ["[poison]", "[poisoned]", "[poisoning]", "[antifreeze]", "rat bait", "rat poison", "[xylitol]", "[toxin]", "[toxic substance]",
                               "[toxic ingestion]", "[toxic plant]", "something toxic", "swallowed chemicals", "drank chemicals", "[pesticide]", "[insecticide]",
                               "[rodenticide]", "[weed killer]", "[slug bait]", "[snail bait]", "[mouse bait]", "[mouse poison]", "[bleach]", "[cleaning fluid]",
                               "[drain cleaner]", "[battery]", "medication overdose", "[paracetamol]", "[acetaminophen]",
                               "[ibuprofen]", "aspirin overdose", "[nicotine]", "[vape liquid]", "[cannabis]", "[marijuana]", "[thc]", "[chocolate]", "[grapes]",
                               "[raisins]", "[lilies]", "[lily pollen]", "[lily vase water]", "[sago palm]", "[oleander]", "[toxic mushrooms]", "[permethrin]",
                               "[sugar-free gum]", "[sugar free gum]", "[sugar-free candy]", "[sugar free candy]", "essential oil poisoning"]),
    ("Not peeing at all", ["not peeing", "can't pee", "cannot pee", "can't urinate", "unable to urinate", "no urine", "not urinating", "unable to pee",
                           "cannot urinate", "stopped peeing", "stopped urinating", "hasn't peed", "hasn't urinated", "no pee coming out", "unable to pass urine",
                           "cannot pass urine", "trying to pee but nothing comes out", "straining to urinate without passing urine",
                           "squatting without peeing", "attempts to urinate with no output", "passing only a few drops", "only drops of urine"]),
    ("Overheated: panting, limp or stretched out", ["[heatstroke]", "heat stroke", "[overheated]", "[heat exhaustion]", "[heat stress]", "suffering from heat",
                                                    "extremely hot to touch", "after heat exposure", "panting uncontrollably in the heat", "unable to cool down",
                                                    "collapsed in the heat", "trapped in a hot car", "left inside a hot car", "exposed to extreme heat"]),
    ("Hit by a car, fell, or attacked by an animal", ["hit by a car", "hit by car", "car accident", "fell from", "attacked by"]),
    ("Swollen or tight belly", ["[bloat]", "[bloated]", "swollen belly", "swollen stomach", "tight belly", "hard belly", "belly suddenly got bigger",
                                "stomach suddenly expanded", "rapidly swelling belly", "balloon-like belly", "balloon like belly", "stomach twisted", "[twisted stomach]",
                                "[gastric torsion]", "[gastric dilatation]", "[gdv]", "trying to vomit but nothing comes out"]),
    ("Retching with a swollen belly", ["[retching]", "trying to vomit"]),
    ("Eye bulging out", ["eye bulging", "eye popped", "eye is out", "eye came out", "eye popping out", "eyeball sticking out", "eyeball hanging out",
                         "eye out of its socket", "eyeball displaced", "dislocated eyeball", "eye protruding", "eye pushed out", "eyeball exposed",
                         "eye suddenly protruding", "trapped behind the eyeball", "unable to close eyelids over the eye"]),
]
# Words that look like a poison but describe the dog: "my chocolate Lab", "chocolate coat"
_NOT_POISON = {"chocolate": ("lab", "labs", "labrador", "labradors", "brown", "coat", "color", "colour", "colored", "coloured", "point", "dog", "poodle", "spaniel", "dachshund", "merle")}
_ATE = ("ate", "eaten", "swallowed", "chewed", "got into", "licked")
_TOXINS = ("chocolate", "grapes", "raisins", "xylitol", "antifreeze", "rat poison", "ibuprofen", "paracetamol", "acetaminophen",
           "tylenol", "advil", "onions", "macadamia", "cannabis", "weed",
           # added by Dr. Anil, 22 Dec 2026
           "cocoa powder", "sugar-free gum", "sugar free gum", "sugar-free candy", "sugar free candy", "mouse poison", "rodenticide", "slug bait", "snail bait",
           "pesticide", "insecticide", "bleach", "cleaning product", "naproxen", "nicotine", "cigarette", "vape liquid", "marijuana",
           "thc", "caffeine", "coffee grounds", "alcohol", "raw yeast dough", "lilies", "lily pollen", "lily vase water", "sago palm", "oleander", "toxic mushroom",
           "battery", "batteries", "magnet", "sharp object", "needle", "fishhook", "string", "thread", "dental floss", "coolant")


# Words that can be an accident or normal treatment (decided 24 Dec 2026). Instead of stopping straight away, the app asks MED_QUESTION.
# Named human painkillers (ibuprofen, acetaminophen, naproxen...) and poisons still stop on their own.
_MED_ALONE = ("painkiller", "painkillers", "pain killer", "pain killers", "human medication", "human medications", "human medicine", "human medicines")
_MED_AFTER_ATE = _MED_ALONE + ("pill", "pills", "tablet", "tablets", "medicine", "medicines", "medication", "medications", "meds", "capsule", "capsules")
_ACCIDENT = ("got into", "chewed", "accident", "accidentally", "accidently", "by mistake")   # with a medicine word: stop without asking
_OVERDOSE = ("overdose", "overdosed", "overdosing", "over dose", "double dose", "double dosed", "extra dose", "wrong dose", "wrong medicine", "wrong medication", "twice the dose")
_TOO_MUCH = ("too much", "too many")
_PRESCRIBED = ("prescribed", "prescription", "vet gave", "vet put", "vet started", "from the vet", "from our vet", "from my vet", "from his vet", "from her vet", "by the vet", "by our vet", "by my vet")
_GAVE = ("gave", "give", "giving")
_PERSON = ("my", "our", "wife's", "husband's", "mom's", "mother's", "dad's", "father's", "son's", "daughter's", "partner's", "someone's")   # "ate my pills"
_FOR_A_PERSON = ("i was prescribed", "i am prescribed", "i'm prescribed", "i have prescribed", "prescribed to me", "prescribed for me", "my prescription", "my prescribed")
_MISSING = ("missing", "gone", "empty", "found")
MED_QUESTION = "You mentioned a medicine. Did your pet eat it by accident, or did your vet prescribe it?"
MED_OK = "Our vet prescribed it"
MED_OPTIONS = ["Ate it by accident", MED_OK, "Not sure"]
MED_FIELDS = {"concerns_other": "med_check", "condition_notes": "med_check_notes"}


def _norm(t):
    return " " + " ".join((t or "").lower().replace("\u2019", "'").replace(",", " ").replace(".", " ").replace("!", " ").split()) + " "


# "Not eating and collapsed": the "not" belongs to "eating", so it must not hide "collapsed" (25 Dec 2026)
_ENDS_NEGATION = ("and", "but", "then", "now", "also", "plus", "eating", "drinking", "moving", "walking", "playing", "well", "himself", "herself", "itself")


def negated(before):
    """True when a no / not among the words just before a sign belongs to that sign."""
    at = [i for i, w in enumerate(before) if w in _NEGATORS]
    return bool(at) and not any(w in _ENDS_NEGATION for w in before[at[-1] + 1:])


def text_emergencies(text):
    """Emergency concerns found in a free-text answer: [(concern, phrase found)]."""
    t = _norm(text)
    found = []
    for concern, phrases in TEXT_SIGNS:
        for ph in phrases:
            check_neg = ph.startswith("[")
            word = ph.strip("[]")
            i = t.find(" " + word + " ")
            if i < 0:
                continue
            before, after = t[:i].split()[-3:], t[i + len(word) + 1:].split()[:1]
            if check_neg and negated(before):
                continue
            if after and after[0] in _NOT_POISON.get(word, ()):
                continue
            found.append((concern, word))
            break
    if not any(c == "Ate something harmful" for c, _ in found):
        ate = next((w for w in _ATE if " " + w + " " in t), None)
        tox = next((w for w in _TOXINS if " " + w + " " in t or " " + w + "s " in t), None)
        if ate and tox:
            found.append(("Ate something harmful", f"{ate} ... {tox}"))
    return found


# Reading a medicine word in context needs word positions: where clauses start, and which sign a "not" belongs to
_BREAK = re.compile(r"[.,;:!?()/\"\n]+| [-\u2013\u2014]+ ")
_NEW_THOUGHT = ("but", "then", "now", "because")   # what comes before these words says nothing about what comes after
# "not eating", "not himself", "no appetite", "not sure": the "not" is used up by that word and says nothing about the next sign
_USED_UP = ("moving", "move", "responding", "walking", "walk", "standing", "playing", "play", "peeing", "pee", "pooping", "poop", "sleeping", "feeling", "acting", "breathing",
            "himself", "herself", "itself", "well", "better", "good", "normal", "right", "able", "interested", "keeping", "sure",
            "appetite", "energy", "interest", "food", "water", "urine", "movement", "response", "strength")
_EATS = ("eating", "eat", "eats", "ate", "eaten", "drinking", "drink", "drank")
_STATES = ("collapsed", "unconscious", "unresponsive", "poisoned", "passed out", "fainted", "bloated", "overheated", "seizing", "fitting", "suffocating")


def _words(text):
    """(words, positions where a new clause starts). Commas, full stops, question marks, brackets and dashes start a new clause."""
    words, starts = [], set()
    for part in _BREAK.split((text or "").lower().replace("\u2019", "'")):
        if words and part.split():
            starts.add(len(words))
        words += part.split()
    return words, starts


def _negated(words, starts, k, word="", eaten=False):
    """True when a "no" or "not" just before position k really belongs to the sign there. When in doubt it is False, so the app stops."""
    joined = False   # a comma or "and" lies between the "not" and the sign
    for j in range(k - 1, max(-1, k - 4), -1):
        joined = joined or j + 1 in starts
        w = words[j]
        if w in _NEW_THOUGHT:
            return False
        if w == "and":
            joined = True
        elif w in _NEGATORS:
            if j + 1 in starts or any(x in _USED_UP or (x in _EATS and not eaten) for x in words[j + 1:k]):
                return False
            return not joined or (w in ("no", "without") and word not in _STATES)   # "no vomiting, seizures": the list carries on
    return False


def _places(words, phrase):
    p = phrase.split()
    return [i for i in range(len(words) - len(p) + 1) if words[i:i + len(p)] == p]


def _med_at(words):
    """Positions of any medicine word."""
    return sorted({i for w in _MED_AFTER_ATE for i in _places(words, w)})


def med_context(text):
    """How a medicine is mentioned in free text (Dr. Anil, Clinical Review Dog v2.2, 28 Dec 2026: judge the context, not the word).
    Returns (kind, word): "stop" = accident, overdose or human medicine given; "ok" = prescribed treatment, carry on; "ask" = unclear, ask MED_QUESTION; (None, None) = nothing."""
    words, starts = _words(text)
    has = lambda phrases: any(_places(words, p) for p in phrases)
    for w in _OVERDOSE:
        if any(not _negated(words, starts, i, w, eaten=True) for i in _places(words, w)):
            return "stop", w
    meds = _med_at(words)
    for w in _TOO_MUCH:   # "too much of his medicine", but not "sleeps too much since his medicine"
        for i in _places(words, w):
            k = i + len(w.split())
            near = k + (4 if words[k:k + 1] == ["of"] else 0)
            if any(k <= m <= near and not any(k <= s <= m for s in starts) for m in meds):
                return "stop", w
    alone = [(i, w) for w in _MED_ALONE for i in _places(words, w) if not _negated(words, starts, i, w, eaten=True)]
    ate = has(_ATE)
    if not alone and not (meds and (ate or has(_ACCIDENT))):
        return None, None
    word = alone[0][1] if alone else next(w for w in _MED_AFTER_ATE if _places(words, w))
    prescribed = any(not _negated(words, starts, i, w, eaten=True) for w in _PRESCRIBED for i in _places(words, w))
    for_person = has(_FOR_A_PERSON) or any(w in _PERSON and words[i + 1:i + 2] not in (["dog's"], ["pup's"], ["puppy's"], ["pet's"], ["vet"], ["vet's"])
                                           and any(i < m <= i + 3 for m in meds) for i, w in enumerate(words))
    if has(_ACCIDENT) or (ate and for_person) or (not prescribed and ((ate and alone) or ("human" in word and has(_GAVE)))):
        return "stop", word
    if prescribed and not ate and not for_person and not has(_MISSING):
        return "ok", word
    return "ask", word


def med_word(text):
    """The medicine word in a free-text answer that is not plainly prescribed treatment, or None."""
    kind, word = med_context(text)
    return word if kind in ("stop", "ask") else None


def med_pending(a, field):
    """True when this box mentions a medicine, the words do not say how, and the owner has not answered MED_QUESTION yet."""
    return med_context(a.get(field))[0] == "ask" and not a.get(MED_FIELDS[field])


TEXT_FIELDS = (("concerns_other", "Anything else worrying you"), ("condition_notes", "Notes"))


def text_hits(a):
    """[(concern, phrase found, what the owner typed)] across the free-text boxes."""
    out = []
    for k, label in TEXT_FIELDS:
        txt = " ".join((a.get(k) or "").split())
        hits = text_emergencies(txt)
        kind, word = med_context(txt)
        if (kind == "stop" or (kind == "ask" and a.get(MED_FIELDS[k]) != MED_OK)) and not any(c == "Ate something harmful" for c, _ in hits):
            hits.append(("Ate something harmful", word))   # an accident, "not sure" or no answer: treat it as an emergency
        out += [(c, w, txt if len(txt) <= 120 else txt[:117] + "...") for c, w in hits]
    return out

# ---- "Anything worrying you today?" (dog list; section 4.2). Emergency signs first. ----
# Extra emergency signs from the Merck table (each one stops the assessment, like the others here)
MERCK_U1 = ["Pale, blue or white gums or tongue", "Choking", "Heavy bleeding that won't stop", "Broken bone", "Burn or frostbite", "Severe or constant pain",
            "Rectum sticking out"]
MERCK_U2 = ["Nosebleed with no clear cause", "Sudden change in behavior", "Swollen joint"]
TINY_PUPPY = "Weak, trembling or collapsed (toy or very small puppy)"
# Heat, pregnancy, birth and nursing (Dr. Anil's three "when to see the vet" tables): sign -> (band, states it is offered in)
_ALL = ("heat", "pregnant", "nursing")
REPRO_SIGNS = {
    "Heavy bleeding from the vulva, or severe weakness": ("U1", _ALL),
    "Strong contractions for 20-30 minutes without a puppy": ("U1", ("pregnant", "nursing")),
    "More than 2 hours between puppies when more are expected": ("U1", ("pregnant", "nursing")),
    "Green or black-green discharge before the first puppy": ("U1", ("pregnant",)),
    "Puppy stuck in the birth canal": ("U1", ("pregnant", "nursing")),
    "Heavy panting with restlessness, trembling, stiffness or seizures": ("U1", ("nursing",)),
    "Puppies very weak, cold, unresponsive or unable to nurse": ("U1", ("nursing",)),
    "Past the due date your vet gave": ("U2", ("pregnant",)),
    "Hot, hard, red, swollen or painful teats": ("U2", ("heat", "nursing")),
    "Fever": ("U2", ("heat", "nursing")),
    "Little or no milk": ("U2", ("nursing",)),
    "Mother rejecting or ignoring the puppies": ("U2", ("nursing",)),
    "Puppies crying all the time or not gaining weight": ("U2", ("nursing",)),
    "Heat signs lasting longer than 4 weeks": ("U3", ("heat",)),
}
REPRO_U1 = [k for k, v in REPRO_SIGNS.items() if v[0] == "U1"]
DISCHARGE = "Discharge from the vulva: bloody, pus-like or foul-smelling (not normal heat spotting)"
EMERGENCY_CONCERNS = [
    "Breathing fast, hard or noisy", "Collapsed or can't stand", "Seizure", "Ate something harmful", "Not peeing at all",
    "Overheated: panting, limp or stretched out", "Hit by a car, fell, or attacked by an animal", "Swollen or tight belly",
    "Retching with a swollen belly", "Eye bulging out",
] + MERCK_U1 + [TINY_PUPPY] + REPRO_U1
OTHER_CONCERNS = [
    "Straining to pee", "Weak or wobbly", "Wound or bleeding", "Red or squinting eye", "Black, tarry or bloody poop",
    "Hasn't eaten anything in 24 hours", "Vomiting again and again, or for over 24 hours", DISCHARGE] + [k for k in REPRO_SIGNS if k not in REPRO_U1] + MERCK_U2 + [
    "Not eating", "Vomiting", "Diarrhea", "Coughing", "Sneezing or runny nose", "Limping", "Low energy", "Losing weight",
    "Drinking more", "Peeing more", "Blood in pee", "A lump", "Straining to poop", "Itching or hair loss",
]
CONCERNS = EMERGENCY_CONCERNS + OTHER_CONCERNS
FEMALE_ONLY = (DISCHARGE,)

# Answers files from the earlier "safety check" question still work: old sign -> new concern(s)
OLD_SIGNS = {
    "Trouble breathing": ["Breathing fast, hard or noisy"],
    "Collapse or seizure": ["Collapsed or can't stand", "Seizure"],
    "Swollen or hard belly, or retching without vomiting": ["Retching with a swollen belly"],
    "Suspected poisoning": ["Ate something harmful"],
    "Not eating for more than 24 hours": ["Hasn't eaten anything in 24 hours"],
    "Repeated vomiting or diarrhea": ["Vomiting again and again, or for over 24 hours", "Diarrhea"],
    "Blood in urine, stool or vomit": ["Blood in pee", "Black, tarry or bloody poop"],
    "Straining to urinate with little or no urine": ["Not peeing at all"],
    "Sudden lameness or cannot stand": ["Collapsed or can't stand"],
    "Eye injury or sudden vision change": ["Red or squinting eye"],
}
RENAMED = {"Discharge from the vulva": DISCHARGE}   # answers saved before 23 Dec 2026


def _tiny_puppy(a):
    from . import mapping
    p = mapping.profile(a)
    return bool(p.get("tiny")) and p.get("life_stage") == "Puppy"


def concerns_for(a):
    """The list offered to this dog: female, heat, pregnancy, nursing and tiny-puppy signs appear only where they apply."""
    from . import mapping
    states, tiny = mapping.repro_states(a), _tiny_puppy(a)
    return [x for x in CONCERNS if (x not in FEMALE_ONLY or a.get("sex") == "Female") and (x != TINY_PUPPY or tiny)
            and (x not in REPRO_SIGNS or any(st in REPRO_SIGNS[x][1] for st in states))]


def concerns(a):
    sel = [RENAMED.get(x, x) for x in a.get("concerns") or []]
    for old in a.get("urgent_signs") or []:
        sel += OLD_SIGNS.get(old, [])
    sel += [c for c, _, _ in text_hits(a)]
    return [x for x in dict.fromkeys(sel) if x != "None"]


def emergency_selected(a):
    return [x for x in concerns(a) if x in EMERGENCY_CONCERNS]


def _has(lst, *v):
    return any(x in (lst or []) for x in v)


def _diets(a):
    d = a.get("diet_type")
    return d if isinstance(d, list) else ([d] if d else [])


# ---- Findings: (id, band, sign, test(a, p) -> list of matched answers or True, guidance) ----
def findings(a, p):
    sel = concerns(a)
    age = p.get("age_months", 36)
    young = age < 12
    from . import mapping
    states = mapping.repro_states(a)
    preg = states[:1] in (["pregnant"], ["nursing"])
    b, bsrc = mapping.bcs(a)
    puppy, senior = p.get("life_stage") == "Puppy", p.get("life_stage") == "Senior"
    female_intact = a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered"
    out = []

    def add(id, band, sign, guidance, matched=None):
        out.append({"id": id, "band": band, "label": BANDS[band], "sign": sign, "guidance": guidance,
                    "matched": matched or []})

    typed = {c: f'You wrote: "{txt}"' for c, w, txt in text_hits(a)}

    def pick(*names):
        return [typed.get(x, x) for x in names if x in sel]

    # --- Concerns today: emergencies (U1) ---
    m = pick("Breathing fast, hard or noisy", "Collapsed or can't stand", "Seizure", "Ate something harmful")
    if m: add("concern_u1", "U1", "Emergency sign", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can.", m)
    if pick("Not peeing at all"):
        add("no_urine", "U1", "Not peeing at all", "Go to a vet now: a pet that can't pee at all can become dangerously ill within hours.", pick("Not peeing at all"))
    if pick("Overheated: panting, limp or stretched out"):
        add("overheated", "U1", "Overheated", "Go to a vet now. On the way, keep your pet somewhere cool and shaded, out of the sun.", pick("Overheated: panting, limp or stretched out"))
    if pick("Hit by a car, fell, or attacked by an animal"):
        add("injured", "U1", "Hit, fell or attacked", "Go to a vet now, even if your pet seems fine: injuries can be worse than they look.", pick("Hit by a car, fell, or attacked by an animal"))
    if pick("Swollen or tight belly"):
        add("swollen_belly", "U1", "Swollen or tight belly", "Go to a vet now: a swollen or tight belly can be life-threatening.", pick("Swollen or tight belly"))
    if pick("Retching with a swollen belly"):
        add("concern_bloat", "U1", "Retching, swollen belly", "Go to a vet now: this can be life-threatening in dogs.", pick("Retching with a swollen belly"))
    if pick("Eye bulging out"):
        add("eye_bulging_u1", "U1", "Eye bulging out", "Go to a vet now and keep the eye moist. Don't try to push it back.", pick("Eye bulging out"))
    # Q05: black or bloody poop with weakness, and parvo risk in a puppy without current DAPP
    if pick("Black, tarry or bloody poop") and pick("Weak or wobbly"):
        add("black_poop_weak", "U1", "Bloody poop with weakness", "Go to a vet now: blood in the poop with weakness can mean serious blood loss.", pick("Black, tarry or bloody poop", "Weak or wobbly"))
    # Parvo risk. The first test is the original rule; the other two were added by Dr. Anil (22 Dec 2026).
    vomit, diarrhea = pick("Vomiting", "Vomiting again and again, or for over 24 hours"), pick("Diarrhea")
    listless = pick("Low energy", "Weak or wobbly", "Not eating", "Hasn't eaten anything in 24 hours")
    unprotected = a.get("vac_dapp") != "Up to date" or a.get("vaccine_records") in ("Unknown", "Never vaccinated")
    if (vomit or diarrhea) and ((young and a.get("vac_dapp") != "Up to date") or ((young or unprotected) and listless) or (age < 6 and vomit and diarrhea)):
        who = "puppy" if young else "dog"
        add("parvo_risk", "U1", f"{'Puppy' if young else 'Dog that may not be vaccinated'} with vomiting or diarrhea",
            f"Go to a vet now and call ahead: this could be parvovirus, which can be fatal within days. Keep the {who} away from other dogs.", vomit + diarrhea + listless)
    if pick(TINY_PUPPY) or (_tiny_puppy(a) and pick("Weak or wobbly")):
        add("tiny_puppy_u1", "U1", "Weak or trembling tiny puppy", "Go to a vet now: toy and very small puppies can run dangerously low on blood sugar.", pick(TINY_PUPPY, "Weak or wobbly"))
    m = pick(*MERCK_U1)
    if m: add("merck_u1", "U1", "Emergency sign", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can.", m)
    m = pick(*REPRO_U1)
    if m: add("repro_u1", "U1", "Emergency during heat, birth or nursing", "Go to a vet now, or an emergency clinic. Call ahead on the way if you can.", m)
    # Possible pyometra in an unspayed female
    if pick(DISCHARGE) and female_intact:
        severe = pick("Low energy", "Vomiting", "Vomiting again and again, or for over 24 hours", "Swollen or tight belly")
        if severe:
            add("pyometra_u1", "U1", "Discharge from the vulva with illness", "Go to a vet now: in an unspayed female this can be a womb infection that becomes life-threatening.",
                pick(DISCHARGE) + severe)
        else:
            add("pyometra_u2", "U2", "Discharge from the vulva", "See a vet today (in-person or tele-advisory): in an unspayed female this can be the start of a womb infection.", pick(DISCHARGE))
    elif pick(DISCHARGE):
        add("vulva_discharge", "U3", "Discharge from the vulva", "Book a vet visit soon.", pick(DISCHARGE))

    # --- Concerns today: same day (U2) ---
    m = pick("Weak or wobbly", "Wound or bleeding", "Red or squinting eye")
    if m: add("concern_u2", "U2", "Weak, wounded or sore eye", "See a vet today (in-person or tele-advisory).", m)
    if pick("Black, tarry or bloody poop") and not pick("Weak or wobbly"):
        add("black_poop_dog", "U2", "Black or bloody poop", "See a vet today (in-person or tele-advisory). Go now if your dog is weak or has pale gums.", ["Black, tarry or bloody poop"])
    if pick("Straining to pee"):
        add("concern_urine_u2", "U2", "Straining to pee", "See a vet today (in-person or tele-advisory). If no pee comes out at all, go to a vet now.", ["Straining to pee"])
    if pick("Hasn't eaten anything in 24 hours"):
        add("not_eating_24h", "U2", "Nothing eaten for 24 hours", "See a vet today (in-person or tele-advisory).", ["Hasn't eaten anything in 24 hours"])
    if pick("Vomiting again and again, or for over 24 hours"):
        add("vomiting_repeated", "U2", "Repeated vomiting", "See a vet today (in-person or tele-advisory). Go now if there is blood in it or your dog is weak.", ["Vomiting again and again, or for over 24 hours"])

    m = pick(*[k for k, v in REPRO_SIGNS.items() if v[0] == "U2"])
    if states:   # signs that are U3 for other dogs but same-day during heat, pregnancy or nursing (Dr. Anil)
        m += pick("Not eating") + (pick("Vomiting", "Drinking more") if "heat" in states else [])
    if m: add("repro_u2", "U2", {"pregnant": "Sign to check while pregnant", "nursing": "Sign to check while nursing"}.get((states or ["heat"])[0], "Sign to check during heat"), "See a vet today (in-person or tele-advisory).", m)
    m = pick(*MERCK_U2)
    if m: add("merck_u2", "U2", "Needs a same-day check", "See a vet today (in-person or tele-advisory).", m)

    # --- Concerns today: soon (U3) and checkup (U4) ---
    if pick("Heat signs lasting longer than 4 weeks"):
        add("long_heat", "U3", "Heat lasting longer than 4 weeks", "Book a vet visit.", pick("Heat signs lasting longer than 4 weeks"))
    # After heat: Dr. Anil's "during or after heat" table puts vomiting, a lot of thirst and a reduced appetite at same day. Pyometra often develops in the
    # two months after heat, sometimes with no discharge. The question was added on 23 Dec 2026.
    after = a.get("recent_heat") == "Yes" and not states and a.get("sex") == "Female" and a.get("spay_neuter") != "Spayed / Neutered"
    m = (pick("Vomiting", "Drinking more", "Not eating") + (["Appetite: decreased"] if a.get("appetite") == "Decreased" else [])) if after else []
    if m: add("after_heat_u2", "U2", "Sign to check after heat", "See a vet today (in-person or tele-advisory): a womb infection (pyometra) often shows in the two months after heat, sometimes with no discharge. Go now if she is weak, or has a swollen belly or discharge.", m)
    if pick("Not eating") and not states and not after:
        add("concern_not_eating_dog", "U3", "Not eating", "Book a vet visit soon. See a vet today (in-person or tele-advisory) if anything else changes.", ["Not eating"])
    in_heat = "heat" in states
    m = pick(*([] if in_heat or after else ["Vomiting", "Drinking more"]), "Diarrhea", "Coughing", "Sneezing or runny nose", "Limping", "Low energy", "Losing weight",
             "Peeing more", "Blood in pee", "A lump", "Straining to poop")
    if m: add("concern_u3", "U3", "A health worry", "Book a vet visit soon. See a vet today (in-person or tele-advisory) if it gets worse or your dog stops eating or drinking.", m)
    if pick("Itching or hair loss"):
        add("concern_itch", "U4", "Itching or hair loss", "Mention at the next checkup. Book sooner if it's new, spreading, or keeping your dog awake.", ["Itching or hair loss"])

    # --- Profile answers (sections 6.1 and 6.2) ---
    ears, eyes, coat = a.get("ears") or [], a.get("eyes") or [], a.get("coat_skin") or []
    if _has(ears, "Head tilt or poor balance"):
        add("rf_08_head_tilt", "U2", "Head tilt or poor balance", "See a vet today (in-person or tele-advisory). Until then, keep your dog somewhere low and safe so it can't fall.", ["Ears: head tilt or poor balance"])
    m = [x for x in ears if x in ("Ear Discharge", "Bad Odor", "Redness / Irritation")]
    if m: add("ears_discharge_odor", "U3", "Smelly, red or runny ear", "Book a vet visit soon. Don't put anything in the ear until a vet has looked.", ["Ears: " + x.lower() for x in m])
    if _has(ears, "Head shaking"):
        add("ears_head_shaking", "U3", "Shaking head a lot", "Book a vet visit soon: lots of head shaking often means sore ears.", ["Ears: head shaking"])
    if _has(coat, "Fleas / Parasites"):
        add("coat_parasites", "U3", "Fleas, ticks or mites", "Book a vet visit soon and ask which treatment is safe for your dog. Some dog flea products are dangerous to cats.", ["Coat: fleas or parasites"])
    if a.get("appetite") == "Decreased" and not after:
        add("rf_05_not_eating_dog", "U3", "Eating less", "Book a vet visit soon if your dog keeps eating less. See a vet today (in-person or tele-advisory) if anything else changes.", ["Appetite: decreased"])
    m = [x for x in eyes if x in ("Redness", "Squinting", "Cloudy")]
    if m: add("rf_07_eyes", "U2", "Red, squinting or cloudy eye", "See a vet today (in-person or tele-advisory): a sore eye can get worse fast.", ["Eyes: " + x.lower() for x in m])
    d = a.get("dental_health")
    if d in ("Significant Buildup", "Damaged", "Bleeding Gums", "Inflamed Gums"):
        add("rf_09_dental", "U3", "Sore gums or broken tooth", "Book a vet visit soon: heavy tartar, red or bleeding gums, or a broken tooth can hurt.", ["Dental: " + d.lower()])
    m = [x for x in eyes if x in ("Discharge", "Swelling")]
    if m: add("eyes_discharge", "U3", "Eye gunk or swelling", "Book a vet visit soon. Meanwhile, gently wipe the eye with a clean, damp cloth.", ["Eyes: " + x.lower() for x in m])
    if _has(eyes, "Vision Concerns"):
        add("eyes_vision", "U3", "Trouble seeing", "Book a vet visit soon to check your dog's eyesight.", ["Eyes: vision concerns"])
    if _has(eyes, "Tear staining"):
        add("eyes_tear_staining", "U5", "Tear staining", "Tip: wipe the area daily with a damp cloth. Mention it if the eye also looks red or sore.", ["Eyes: tear staining"])
    m = [x for x in coat if x in ("Itching / Scratching", "Redness or Irritation")]
    if m: add("coat_itch_redness", "U4", "Itchy or red skin", "Mention at the next checkup. Book sooner if it spreads, keeps your dog awake, or the skin breaks.", ["Coat: " + x.lower() for x in m])
    # Weight (Dr. Anil's rules 1-9, first match wins). Rule 1, unexplained weight loss, is the "Losing weight" sign above.
    said = [f"Body condition: {mapping.bcs_text(a)}"]
    if not preg and not mapping.losing_weight(a) and b:
        if b <= 3:
            add("weight_underweight", "U3", "Too thin", "Book a vet visit soon: being too thin can have a medical cause.", said)
        elif b >= 6 and mapping.active_cancer(a):
            pass   # no weight-loss advice during cancer or its treatment (Dr. Anil, 28 Dec 2026)
        elif b >= 6 and puppy:
            add("weight_over", "U4", "Puppy above ideal weight", "Mention at the next checkup and ask your vet to check growth. Never put a growing puppy on a diet.", said)
        elif b >= 8:
            add("weight_over", "U4", "Obese", "Mention at the next checkup and ask your vet to set the target weight and guide the weight loss.", said)
        elif b >= 6:
            add("weight_over", "U4", "Overweight", "Mention at the next checkup and ask for a target weight and feeding plan. Extra weight strains joints and organs.", said)
        elif mapping.outside_breed_range(a, p):
            lo, hi = p["weight_range_lb"]
            add("weight_recheck", "U5", "Weight outside the breed's usual range", "Tip: check the weight you entered and the body condition answers. If both are right, there is nothing to do.",
                [f"Weight: {round(p['weight_lb'])} lb (usual range {f'{lo:g}-' if lo else 'up to '}{hi:g} lb)"])
    diets = _diets(a)
    m = [x for x in diets if x in ("Raw", "Freeze-dried raw")]
    if m: add("diet_raw", "U4", "Eats raw food", "Mention at the next checkup: raw food can carry germs that make pets and people sick. Wash hands and bowls well.", ["Diet: " + x.lower() for x in m])
    if "Home Cooked" in diets:
        add("diet_home_cooked", "U4", "Eats home-cooked food", "Mention at the next checkup: home-cooked meals often miss key nutrients unless a vet nutrition specialist wrote the recipe.", ["Diet: home cooked"])
    if a.get("treats") == "Table food often":
        add("treats_table_food", "U5", "Lots of table food", "Tip: keep treats under a tenth of daily food and table food rare. Some human foods are poisonous to dogs.", ["Treats: table food often"])
    if a.get("heartworm") == "No":
        add("heartworm_dog", "U3", "No heartworm prevention", "Book a vet visit soon to ask about a heartworm test and prevention. Mosquitoes spread heartworm in every US state.", ["Heartworm prevention: no"])
    if a.get("flea_tick") == "No":
        add("flea_tick_none", "U4", "No flea or tick prevention", "Mention at the next checkup and ask which flea and tick prevention suits your dog and area.", ["Flea and tick prevention: no"])
    late = [n for k, n in (("vac_dapp", "DAPP"), ("vac_rabies", "rabies"), ("vac_lepto", "leptospirosis")) if a.get(k) in ("Overdue", "Not sure")]
    if a.get("vaccine_records") in ("Unknown", "Never vaccinated") or late:
        m = (["Vaccination records: " + a["vaccine_records"].lower()] if a.get("vaccine_records") in ("Unknown", "Never vaccinated") else []) + [f"{x}: overdue or not sure" for x in late]
        add("vaccines_unknown", "U3", "Vaccines unknown or due", "Book a vet visit soon to check which vaccines are due. Bring any records you have.", m)
    v = a.get("last_vet_visit")
    if v and ((senior and v != "Within 6 months") or v in ("1-2 years ago", "Over 2 years ago", "Never / not sure")):
        add("exam_overdue", "U4", "Wellness exam overdue", f"Mention it when you book: {'senior dogs need a check-up every 6 months' if senior else 'adult dogs need a check-up once a year'}.", ["Last wellness exam: " + v.lower()])
    order = list(BANDS)
    out.sort(key=lambda f: order.index(f["band"]))
    return out


def gaps(a, food_status=None):
    """Answers that would make the check more complete (section 2, step 5)."""
    g = []
    from . import mapping
    if mapping.repro(a) not in ("pregnant", "nursing"):
        b, src = mapping.bcs(a)
        if src == "conflict":
            g.append("Body condition: your rib, waist and belly answers point to different scores. Check again, or ask your vet for a score")
        elif not b:
            g.append("Body condition (ribs, waist and belly), so we can set a calorie target")
    if not (a.get("food_brand") and a.get("food_product")) and a.get("food_units") != "kcal/day":
        g.append("The food brand and exact product name, so the amount fed can be checked")
    elif food_status in ("ambiguous", "no_key", "not_found"):
        g.append("A food product we can match (check the spelling of the brand and product), so the amount fed can be checked")
    if not any(a.get(k) for k in ("vac_dapp", "vac_rabies", "vac_lepto", "vaccine_records")):
        g.append("Vaccines")
    for k, label in (("heartworm", "Heartworm prevention"), ("flea_tick", "Flea and tick prevention"), ("last_vet_visit", "Date of the last wellness exam"),
                     ("spay_neuter", "Spay or neuter status"), ("dental_health", "Teeth and gums")):
        if not a.get(k):
            g.append(label)
    if a.get("hours_alone") in (None, ""):
        g.append("Hours alone a day (needed for the behavior score)")
    if a.get("coat_brushing") in (None, ""):
        g.append("Coat brushing a week (needed for the hygiene score)")
    return g


# Points off the Medical score for reported concerns. Dr. Anil: "clinically relevant concerns should contribute to the health score, but not
# every reported symptom should automatically attract a deduction". Which signs count, the points and the cap are PROPOSED (VALIDATE).
CONCERN_POINTS, CONCERN_CAP = {"U2": 8, "U3": 4}, 16
SCORED_U3 = ("Not eating", "Coughing", "Limping", "Drinking more", "Peeing more", "Blood in pee", "A lump", "Straining to poop")
SCORED_U3_FINDINGS = ("ears_discharge_odor", "eyes_discharge", "eyes_vision", "rf_09_dental", "vulva_discharge", "long_heat", "concern_not_eating_dog")
# Not scored: one-off vomiting or diarrhea, sneezing, low energy, itching, tear staining. Weight, vaccines, heartworm, fleas and exams have their own penalties.


def concern_points(a, p):
    pts, names = 0, []
    for f in findings(a, p):
        if f["band"] == "U2" or f["id"] in SCORED_U3_FINDINGS or (f["id"] == "concern_u3" and any(x in SCORED_U3 for x in f["matched"])):
            pts += CONCERN_POINTS[f["band"]]
            names.append(f["sign"].lower() if f["id"] != "concern_u3" else ", ".join(x for x in f["matched"] if x in SCORED_U3).lower())
    return min(CONCERN_CAP, pts), names


def verdict(fs, gs):
    if not fs:
        if gs:
            return {"band": None, "label": "We could not complete every check. If you are worried, contact your vet."}
        return {"band": None, "label": "Nothing needs attention right now. Keep up regular checkups."}
    b = fs[0]["band"]
    return {"band": b, "label": BANDS[b]}
