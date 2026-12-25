import json

import httpx

response = httpx.get(
    "https://api.github.com/repos/python/cpython/issues",
    params={
        "state": 'open',
        'per_page': 10,
    },
    headers={
        'Accept': "application/vnd.github+json"
    },
    timeout=10.0
)

response.raise_for_status()

issues = response.json()

issue = next(
    item for item in issues if "pull_request" not in item
)

with open("tests/fixtures/issues.json", "w", encoding="utf-8") as file:
    json.dump(issue, file, indent=4)

print("Issue fixture saved.")
print(issue["title"])