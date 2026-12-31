"""Shared by the web and mobile looks: files (fonts, drawings), the photo, and how an area's blocks are sorted into layouts."""
import base64, functools, mimetypes, os, re
from .. import render as R

HERE = os.path.dirname(os.path.abspath(__file__))
inline = R.inline

# Drawing for each area. Medical is the same for every animal.
_HIDE, _SPRAY = "hut", "spray-and-cloth"
SECTION_ART = {
    "dog": ("dog-bowl", "dog-ball", "dog-bone", "brush-and-toothbrush"), "cat": ("bowl", "cat-wand", "cat-post", "brush-and-toothbrush"), "horse": ("hay", "horseshoe", "stable-ball", "brush"),
    "rabbit": ("hay", "tunnel", _HIDE, "brush"), "guinea pig": ("hay", "tunnel", _HIDE, "brush"), "chinchilla": ("hay", "wheel", _HIDE, _SPRAY), "ferret": ("bowl", "tunnel", _HIDE, "brush"),
    "hamster": ("seeds", "wheel", _HIDE, _SPRAY), "gerbil": ("seeds", "wheel", _HIDE, _SPRAY), "rat": ("seeds", "wheel", _HIDE, _SPRAY), "mouse": ("seeds", "wheel", _HIDE, _SPRAY),
    "bird": ("seeds", "bird-swing", "bird-bell", _SPRAY), "fish": ("fish-flakes", "fish-tank", "cave", "bucket-and-test"), "reptile": ("reptile-dish", "reptile-lamp", "cave", _SPRAY)}
# Food drawing for a row of the "good foods" column: first match wins
FOODS = [("sweet-potato", r"sweet potato"), ("carrot", r"\bcarrots?\b"), ("green-beans", r"green beans?"), ("cucumber", r"cucumber"), ("blueberries", r"blueberr"), ("apple", r"\bapples?\b"),
         ("watermelon", r"watermelon"), ("pumpkin", r"pumpkin"), ("banana", r"banana"), ("broccoli", r"broccoli")]


@functools.lru_cache(maxsize=None)
def text_file(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


@functools.lru_cache(maxsize=None)
def font_css(*fonts):
    """@font-face rules with the fonts inside the page, so a report looks right offline and in a PDF."""
    out = []
    for family, file, weight, style in fonts:
        with open(os.path.join(HERE, "fonts", file), "rb") as f:
            out.append(f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};font-display:swap;src:url(data:font/woff2;base64,{base64.b64encode(f.read()).decode()}) format('woff2')}}")
    return "\n".join(out)


def art(name, cls="", folder="section"):
    """A drawing from engine/design/art/, as inline SVG hidden from screen readers."""
    return text_file(f"art/{folder}/{name}.svg").strip().replace("<svg ", f"<svg class='{cls}' aria-hidden='true' ", 1)


def section_art(animal, area):
    return art("medical" if area == "medical" else SECTION_ART[animal][R.ORDER.index(area) - 1], "obj")


def logo():
    return "data:image/svg+xml;base64," + base64.b64encode(text_file("logo.svg").encode()).decode()


def pet_picture(d, cls):
    """The owner's photo, or a drawing of the animal when there is none."""
    pet, animal = d["pet"], d.get("animal", "dog")
    photo = pet.get("photo")
    if photo:
        if not str(photo).startswith("data:image/"):
            kind = mimetypes.guess_type(photo)[0] or ""
            if not kind.startswith("image/") or kind == "image/svg+xml":
                raise ValueError(f"The photo must be a picture file (JPG, PNG or WebP): {photo}")
            with open(photo, "rb") as f:
                photo = f"data:{kind};base64," + base64.b64encode(f.read()).decode()
        return f"<img class='{cls}' src='{photo}' alt='Photo of {inline(pet['name']).replace(chr(39), '&#39;')}'>"
    return f"<div class='{cls}'>{art(pet.get('picture') or animal.replace(' ', '-'), folder='pet')}</div>"


def food_icon(cell):
    for name, pat in FOODS:
        if re.search(pat, cell, re.I):
            return art(name, "food", "food")
    return ""


# ---------- sorting blocks into layouts ----------
TIME = re.compile(r"^\*\*(early morning|morning|midday|noon|afternoon|evening|night|nighttime|overnight|before bed|bedtime|all day|daytime|dusk)[^*]*\*\*", re.I)
SIDE = re.compile(r"watch list|things to watch|^supplements$|first-aid kit|conditions and medicines on file", re.I)
GOOD, BAD = re.compile(r"^(good|safer|safe|do)\b", re.I), re.compile(r"never|avoid|don.t", re.I)


def is_versus(columns):
    """A table of good choices next to things to avoid."""
    return bool(GOOD.match(columns[0]) and BAD.search(columns[-1]))


def card_kind(c):
    paras, bullets, table = c.get("paras") or [], c.get("bullets") or [], c.get("table")
    if c["title"].lower().startswith("sample day") and sum(bool(TIME.match(x)) for x in paras + bullets) >= 2:
        return "day"
    if c["title"] == "Water" and len(paras) >= 4:
        return "water"
    if "toppers" in c["title"].lower() and bullets:
        return "recipes"
    if table and not paras and not bullets:
        return "table"
    if table and len(paras) >= 3:
        return "text+table"
    if table or SIDE.search(c["title"]):
        return "side"
    return "text"


def items(blocks):
    """The area's own content as (kind, block) pairs. "What you told us", the app box, reminders and links are left out: every area has them in a fixed place."""
    out = []
    for b in blocks:
        if b["type"] == "cards":
            for c in b["cards"]:
                k = card_kind(c)
                if k == "table":   # a card that is only a table
                    out.append(("table", dict(c["table"], title=c["title"], note=c.get("note"))))
                else:
                    out.append((k, c))
        elif b["type"] in ("table", "feature"):
            out.append((b["type"], b))
        elif b["type"] not in ("told", "cta", "reminders", "links"):
            raise ValueError(f"unknown block type {b['type']}")
    return out


def find(blocks, kind):
    return next((b for b in blocks if b["type"] == kind), None)


def figures(card, d):
    """The big numbers above "Daily calories"."""
    n = (d.get("scores") or {}).get("nutrition") or {}
    if card["title"] != "Daily calories" or not n.get("total_kcal"):
        return []
    return [(f"{n['total_kcal']:,}", "kcal/day")] + ([(f"{n['water_floz']}", "fl oz/day")] if n.get("water_floz") else [])


def day_parts(card):
    """(picture 0-3, text) for each time of day, and the remaining lines."""
    parts, rest = [], []
    for x in (card.get("paras") or []) + (card.get("bullets") or []):
        m = TIME.match(x)
        if m:
            w = m[1].lower()
            parts.append((0 if "morning" in w else 1 if w in ("midday", "noon", "all day", "daytime", "afternoon") else 2 if w in ("evening", "dusk") else 3, x))
        else:
            rest.append(x)
    return parts, rest


def column_widths(t):
    """Column widths in %, from the length of the text, so short columns stay narrow."""
    plain = lambda s: len(re.sub(r"\*\*|\{\{\w+\}\}|\]\([^)]*\)", "", str(s)))
    w = [max(sum(plain(r[i]) for r in t["rows"] if i < len(r)) / max(1, len(t["rows"])), len(h) * .8, 5) ** .55 for i, h in enumerate(t["columns"])]
    return [round(100 * x / sum(w)) for x in w]
