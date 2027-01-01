#!/usr/bin/env python3
"""Preserve the previous public route index without rebuilding the app."""
import json
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://espanaoutdoor.es/data/routes-catalog.json"
MAX_BYTES = 20 * 1024 * 1024
MIN_LIVE_ROUTES = 4588  # verified public snapshot, 2027-01-01

def read_index(path, minimum=MIN_LIVE_ROUTES):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Previous route catalog exceeds size limit")
    payload = json.loads(path.read_text(encoding="utf-8-sig"))
    routes = payload.get("routes", [])
    ids = set()
    for item in routes:
        if not isinstance(item, dict):
            raise ValueError("Invalid route")
        key = item.get("id")
        if not isinstance(key, str) or not key or key in ids or not (item.get("name") or item.get("code")):
            raise ValueError("Missing or repeated route identifier")
        ids.add(key)
    if len(ids) < minimum:
        raise ValueError("Previous route catalog is incomplete")
    if not isinstance(payload.get("sources"), list) or not payload["sources"]:
        raise ValueError("Previous route catalog has no source attribution")
    return payload

def fetch(path):
    with urlopen(Request(URL, headers={"User-Agent":"EspanaOutdoorWeb-Release"}),timeout=45) as response:
        if response.geturl() != URL:
            raise ValueError("Unexpected route catalog location")
        data = response.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("Previous route catalog exceeds size limit")
    path = Path(path)
    path.write_bytes(data)
    payload = read_index(path)
    print("Preserved route IDs:", len(payload["routes"]))

if __name__ == "__main__":
    import sys
    fetch(sys.argv[1])
