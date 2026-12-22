from watcher import fetch

SOURCE = {"name": "acme", "employer": "Acme", "ats": "workday",
          "host": "acme.wd1.myworkdayjobs.com", "tenant": "acme", "site": "Careers"}


def fake_board(calls, blocked_host=None):
    jobs = [
        {"title": "Commercial Credit Analyst", "locationsText": "2 Locations", "externalPath": "/job/Dallas-TX/Commercial-Credit-Analyst_R-1"},
        {"title": "Software Engineer", "locationsText": "3 Locations", "externalPath": "/job/Dallas-TX/Software-Engineer_R-2"},
        {"title": "Credit Analyst", "locationsText": "Charlotte, NC", "externalPath": "/job/Charlotte-NC/Credit-Analyst_R-3"},
    ]

    def get_json(url, body=None, **kwargs):
        calls.append(url)
        if blocked_host and blocked_host in url:
            raise fetch.RateLimited("HTTP 429")
        if url.endswith("/jobs"):
            page = jobs[body["offset"]:body["offset"] + body["limit"]]
            return {"total": len(jobs), "jobPostings": page}
        return {"jobPostingInfo": {"location": "Dallas, TX", "additionalLocations": ["Houston, TX"]}}
    return get_json


def test_workday_uses_second_address_and_reads_locations(monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "get_json", fake_board(calls))
    monkeypatch.setattr(fetch, "WORKDAY_PAUSE", 0)
    raw = fetch.fetch_workday(SOURCE)
    assert all(u.startswith("https://wd1.myworkdaysite.com/wday/cxs/acme/Careers") for u in calls)
    assert len(raw["jobPostings"]) == 3
    # only the multi-location posting in my search gets its page read
    assert raw["locations"] == {"/job/Dallas-TX/Commercial-Credit-Analyst_R-1": ["Dallas, TX", "Houston, TX"]}


def test_workday_falls_back_to_usual_address(monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "get_json", fake_board(calls, blocked_host="myworkdaysite.com"))
    monkeypatch.setattr(fetch, "WORKDAY_PAUSE", 0)
    raw = fetch.fetch_workday(SOURCE)
    assert len(raw["jobPostings"]) == 3
    assert calls[-1].startswith("https://acme.wd1.myworkdayjobs.com/")


def test_one_failed_source_does_not_stop_the_run(monkeypatch, tmp_path):
    ok = {"name": "good", "employer": "Good", "ats": "greenhouse", "slug": "good"}
    bad = dict(SOURCE, name="bad")
    monkeypatch.setitem(fetch.FETCHERS, "greenhouse",
                        lambda s: {"jobs": [{"id": 1, "title": "Credit Analyst", "absolute_url": "https://x/1"}]})
    monkeypatch.setitem(fetch.FETCHERS, "workday", lambda s: (_ for _ in ()).throw(fetch.RateLimited("HTTP 429")))
    info = fetch.run([ok, bad], raw_dir=tmp_path)
    results = {r["name"]: r for r in info["sources"]}
    assert results["good"]["ok"] and not results["bad"]["ok"]
    day = info["date"]
    assert (tmp_path / day / "good.json.gz").exists()
    assert not (tmp_path / day / "bad.json.gz").exists()
