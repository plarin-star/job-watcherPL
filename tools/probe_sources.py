"""Fetch only the boards that are new (temporary branch)."""
import sys
sys.path.insert(0, ".")
from watcher import fetch
from watcher.sources import SOURCES
OLD = set("bridgepoint stephens fireclay pipersandler stout houlihanlokey williamblair lincolninternational baird raymondjames dadavidson capstone harriswilliams briley deloitte moelis lazard umb commerce fnbo intrust securitybankkc nbkc simmons sunflower bokf southstate pinnacle firsthorizon townebank regions fifththird huntington keybank truist pnc rbccm bmo usbank wellsfargo bankofamerica capitalone ally jpmorgan".split())
fetch.run([s for s in SOURCES if s["name"] not in OLD])
