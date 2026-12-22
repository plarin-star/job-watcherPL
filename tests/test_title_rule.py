import pytest

from watcher.title_rule import fields, in_role


@pytest.mark.parametrize("title, expected", [
    ("Investment Banking Analyst", ["banking"]),
    ("Investment Banking Analyst - Energy", ["banking"]),
    ("M&A Analyst - Healthcare", ["banking"]),
    ("Public Finance Analyst", ["banking"]),
    ("Analyst, Private Capital Markets", ["banking"]),
    ("Graduate Financial Analyst - Corporate Finance (IT Services)", ["banking"]),
    ("Analyst, Capital Advisory (Restructuring)", ["banking"]),
    ("Leveraged Finance Analyst", ["banking", "commercial"]),
    ("Commercial Banking Credit Analyst", ["commercial"]),
    ("Credit Analyst I/II - Corporate Banking", ["commercial"]),
    ("Commercial Credit Analyst- Oil & Gas", ["commercial"]),
    ("Business Banking Underwriter II", ["commercial"]),
    ("Associate, Private Credit", ["commercial"]),
    ("Investment Banking Associate (Leveraged Finance)", ["commercial"]),
    ("Associate, Corporate Banking", ["commercial"]),
    ("Commercial Associate - Global Commercial Banking", ["commercial"]),
    ("Commercial Real Estate Associate-Houston", ["commercial"]),
    ("Commercial & Specialized Industries Associate I", ["commercial"]),
    ("Commercial Banking Trainee", ["commercial"]),
    ("January 2027 Houston Banker Development Program: Portfolio Manager Path", ["commercial"]),
    ("2027 Commercial Banking Early Career Development Program", ["commercial"]),
    ("Credit Training Program - Class of 2027", ["commercial"]),
])
def test_titles_in_search(title, expected):
    assert fields(title) == expected
    assert in_role(title)


@pytest.mark.parametrize("title", [
    "Software Engineer",
    "Data Analyst",                                         # no field
    "Senior Credit Analyst",                                # seniority
    "Vice President, Leveraged Finance",                    # seniority
    "Commercial Banking Relationship Manager",              # seniority
    "2027 Summer Analyst - Investment Banking",             # internship
    "Commercial Banking Internship Program",                # internship
    "Corporate Security Military Development Program",      # not a banking program
    "Mortgage Underwriter",                                 # excluded
    "Loan Operations Analyst",                              # excluded
    "Consumer Lending Underwriter",                         # excluded
    "Personal Banker Associate I - Plano, TX",              # branch job
    "Grandbridge Loan Administration Analyst / Associate",  # loan servicing
    "Capital Markets Operational Risk Analyst",             # risk function
    "Quantitative Research - Wholesale Credit Risk - Associate",
    "Underwriter IV - Community Development Banking",       # level IV is senior
    "SBA Credit Analyst 6",                                 # level 6 is senior
    "Investment Banking Associate - Healthcare",            # associate rung in banking
    "Investment Banking Analyst - Tech (Experienced/Lateral)",
    "Valuation Advisory Services Analyst",                  # no longer one of my fields
    "Restructuring Consultant",                             # consulting, not banking
    "Private Equity Analyst",                               # no longer one of my fields
    "",
    None,
])
def test_titles_not_in_search(title):
    assert fields(title) == []
    assert not in_role(title)


def test_bare_title_uses_the_department():
    assert fields("Analyst (Current Student - Remote)", "Investment Banking") == ["banking"]
    assert fields("Analyst", "Credit & Risk") == ["commercial"]
    assert fields("Analyst", "Marketing") == []
    assert fields("Marketing Analyst", "Commercial Banking") == []
