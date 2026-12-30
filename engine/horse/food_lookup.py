"""Horse forage and feed catalogs. Offline only: no web lookup in this version.

Feed brands are left out of the first version (Neeraj, 22 Dec 2026), so horse-feed-catalog.csv and horse-brand-picks.csv hold headers only.
"""
import csv, os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def _rows(name):
    with open(os.path.join(DATA, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def forages():
    return {r["forage"]: r for r in _rows("horse-forage-catalog.csv")}


def feeds():
    return _rows("horse-feed-catalog.csv")


def dry_matter(forage_types):
    """Dry-matter share of the forages fed, or None when any of them can't be weighed as hay (pasture is handled by the caller)."""
    cat = forages()
    shares = [cat[f]["dry_matter_as_fed"] for f in forage_types if f in cat and f != "Pasture"]
    return min(float(s) for s in shares) if shares and all(shares) else None


def resolve(brand, product, allow_web=False):
    """Same return shape as the dog and cat versions: (row, status, alternatives)."""
    b, p = (brand or "").lower().strip(), (product or "").lower().strip()
    hits = [r for r in feeds() if b and b in r["brand"].lower() and p and p in r["product"].lower()]
    if len(hits) == 1:
        return hits[0], "catalog", []
    return None, ("ambiguous" if hits else "not_found"), hits
