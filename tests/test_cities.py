import pytest

from watcher.cities import city_matches


@pytest.mark.parametrize("location, expected", [
    ("Chicago, IL, USA", ["Chicago"]),
    ("CHICAGO, IL", ["Chicago"]),
    ("Oak Brook, Illinois, United States of America", ["Chicago"]),
    ("Charlotte", ["Charlotte"]),
    ("Charlotte-NC-USA", ["Charlotte"]),
    ("Minneapolis, Minnesota, United States of America", ["Minneapolis"]),
    ("Brookfield, WI, USA", ["Milwaukee"]),
    ("Columbus, OH, United States", ["Columbus"]),
    ("Columbus", ["Columbus"]),
    ("Easton Ops Cols C Oh; Hoover, AL", ["Columbus"]),
    ("West Conshohocken, PA", ["Philadelphia"]),
    ("Malvern, PA", ["Philadelphia"]),
    ("Pittsburgh, Pennsylvania", ["Pittsburgh"]),
    ("Bellevue, WA", ["Seattle"]),
    ("New York, NY; Chicago, IL; Charlotte, NC", ["Chicago", "Charlotte"]),
])
def test_city_matches(location, expected):
    assert city_matches(location) == expected


@pytest.mark.parametrize("location", [
    "New York, 1 Columbus Circle",
    "Columbus, GA",
    "PORT CHARLOTTE, FL",
    "Dallas, TX",
    "Berwyn, IL",
    "",
    None,
])
def test_not_my_cities(location):
    assert city_matches(location) == []
