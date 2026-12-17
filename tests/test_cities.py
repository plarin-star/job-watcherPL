import pytest

from watcher.cities import city_matches


@pytest.mark.parametrize("location, expected", [
    ("Chicago, IL, USA", ["Chicago"]),
    ("CHICAGO, IL", ["Chicago"]),
    ("Oak Brook, Illinois, United States of America", ["Chicago"]),
    ("Charlotte", ["Charlotte"]),
    ("Charlotte-NC-USA", ["Charlotte"]),
    ("Fort Mill, SC", ["Charlotte"]),
    ("GA - Alpharetta (30004)", ["Atlanta"]),
    ("Atlanta GA - 303 Peachtree Street - Truist Plaza", ["Atlanta"]),
    ("Sandy Springs, Georgia", ["Atlanta"]),
    ("New York, NY; Chicago, IL; Charlotte, NC", ["Chicago", "Charlotte"]),
    ("Atlanta, GA; Charlotte, NC; Chicago, IL", ["Chicago", "Charlotte", "Atlanta"]),
])
def test_city_matches(location, expected):
    assert city_matches(location) == expected


@pytest.mark.parametrize("location", [
    "Minneapolis, Minnesota, United States of America",
    "Cleveland, OH",
    "Richmond, VA",
    "Philadelphia, PA",
    "Los Angeles, CA",
    "San Francisco, CA",
    "Dallas, TX",
    "Houston, TX",
    "Little Rock, AR",
    "Bentonville, AR",
    "East Chicago, IN, USA",
    "PORT CHARLOTTE, FL",
    "Berwyn, IL",
    "",
    None,
])
def test_not_my_cities(location):
    assert city_matches(location) == []
