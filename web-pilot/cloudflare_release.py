#!/usr/bin/env python3
"""Build a public Cloudflare Pages release only from the authorized web branch."""
import argparse
import os
from pathlib import Path
import tempfile
import legacy_catalog
import release

def cloudflare_environment(env):
    if env.get("CF_PAGES") != "1" or env.get("CF_PAGES_BRANCH") != "web/pilot-2027":
        raise ValueError("Only the authorized Cloudflare Pages web branch may publish")
    if env.get("EO_CF_PRODUCTION_APPROVED") != "yes":
        raise ValueError("Cloudflare public release not approved")
    return dict(env, EO_HOST_PROVIDER="cloudflare")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="cf-stage")
    args = parser.parse_args()
    env = cloudflare_environment(os.environ)
    release.load_config(env)  # Fail closed before any network fetch.
    with tempfile.TemporaryDirectory(prefix="eo-cf-release-") as tmp:
        catalog = Path(tmp)/"routes.json"
        legacy_catalog.fetch(catalog)
        release.release(args.output, env, legacy_catalog_path=catalog)

if __name__ == "__main__":
    main()
