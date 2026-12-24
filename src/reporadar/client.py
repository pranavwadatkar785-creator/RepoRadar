import httpx

try:
    response = httpx.get(
        "https://api.github.com/repos/python/hehe",
        timeout=10.0,
    )
    response.raise_for_status()
except httpx.HTTPStatusError as exc:
    print(type(exc).__name__)
    print(exc.response.status_code)
    print(exc.request.url)
    print(exc.response.text)

# response.raise_for_status()
# data = response.json()
# print(data['name'])
# print(data['stargazers_count'])
# print(response.headers['content-type'])