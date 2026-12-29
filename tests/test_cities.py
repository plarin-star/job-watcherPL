import json
import re
from pathlib import Path

import pytest

from watcher.cities import AREAS, CITY_NAMES, city_matches, title_is_elsewhere


@pytest.mark.parametrize("location, expected", [
    ("Cleveland, OH, USA", ["Cleveland"]),
    ("OH - Cincinnati (45245)", ["Cincinnati"]),
    ("Westlake OH (+1 more)", ["Cleveland"]),
    ("OH Dublin 43017 (+1 more)", ["Columbus"]),
    ("Columbus", ["Columbus"]),
    ("Minneapolis, MN - HQ", ["Minneapolis"]),
    ("St. Paul, Minnesota", ["Minneapolis"]),
    ("St Louis Park 5353 Wayzata", ["Minneapolis"]),
    ("Kansas City, MO", ["Kansas City"]),
    ("Kansas City, Missouri", ["Kansas City"]),
    ("Overland Park KS (+1 more)", ["Kansas City"]),
    ("Wichita (+2 more)", ["Wichita"]),
    ("Saint Louis", ["St. Louis"]),
    ("Clayton, Missouri", ["St. Louis"]),
    ("Columbia, Missouri", ["Columbia, MO"]),
    ("Columbia, SC", ["Columbia, SC"]),
    ("Springfield, Missouri", ["Springfield, MO"]),
    ("Springfield, IL", ["Central Illinois"]),
    ("Peoria, Illinois", ["Central Illinois"]),
    ("AZ-Peoria", ["Phoenix"]),
    ("SCOTTSDALE", ["Phoenix"]),
    ("Charlotte-NC-USA", ["Charlotte"]),
    ("Fort Mill, SC", ["Charlotte"]),
    ("Winston-Salem, NC", ["Greensboro"]),
    ("Savannah, Georgia; Greenville, South Carolina", ["Greenville"]),
    ("Dallas; Chicago; Houston; Charlotte", ["Chicago", "Charlotte"]),
])
def test_city_matches(location, expected):
    assert city_matches(location) == expected


@pytest.mark.parametrize("location", [
    "Dallas, TX, USA",                              # no Texas
    "Houston",
    "Little Rock, AR",                              # no Arkansas
    "Atlanta, GA",
    "Columbus, GA",                                 # same name, other state
    "Cleveland, Tennessee",
    "Greenville, TX",
    "Charleston, West Virginia",
    "Springfield, MA",
    "Bloomington, IN",
    "Westlake, TX",
    "Columbia",                                     # which one is unknown
    "PORT CHARLOTTE, FL",
    "CHARLOTTESVILLE, VA",
    "",
    None,
])
def test_not_my_cities(location):
    assert city_matches(location) == []


def test_every_city_is_in_one_area():
    assert sorted(c for cities in AREAS.values() for c in cities) == sorted(CITY_NAMES)


def test_the_site_uses_the_same_areas():
    script = Path("app.js").read_text(encoding="utf-8")
    block = re.search(r"const MY_AREAS = (\{.*?\n\});", script, re.S).group(1)
    assert json.loads(re.sub(r",\n\}", "\n}", block)) == AREAS


def test_title_that_names_another_city():
    assert title_is_elsewhere("Commercial Banker Development Trainee: Fresno, CA")
    assert title_is_elsewhere("Commercial Real Estate Associate - Dallas, TX")
    assert not title_is_elsewhere("Associate Wealth Advisor - Columbus, OH")
    assert not title_is_elsewhere("Credit Analyst")
