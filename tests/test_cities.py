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
    ("OH - Cleveland (44114)", ["Cleveland"]),
    ("Cleveland", ["Cleveland"]),
    ("Beachwood 3900 Park (+4 more)", ["Cleveland"]),
    ("Richmond", ["Richmond"]),
    ("RICHMOND VA (+2 more)", ["Richmond"]),
    ("GLEN ALLEN, VA", ["Richmond"]),
    ("GA - Alpharetta (30004)", ["Atlanta"]),
    ("Atlanta GA - 303 Peachtree Street - Truist Plaza", ["Atlanta"]),
    ("CA - Los Angeles (90067)", ["Los Angeles"]),
    ("Century City, CA", ["Los Angeles"]),
    ("San Francisco, CA, USA", ["San Francisco"]),
    ("Menlo Park, CA", ["San Francisco"]),
    ("West Conshohocken, PA", ["Philadelphia"]),
    ("Malvern, PA", ["Philadelphia"]),
    ("New York, NY; Chicago, IL; Charlotte, NC", ["Chicago", "Charlotte"]),
])
def test_city_matches(location, expected):
    assert city_matches(location) == expected


@pytest.mark.parametrize("location", [
    "Columbus, OH",
    "Pittsburgh, Pennsylvania",
    "Seattle, WA",
    "KY - Richmond",
    "Richmond, CA",
    "Lorton VA - 9400 Richmond Highway, Gunston Plaza Center",
    "Cleveland, TN",
    "OH - New Philadelphia",
    "East Chicago, IN, USA",
    "Pasadena, TX",
    "Long Beach, NY",
    "PORT CHARLOTTE, FL",
    "Dallas, TX",
    "Berwyn, IL",
    "",
    None,
])
def test_not_my_cities(location):
    assert city_matches(location) == []
