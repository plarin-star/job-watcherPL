"""Fetch only the boards that are new (temporary branch)."""
import sys
sys.path.insert(0, ".")
from watcher import fetch
from watcher.sources import SOURCES
OLD = {p.name[:-8] for p in __import__("pathlib").Path("data/raw/2026-12-21").glob("*.json.gz")}
fetch.run([s for s in SOURCES if s["name"] not in OLD])
