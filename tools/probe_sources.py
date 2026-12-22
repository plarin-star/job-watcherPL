import json,sys
sys.path.insert(0,'.')
from watcher import fetch
from watcher.sources import SOURCES
from watcher.normalize import convert
from watcher.title_rule import fields
from watcher.cities import city_matches
from concurrent.futures import ThreadPoolExecutor
NEW=set("bridgepoint stephens fireclay texascapital pipersandler stout moelis lazard umb commerce fnbo intrust securitybankkc nbkc simmons happystate susser thirdcoast prosperity sunflower frost bokf amegy southstate pinnacle firsthorizon townebank".split())
def one(s):
    try:
        raw=fetch.FETCHERS[s["ats"]](s)
        rows=convert(raw,s,"2026-12-22")
        hit=[(r["title"],r["location"],r["posted_date"],r["url"]) for r in rows if fields(r["title"]) and city_matches(r["location"])]
        near=[(r["title"],r["location"]) for r in rows if fields(r["title"]) and not city_matches(r["location"])]
        first=raw if isinstance(raw,list) else next((v for v in raw.values() if isinstance(v,list)),[])
        return {"n":s["name"],"count":len(rows),"city":sum(bool(city_matches(r["location"])) for r in rows),"hits":hit,"near":near[:6],"sample":[list(r.values())[3:] for r in rows[:2]],"raw":json.dumps(first[:1])[:1500] if s["ats"] in("adp","phenom","peopleadmin","successfactors") else ""}
    except Exception as e: return {"n":s["name"],"error":repr(e)[:300]}
S=[s for s in SOURCES if s["name"] in NEW]
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(one,S): print("SCOUT "+json.dumps(r),flush=True)
