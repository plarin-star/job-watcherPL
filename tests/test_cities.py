import pytest

from watcher.cities import city_matches, title_is_elsewhere


@pytest.mark.parametrize("location, expected", [
    ("Dallas, TX, USA", ["Dallas"]),
    ("TX - Dallas (75240)", ["Dallas"]),
    ("Plano, TX, United States", ["Dallas"]),
    ("Westlake, TX", ["Dallas"]),
    ("FORT WORTH (+9 more)", ["Dallas"]),
    ("Kansas City, MO", ["Kansas City"]),
    ("Overland Park KS (+1 more)", ["Kansas City"]),
    ("Leawood, Kansas", ["Kansas City"]),
    ("HOUSTON, TX", ["Houston"]),
    ("The Woodlands, TX", ["Houston"]),
    ("Charlotte-NC-USA", ["Charlotte"]),
    ("Fort Mill, SC", ["Charlotte"]),
    ("Dallas; New York; Houston; Charlotte", ["Dallas", "Houston", "Charlotte"]),
])
def test_city_matches(location, expected):
    assert city_matches(location) == expected


@pytest.mark.parametrize("location", [
    "Chicago, IL, USA",
    "Atlanta, GA",
    "Little Rock, AR",
    "Austin, TX",
    "Westlake, OH",                                 # a suburb of Cleveland
    "Dallas, PA",
    "Houston, MS - Houston Northgate Branch",
    "PORT CHARLOTTE, FL",
    "CHARLOTTESVILLE, VA",
    "",
    None,
])
def test_not_my_cities(location):
    assert city_matches(location) == []


def test_title_that_names_another_city():
    assert title_is_elsewhere("Commercial Banker Development Trainee: Fresno, CA")
    assert not title_is_elsewhere("Commercial Real Estate Associate - Dallas, TX")
    assert not title_is_elsewhere("Credit Analyst")
