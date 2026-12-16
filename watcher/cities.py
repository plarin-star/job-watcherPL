"""My cities: the ten metro areas I want to work in, chosen for middle-market and boutique
investment banking (Chicago, Charlotte, Cleveland, Richmond, Minneapolis, Milwaukee, Atlanta,
Los Angeles, San Francisco, Philadelphia).

city_matches(location) returns the cities a posting's location text falls in. Locations are
written many ways ("Chicago, IL, USA", "US-IL-Chicago", "Charlotte, North Carolina",
"West Conshohocken, PA", "Richmond"), so each city has a list of whole-word patterns for the city and
its suburbs where finance firms sit.
"""

import re

CITIES = {
    "Chicago": [
        "chicago", "evanston", "oak brook", "northbrook", "deerfield", "schaumburg", "rosemont",
        "downers grove", "naperville", "lisle", "itasca", "lake forest", "northfield",
    ],
    "Charlotte": ["charlotte", "fort mill", "ballantyne"],
    "Cleveland": [
        "cleveland, oh", "cleveland, ohio", "cleveland-oh", "oh-cleveland", "cleveland oh",
        "beachwood", "independence, oh", "independence, ohio", "brooklyn, oh", "brooklyn, ohio",
        "mayfield heights", "westlake, oh", "solon, oh",
    ],
    "Richmond": [
        "richmond, va", "richmond, virginia", "richmond-va", "va-richmond", "richmond va",
        "glen allen", "henrico", "short pump", "midlothian, va",
    ],
    "Minneapolis": [
        "minneapolis", "st. paul", "st paul", "saint paul", "edina", "minnetonka", "eden prairie",
        "wayzata", "golden valley", "bloomington, mn", "bloomington, minnesota", "plymouth, mn",
        "plymouth, minnesota", "roseville, mn", "arden hills",
    ],
    "Milwaukee": [
        "milwaukee", "brookfield, wi", "brookfield, wisconsin", "wauwatosa", "menomonee falls",
        "pewaukee", "waukesha", "glendale, wi",
    ],
    "Atlanta": [
        "atlanta", "alpharetta", "sandy springs", "buckhead", "dunwoody", "marietta, ga",
        "duluth, ga", "duluth, georgia", "peachtree corners", "norcross",
    ],
    "Los Angeles": [
        "los angeles", "century city", "santa monica", "beverly hills", "el segundo", "pasadena, ca",
        "burbank, ca", "culver city", "glendale, ca", "glendale, california", "manhattan beach",
        "long beach, ca", "torrance", "playa vista", "west hollywood",
    ],
    "San Francisco": [
        "san francisco", "menlo park", "palo alto", "san mateo", "redwood city", "oakland, ca", "oakland, california",
        "emeryville", "walnut creek",
    ],
    "Philadelphia": [
        "philadelphia", "conshohocken", "west conshohocken", "king of prussia", "radnor",
        "malvern", "plymouth meeting", "bala cynwyd", "berwyn, pa", "wayne, pa", "wayne, pennsylvania",
        "blue bell", "fort washington, pa",
    ],
}

CITY_NAMES = list(CITIES)

# A city name written alone ("Cleveland", "Richmond") counts unless another state follows it.
_ALONE = {
    "Cleveland": re.compile(r"(?<![a-z])cleveland(?![a-z])(?!\s*[,-]?\s*(?:tn|tennessee|ms|mississippi|tx|texas|ga|georgia|ok|oklahoma|nc|north carolina|park|clinic|ave|avenue|st|street)\b)"),
    "Richmond": re.compile(r"(?<![a-z])richmond(?![a-z])(?!\s*[,-]?\s*(?:ca|california|bc|british columbia|ky|kentucky|in|indiana|tx|texas|hill|highway|hwy|road|rd|ave|avenue|st|street|upon)\b)"),
}


def _pattern(words):
    escaped = [re.escape(w).replace(r"\ ", r"[\s-]+") for w in words]
    return re.compile(r"(?<![a-z])(?:" + "|".join(escaped) + r")(?![a-z])")

_OTHER_STATE_FIRST = re.compile(
    r"(?<![a-z])(?:ky|ca|in|tx|bc|tn|ms|ga|ok)\s*-?\s*(?:richmond|cleveland)(?![a-z])")

_PATTERNS = {city: _pattern(words) for city, words in CITIES.items()}


def city_matches(location: str) -> list:
    """The cities (in CITY_NAMES order) that a location text names."""
    text = " ".join(str(location or "").lower().replace("_", " ").split())
    text = text.replace("port charlotte", "")  # Port Charlotte, Florida
    text = text.replace("new richmond", "")  # New Richmond, Wisconsin
    text = text.replace("new philadelphia", "")  # New Philadelphia, Ohio
    text = text.replace("east chicago", "")  # East Chicago, Indiana
    # A state written before the city ("KY - Richmond", "TN Cleveland") names another state's town.
    text = _OTHER_STATE_FIRST.sub("", text)
    out = []
    for city, pattern in _PATTERNS.items():
        if pattern.search(text) or (city in _ALONE and _ALONE[city].search(text)):
            out.append(city)
    return out
