import json

import httpx

response = httpx.get(
    "https://api.github.com/repos/python/cpython",
    timeout=10.0,
)
response.raise_for_status()

data = response.json()

with open("tests/fixtures/repository.json", "w", encoding="utf-8") as file:
    json.dump(data, file, indent=4)