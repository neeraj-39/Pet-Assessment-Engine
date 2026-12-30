"""Cat: find calories and the AAFCO life stage from the food brand and exact product name.

Same order as the dog lookup (engine/dog/food_lookup.py): 1) the cat food catalog (engine/cat/data/cat-food-catalog.csv);
2) a web lookup by Claude with web search, when ANTHROPIC_API_KEY is set (a web result is saved to the cat catalog with its source link);
3) nothing found: feeding is not scored. Cat and dog catalogs are separate files so a lookup for one never touches the other.
"""
import csv, datetime, json, os, re, urllib.request
from ..dog import food_lookup as dog
from . import mapping

CATALOG = os.path.join(mapping.DATA, "cat-food-catalog.csv")
FIELDS = dog.FIELDS
API_URL, MODEL = dog.API_URL, dog.MODEL
PROMPT = """Find the label calorie content for this cat food: brand "{brand}", product "{product}".
Use the manufacturer's site first, then major retailers. Pick the exact product named (watch for variants such as
Indoor, Kitten, Weight Control, Senior, wet or dry, which have different calories).
Reply with ONLY one JSON object, no other text:
{{"found": true|false, "product": "<exact name as sold>", "variant": "<variant or empty>", "kcal_per_cup": <number or null>,
"kcal_per_kg": <number or null>, "kcal_per_can": <number or null>, "aafco_life_stage": "<Adult maintenance | Growth (kitten) |
All life stages | Not stated>", "source": "<URL of the page with the calorie statement>",
"source_type": "manufacturer|retailer", "other_variants": ["<names of close variants, if the name was ambiguous>"]}}"""
_norm = dog._norm
per_unit, life_stage = dog.per_unit, dog.life_stage


def from_catalog(brand, product):
    rows = mapping.food_catalog()
    full = _norm(product)
    exact = [r for r in rows if _norm(r["brand"]) in _norm(brand) and _norm(f"{r['product']} {r['variant']}").split() == full.split()]
    if exact:
        return exact
    return mapping.search_food(brand, product)


def web_lookup(brand, product, timeout=120):
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        return None
    body = {"model": MODEL, "max_tokens": 2000,
            "tools": [{"type": "web_search_20250305", "name": "web_search", "max_uses": 5}],
            "messages": [{"role": "user", "content": PROMPT.format(brand=brand, product=product)}]}
    req = urllib.request.Request(API_URL, data=json.dumps(body).encode(), method="POST", headers={
        "x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        resp = json.load(r)
    text = "".join(b.get("text", "") for b in resp.get("content", []) if b.get("type") == "text")
    m = re.search(r"\{.*\}", text, re.S)
    if not m:
        return None
    d = json.loads(m.group(0))
    if not d.get("found") or not (d.get("kcal_per_cup") or d.get("kcal_per_kg") or d.get("kcal_per_can")):
        return None
    row = {"brand": brand, "product": d.get("product") or product, "variant": d.get("variant") or "",
           "kcal_per_cup": d.get("kcal_per_cup") or "", "kcal_per_kg": d.get("kcal_per_kg") or "", "kcal_per_can": d.get("kcal_per_can") or "",
           "aafco_life_stage": d.get("aafco_life_stage") or "Not stated", "source": d.get("source") or "",
           "verified": f"web lookup ({d.get('source_type', 'unknown')})", "looked_up": f"{datetime.date.today()}"}
    with open(CATALOG, "a", newline="", encoding="utf-8") as f:
        csv.DictWriter(f, fieldnames=FIELDS).writerow(row)
    return row


def resolve(brand, product, allow_web=True):
    """-> (row or None, status, alternatives). status: catalog | web | ambiguous | not_found | no_key"""
    hits = from_catalog(brand, product)
    if len(hits) == 1:
        return hits[0], "catalog", []
    if len(hits) > 1:
        return None, "ambiguous", hits
    if not allow_web:
        return None, "not_found", []
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None, "no_key", []
    try:
        row = web_lookup(brand, product)
    except Exception as e:
        return None, f"lookup_error: {e.__class__.__name__}", []
    return (row, "web", []) if row else (None, "not_found", [])
