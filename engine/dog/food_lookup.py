"""Find calories and the AAFCO life stage from the food brand and exact product name.

Order: 1) the food catalog (engine/dog/data/food-catalog.csv); 2) a web lookup by Claude with web search,
when ANTHROPIC_API_KEY is set. A web result is saved to the catalog with its source link, so the next
run for the same food gives the same answer without a lookup. 3) Nothing found: feeding is not scored.
"""
import csv, datetime, json, os, re, urllib.request
from . import mapping

CATALOG = os.path.join(mapping.DATA, "food-catalog.csv")
FIELDS = ["brand", "product", "variant", "kcal_per_cup", "kcal_per_kg", "kcal_per_can", "aafco_life_stage", "source", "verified", "looked_up"]
API_URL = "https://api.anthropic.com/v1/messages"
MODEL = os.environ.get("SPENCERA_MODEL", "claude-sonnet-5-5")
PROMPT = """Find the label calorie content for this dog food: brand "{brand}", product "{product}".
Use the manufacturer's site first, then major retailers. Pick the exact product named (watch for variants such as
Large Breed, Small Breed, Healthy Weight, Puppy or Senior, which have different calories).
Reply with ONLY one JSON object, no other text:
{{"found": true|false, "product": "<exact name as sold>", "variant": "<variant or empty>", "kcal_per_cup": <number or null>,
"kcal_per_kg": <number or null>, "kcal_per_can": <number or null>, "aafco_life_stage": "<Adult maintenance | Growth (puppy) |
All life stages | All life stages including large-breed growth | Not stated>", "source": "<URL of the page with the calorie statement>",
"source_type": "manufacturer|retailer", "other_variants": ["<names of close variants, if the name was ambiguous>"]}}"""


def _norm(s):
    return re.sub(r"[^a-z0-9 ]", " ", (s or "").lower())


def from_catalog(brand, product):
    """Exact name match first, then the word match in mapping.search_food."""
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
    except Exception as e:  # network or API error: do not guess
        return None, f"lookup_error: {e.__class__.__name__}", []
    return (row, "web", []) if row else (None, "not_found", [])


def per_unit(row, units):
    """kcal per the owner's unit: cup, can, or kg for grams/ounces. None if the label value is missing."""
    k = {"cups/day": "kcal_per_cup", "scoops/day": "kcal_per_cup", "cans/day": "kcal_per_can",
         "grams/day": "kcal_per_kg", "ounces/day": "kcal_per_kg"}.get(units)
    v = row.get(k) if k else None
    return float(v) if v not in (None, "") else None


def life_stage(row):
    return (row.get("aafco_life_stage") or "").replace(" (to confirm on label)", "")
