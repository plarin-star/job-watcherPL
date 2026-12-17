"""My cities: the three metro areas I am focusing on (December 2026): Chicago, Charlotte and Atlanta.
Each has middle-market and boutique investment banks, valuation and restructuring advisory
firms, Big 4 deal advisory offices and commercial banking credit programs.

city_matches(location) returns the cities a posting's location text falls in. Locations are
written many ways ("Chicago, IL, USA", "US-IL-Chicago", "Charlotte, North Carolina",
"GA - Alpharetta"), so each city has a list of whole-word patterns for the city and
its suburbs where finance firms sit.
"""

import re

CITIES = {
    "Chicago": [
        "chicago", "evanston", "oak brook", "northbrook", "deerfield", "schaumburg", "rosemont",
        "downers grove", "naperville", "lisle", "itasca", "lake forest", "northfield",
    ],
    "Charlotte": ["charlotte", "fort mill", "ballantyne"],
    "Atlanta": [
        "atlanta", "alpharetta", "sandy springs", "buckhead", "dunwoody", "marietta, ga",
        "duluth, ga", "duluth, georgia", "peachtree corners", "norcross",
    ],
}

CITY_NAMES = list(CITIES)


def _pattern(words):
    escaped = [re.escape(w).replace(r"\ ", r"[\s-]+") for w in words]
    return re.compile(r"(?<![a-z])(?:" + "|".join(escaped) + r")(?![a-z])")


_PATTERNS = {city: _pattern(words) for city, words in CITIES.items()}


def city_matches(location: str) -> list:
    """The cities (in CITY_NAMES order) that a location text names."""
    text = " ".join(str(location or "").lower().replace("_", " ").split())
    text = text.replace("port charlotte", "")  # Port Charlotte, Florida
    text = text.replace("east chicago", "")  # East Chicago, Indiana
    out = []
    for city, pattern in _PATTERNS.items():
        if pattern.search(text):
            out.append(city)
    return out
