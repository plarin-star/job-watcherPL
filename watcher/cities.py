"""My cities: the eight metro areas I want to work in.

city_matches(location) returns the cities a posting's location text falls in. Locations are
written many ways ("Chicago, IL, USA", "US-IL-Chicago", "Charlotte, North Carolina",
"West Conshohocken, PA"), so each city has a list of whole-word patterns for the city and
its suburbs where finance firms sit.
"""

import re

CITIES = {
    "Chicago": [
        "chicago", "evanston", "oak brook", "northbrook", "deerfield", "schaumburg", "rosemont",
        "downers grove", "naperville", "lisle", "itasca", "lake forest", "northfield",
    ],
    "Charlotte": ["charlotte", "fort mill", "ballantyne"],
    "Minneapolis": [
        "minneapolis", "st. paul", "st paul", "saint paul", "edina", "minnetonka", "eden prairie",
        "wayzata", "golden valley", "bloomington, mn", "bloomington, minnesota", "plymouth, mn",
        "plymouth, minnesota", "roseville, mn", "arden hills",
    ],
    "Milwaukee": [
        "milwaukee", "brookfield, wi", "brookfield, wisconsin", "wauwatosa", "menomonee falls",
        "pewaukee", "waukesha", "glendale, wi",
    ],
    "Columbus": [
        "columbus, oh", "columbus, ohio", "columbus-oh", "oh-columbus", "columbus oh",
        "cols c oh", "easton ops",  # Huntington's office code for Easton, Columbus
        "dublin, oh", "dublin, ohio", "westerville", "worthington, oh", "new albany, oh",
    ],
    "Philadelphia": [
        "philadelphia", "conshohocken", "west conshohocken", "king of prussia", "radnor",
        "malvern", "plymouth meeting", "bala cynwyd", "berwyn, pa", "wayne, pa", "wayne, pennsylvania",
        "blue bell", "fort washington, pa",
    ],
    "Pittsburgh": ["pittsburgh", "canonsburg", "cranberry township", "wexford, pa"],
    "Seattle": ["seattle", "bellevue", "redmond", "kirkland", "bothell"],
}

CITY_NAMES = list(CITIES)

# "Columbus" alone (Huntington writes just "Columbus") counts unless another state is named.
_COLUMBUS_ALONE = re.compile(r"(?<![a-z])columbus(?![a-z])(?!\s*[,-]?\s*(?:ga|georgia|in|indiana|ms|mississippi|ne|nebraska|circle|ave|avenue)\b)")


def _pattern(words):
    escaped = [re.escape(w).replace(r"\ ", r"[\s-]+") for w in words]
    return re.compile(r"(?<![a-z])(?:" + "|".join(escaped) + r")(?![a-z])")


_PATTERNS = {city: _pattern(words) for city, words in CITIES.items()}


def city_matches(location: str) -> list:
    """The cities (in CITY_NAMES order) that a location text names."""
    text = " ".join(str(location or "").lower().replace("_", " ").split())
    text = text.replace("port charlotte", "")  # Port Charlotte, Florida
    out = []
    for city, pattern in _PATTERNS.items():
        if pattern.search(text) or (city == "Columbus" and _COLUMBUS_ALONE.search(text)):
            out.append(city)
    return out
