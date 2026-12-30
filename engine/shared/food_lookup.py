"""Food lookup for the animals that have no food-brand catalog yet (all except dog, cat and horse). Kept so the shared intake finds the same function names."""


def resolve(brand, product, allow_web=False):
    return None, "not_found", []
