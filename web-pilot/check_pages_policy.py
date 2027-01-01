#!/usr/bin/env python3
"""Fail closed unless Pages allows only the intended web branch."""
import json
from urllib.request import urlopen, Request

API = "https://api.github.com/repos/Baltas80/espana-outdoor/environments/github-pages"
BRANCH = "web/pilot-2027"

def validate(environment, policies):
    policy = environment.get("deployment_branch_policy") or {}
    rules = policies.get("branch_policies", [])
    if (policy.get("custom_branch_policies") is not True
            or policy.get("protected_branches") is not False
            or policies.get("total_count") != 1
            or len(rules) != 1
            or rules[0].get("name") != BRANCH
            or rules[0].get("type") != "branch"):
        raise ValueError("Pages cutover blocked: allow only web/pilot-2027 in github-pages deployment branches.")

def get(url):
    with urlopen(Request(url, headers={"Accept":"application/vnd.github+json","User-Agent":"EspanaOutdoorWeb-Release"}),timeout=30) as response:
        return json.load(response)

if __name__ == "__main__":
    validate(get(API), get(API + "/deployment-branch-policies"))
    print("Pages branch policy verified")
