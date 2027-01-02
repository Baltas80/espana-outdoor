#!/usr/bin/env python3
"""Preserve the previous public route index without rebuilding the app."""
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

URL = "https://espanaoutdoor.es/data/routes-catalog.json"
MAX_BYTES = 20 * 1024 * 1024
MIN_LIVE_ROUTES = 4588  # verified public snapshot, 2027-01-01
LEGACY_SHA256 = 'dabfef27f7bb398dc5b2bbccb2bed5a5f48f4904c17062599f7482c1199a2436'  # before and after cutover, identical bytes

def read_index(path, minimum=MIN_LIVE_ROUTES, *, expected_sha256=LEGACY_SHA256):
    path = Path(path)
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Previous route catalog exceeds size limit")
    raw = path.read_bytes()
    if expected_sha256 is not None and hashlib.sha256(raw).hexdigest() != expected_sha256:
        raise ValueError("Previous route catalog byte integrity check failed")
    payload = json.loads(raw.decode("utf-8-sig"))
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
