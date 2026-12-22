"""My cities: the four metro areas I am focusing on (December 22, 2026): Dallas, Kansas City,
Houston and Charlotte. The South and Midwest are where a University of Arkansas degree carries the
most weight, and each metro has middle-market investment banks and regional and small banks.

city_matches(location) returns the cities a posting's location text falls in. Locations are
written many ways ("Dallas, TX, USA", "TX - Houston (77024)", "Charlotte, North Carolina",
"Overland Park KS"), so each city has a list of whole-word patterns for the city and
its suburbs where finance firms sit.
"""

import re

CITIES = {
    "Dallas": [
        "dallas", "fort worth", "ft worth", "ft. worth", "plano", "frisco", "irving", "las colinas",
        "richardson", "addison, tx", "addison, texas", "southlake", "westlake, tx", "westlake, texas",
        "mckinney", "allen, tx", "allen, texas", "arlington, tx", "arlington, texas", "grapevine",
    ],
    "Kansas City": [
        "kansas city", "overland park", "leawood", "lenexa", "olathe", "mission woods", "prairie village",
        "north kansas city", "lee's summit", "lees summit", "shawnee mission",
    ],
    "Houston": [
        "houston", "the woodlands", "sugar land", "katy, tx", "katy, texas",
    ],
    "Charlotte": ["charlotte", "fort mill", "ballantyne", "matthews, nc", "huntersville", "cornelius, nc"],
}

CITY_NAMES = list(CITIES)


def _pattern(words):
    escaped = [re.escape(w).replace(r"\ ", r"[\s-]+") for w in words]
    return re.compile(r"(?<![a-z])(?:" + "|".join(escaped) + r")(?![a-z])")


# Towns with the same name in other states.
OTHER_STATES = {
    "dallas": "pa|pennsylvania|ga|georgia|nc|north carolina|or|oregon",
    "houston": "ms|mississippi|mo|missouri|al|alabama|pa|de|mn",
}

_PATTERNS = {city: _pattern(words) for city, words in CITIES.items()}


def city_matches(location: str) -> list:
    """The cities (in CITY_NAMES order) that a location text names."""
    text = " ".join(str(location or "").lower().replace("_", " ").split())
    text = text.replace("port charlotte", "")  # Port Charlotte, Florida
    if not re.search(r"\b(?:tx|texas)\b", text):  # Dallas, PA; Houston, MS
        for name, states in OTHER_STATES.items():
            if re.search(rf"\b{name},? (?:{states})\b", text):
                text = text.replace(name, "")
    out = []
    for city, pattern in _PATTERNS.items():
        if pattern.search(text):
            out.append(city)
    return out


MY_STATES = {"TX", "MO", "KS", "NC", "SC"}


def title_is_elsewhere(title: str) -> bool:
    """True when a title names a city in other states only ("Trainee: Fresno, CA").

    Banks list some jobs at their headquarters too, so the location alone would count them.
    """
    states = set(re.findall(r"\b[A-Z][a-z]+, ([A-Z]{2})\b", title or ""))
    return bool(states) and not states & MY_STATES
