"""My cities (December 29, 2026): the main finance cities of Ohio, Minneapolis, Kansas, Missouri,
Illinois, Arizona and the Carolinas. No Texas and no Arkansas.

city_matches(location) returns the cities a posting's location text falls in. Locations are
written many ways ("Columbus, OH, USA", "AZ - Phoenix (85004)", "Charlotte, North Carolina",
"Overland Park KS"; several are separated by ";"), so each city has a list of whole-word names for
the city and the suburbs where finance firms sit. Many of these names exist in several states
(Columbus, Georgia; Greenville, Texas), so a place that names a state must name the right one, and
names marked with "*" are too common to count without their state.

The site groups the cities into areas (AREAS here, MY_AREAS in app.js).
"""

import re

# city: (its states, the names that count as that city)
CITIES = {
    "Cleveland": ("OH", ["cleveland", "beachwood", "akron", "*canton", "*independence", "*westlake", "*mayfield heights",
                         "*mayfield village", "*hudson", "*brooklyn", "*strongsville", "*mentor", "*rocky river",
                         "*wadsworth", "*fairlawn", "*pepper pike"]),
    "Columbus": ("OH", ["columbus", "*dublin", "*westerville", "*new albany", "*worthington", "*powell", "*grandview heights"]),
    "Cincinnati": ("OH KY", ["cincinnati", "*blue ash", "*mason", "*west chester", "*covington", "*kenwood"]),
    "Dayton": ("OH", ["dayton", "*miamisburg", "*beavercreek"]),
    "Toledo": ("OH", ["toledo", "*maumee", "*perrysburg", "*sylvania"]),
    "Minneapolis": ("MN", ["minneapolis", "st paul", "saint paul", "*bloomington", "edina", "wayzata", "*minnetonka",
                           "*eden prairie", "*plymouth", "*golden valley", "*st louis park", "*maple grove", "*woodbury",
                           "*burnsville", "*roseville"]),
    "Kansas City": ("MO KS", ["kansas city", "overland park", "leawood", "lenexa", "olathe", "prairie village",
                              "*mission woods", "lee's summit", "lees summit", "shawnee mission"]),
    "Wichita": ("KS", ["wichita"]),
    "Topeka": ("KS", ["topeka"]),
    "St. Louis": ("MO IL", ["st louis", "saint louis", "*clayton", "*chesterfield", "*creve coeur", "*des peres",
                            "*town and country", "*st charles", "*kirkwood", "*ballwin", "*o'fallon", "*edwardsville"]),
    "Springfield, MO": ("MO", ["*springfield"]),
    "Columbia, MO": ("MO", ["*columbia"]),
    "Chicago": ("IL", ["chicago", "oak brook", "oakbrook terrace", "naperville", "rosemont", "schaumburg", "*evanston",
                       "*northbrook", "*lake forest", "*deerfield", "*lisle", "*itasca", "*downers grove", "*hinsdale",
                       "*skokie", "*barrington", "*inverness"]),
    "Central Illinois": ("IL", ["*peoria", "*springfield", "*bloomington", "*normal", "*champaign", "*decatur",
                                "*effingham", "*rockford"]),
    "Phoenix": ("AZ", ["phoenix", "scottsdale", "tempe", "*mesa", "*chandler", "*gilbert", "*glendale", "*peoria"]),
    "Tucson": ("AZ", ["tucson"]),
    "Charlotte": ("NC SC", ["charlotte", "fort mill", "ballantyne", "*indian land", "*matthews", "huntersville",
                            "*cornelius", "*mooresville"]),
    "Raleigh": ("NC", ["raleigh", "*durham", "chapel hill", "*cary", "*morrisville"]),
    "Greensboro": ("NC", ["greensboro", "winston salem", "*high point"]),
    "Wilmington, NC": ("NC", ["*wilmington"]),
    "Greenville": ("SC", ["*greenville", "spartanburg", "*greer"]),
    "Columbia, SC": ("SC", ["*columbia"]),
    "Charleston": ("SC", ["*charleston", "mount pleasant sc", "*mount pleasant", "*mt pleasant", "*summerville"]),
}

CITY_NAMES = list(CITIES)

# The areas the site groups the cities into.
AREAS = {
    "Ohio": ["Cleveland", "Columbus", "Cincinnati", "Dayton", "Toledo"],
    "Minneapolis": ["Minneapolis"],
    "Kansas & Missouri": ["Kansas City", "Wichita", "Topeka", "St. Louis", "Springfield, MO", "Columbia, MO"],
    "Illinois": ["Chicago", "Central Illinois"],
    "Arizona": ["Phoenix", "Tucson"],
    "The Carolinas": ["Charlotte", "Raleigh", "Greensboro", "Wilmington, NC", "Greenville", "Columbia, SC", "Charleston"],
}

STATES = {
    "alabama": "AL", "alaska": "AK", "arizona": "AZ", "arkansas": "AR", "california": "CA", "colorado": "CO",
    "connecticut": "CT", "delaware": "DE", "florida": "FL", "georgia": "GA", "hawaii": "HI", "idaho": "ID",
    "illinois": "IL", "indiana": "IN", "iowa": "IA", "kansas": "KS", "kentucky": "KY", "louisiana": "LA",
    "maine": "ME", "maryland": "MD", "massachusetts": "MA", "michigan": "MI", "minnesota": "MN",
    "mississippi": "MS", "missouri": "MO", "montana": "MT", "nebraska": "NE", "nevada": "NV",
    "new hampshire": "NH", "new jersey": "NJ", "new mexico": "NM", "new york": "NY", "north carolina": "NC",
    "north dakota": "ND", "ohio": "OH", "oklahoma": "OK", "oregon": "OR", "pennsylvania": "PA",
    "rhode island": "RI", "south carolina": "SC", "south dakota": "SD", "tennessee": "TN", "texas": "TX",
    "utah": "UT", "vermont": "VT", "virginia": "VA", "washington": "WA", "west virginia": "WV",
    "wisconsin": "WI", "wyoming": "WY",
}
_ABBR = re.compile(r"(?<![A-Za-z])(" + "|".join(sorted(STATES.values())) + r")(?![A-Za-z])")
_FULL = re.compile(r"(?<![a-z])(" + "|".join(sorted(STATES, key=len, reverse=True)) + r")(?![a-z])")


def _name(words):
    return r"(?<![a-z])(?:" + "|".join(re.escape(w).replace(r"\ ", r"[\s.-]+") for w in words) + r")(?![a-z])"


_PATTERNS = {}
for _city, (_states, _names) in CITIES.items():
    _sure = [n for n in _names if not n.startswith("*")]
    _PATTERNS[_city] = (set(_states.split()), re.compile(_name(_sure)) if _sure else None,
                        re.compile(_name([n.lstrip("*") for n in _names])))


def _states_in(text):
    """The states a place names, by abbreviation (capitals only: "OR" but not "or") or in full."""
    rest = re.sub(r"kansas city", " ", text, flags=re.I)  # Kansas City, Missouri is not in Kansas
    return set(_ABBR.findall(rest)) | {STATES[s] for s in _FULL.findall(rest.lower())}


def city_matches(location: str) -> list:
    """The cities (in CITY_NAMES order) that a location text names."""
    found = set()
    for place in re.split(r"[;|]", str(location or "").replace("_", " ")):
        low = " ".join(place.lower().split()).replace("port charlotte", "")  # Port Charlotte, Florida
        low = low.replace("north st. paul", "st. paul")
        if "louis park" in low:                    # a Minneapolis suburb, often listed without its state
            found.add("Minneapolis")
            continue
        states = _states_in(place)
        for city, (own, sure, any_name) in _PATTERNS.items():
            pattern = any_name if states & own else (None if states else sure)
            if pattern and pattern.search(low):
                found.add(city)
    return [c for c in CITY_NAMES if c in found]


MY_STATES = {"OH", "MN", "KS", "MO", "IL", "AZ", "NC", "SC"}


def title_is_elsewhere(title: str) -> bool:
    """True when a title names a city in other states only ("Trainee: Fresno, CA").

    Banks list some jobs at their headquarters too, so the location alone would count them.
    """
    states = set(re.findall(r"\b[A-Z][a-z]+, ([A-Z]{2})\b", title or "")) & set(STATES.values())
    return bool(states) and not states & MY_STATES
