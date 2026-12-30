import json
from pathlib import Path

import httpx
import pytest
import respx

from unittest.mock import AsyncMock,patch
from reporadar.client import GitHubClient,is_rate_limited,get_retry_delay,get_next_url
from reporadar.models import Issue, Repository


@respx.mock
async def test_get_repository():
    # load fixture data
    fixture_path = Path(__file__).parents[1] / "fixtures" / "repository.json"
    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file)

    route = respx.get(  # Register mocked Get route
        "https://api.github.com/repos/python/cpython"
    )

    route.mock(  # configure fake HTTP response
        return_value=httpx.Response(200, json=data)
    )

    async with GitHubClient() as client:
        repository = await client.get_repository("python", "cpython")

        assert route.called
        assert isinstance(repository, Repository)
        assert repository.name == "cpython"
        assert repository.full_name == "python/cpython"


@respx.mock
async def test_get_issues():
    # load fixture data
    fixture_path = Path(__file__).parents[1] / "fixtures" / "issues.json"
    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file)

    pull_request = data.copy()
    pull_request["pull_request"] = {"url": "https://api.github.com/example"}
    second_issue = data.copy()
    second_issue["id"] = data["id"] + 1
    second_issue["number"] = data["number"] + 1

    route = respx.get(  # Register mocked Get route
        "https://api.github.com/repos/python/cpython/issues"
    )

    route.mock(  # configure fake HTTP response
        return_value=httpx.Response(200, json=[data, pull_request, second_issue])
    )

    async with GitHubClient() as client:
        issues = await client.get_issues("python", "cpython")

        assert route.called
        assert isinstance(issues, list)
        assert len(issues) == 2
        assert all(isinstance(issue, Issue) for issue in issues)
        assert issues[0].number == data["number"]
        assert issues[1].number == second_issue["number"]


@respx.mock
async def test_get_repository_not_found():
    route = respx.get("https://api.github.com/repos/python/nonexistent")
    route.mock(
        return_value=httpx.Response(
            404,
            json={"message": "Not Found"},
        )
    )

    async with GitHubClient() as client:
        with pytest.raises(httpx.HTTPStatusError) as excinfo:
            await client.get_repository("python", "nonexistent")

    assert route.called
    assert excinfo.value.response.status_code == 404


@respx.mock
async def test_get_issues_http_error():
    route = respx.get("https://api.github.com/repos/python/cpython/issues")
    route.mock(
        return_value=httpx.Response(
            500,
            json={"message": "Internal Server Error"},
        )
    )

    async with GitHubClient() as client:
        with pytest.raises(httpx.HTTPStatusError) as excinfo:
            await client.get_issues("python", "cpython")

    assert route.called
    assert excinfo.value.response.status_code == 500


@respx.mock
async def test_get_issues_pagination():
    fixture_path = Path(__file__).parents[1] / "fixtures" / "issues.json"

    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file)

    # Prepare page 1
    issue_1 = data.copy()
    issue_2 = data.copy()
    issue_2["id"] += 1
    issue_2["number"] += 1

    pull_request = data.copy()
    pull_request["id"] += 2
    pull_request["pull_request"] = {"url": "https://api.github.com/example"}

    # Prepare page 2
    issue_3 = data.copy()
    issue_3["id"] += 3
    issue_3["number"] += 3

    issue_4 = data.copy()
    issue_4["id"] += 4
    issue_4["number"] += 4

    next_url = (
        "https://api.github.com/repositories/81598961/issues"
        "?state=open&per_page=10&after=test-cursor&page=2"
    )

    # Mock first page
    first_page = respx.get("https://api.github.com/repos/python/cpython/issues")
    first_page.mock(
        return_value=httpx.Response(
            200,
            json=[issue_1, issue_2, pull_request],
            headers={"Link": f'<{next_url}>; rel="next"'},
        )
    )

    # Mock second page
    second_page = respx.get(next_url)
    second_page.mock(
        return_value=httpx.Response(
            200,
            json=[issue_3, issue_4],
        )
    )

    async with GitHubClient() as client:
        issues = await client.get_issues("python", "cpython")

    assert first_page.called
    assert second_page.called
    assert first_page.call_count == 1
    assert second_page.call_count == 1
    assert len(issues) == 4
    assert [issue.number for issue in issues] == [
        issue_1["number"],
        issue_2["number"],
        issue_3["number"],
        issue_4["number"],
    ]

@respx.mock
async def test_is_rate_limited():
    response = httpx.Response(
        403,
        headers={"X-RateLimit-Remaining": "1"}
    )

    assert is_rate_limited(response) is False

@pytest.mark.parametrize(
    ("status_code", "remaining", "expected"),
    [
        (403, "0", True),
        (403, "100", False),
        (403, None, False),
        (200, "0", False),
        (429, "0", False),
    ],
)
def test_is_rate_limited(status_code, remaining, expected):
    headers = {}
    if remaining is not None:
        headers["X-RateLimit-Remaining"] = remaining

    response = httpx.Response(status_code, headers=headers)

    assert is_rate_limited(response) is expected

def test_get_retry_delay():
    response = httpx.Response(
        403,
        headers={"X-RateLimit-Reset": "1100"},
    )

    with patch("reporadar.client.time.time", return_value=1000):
        assert get_retry_delay(response) == 100

@pytest.mark.parametrize(
    ("status_code", "remaining", "expected"),
    [
        (403, "0", True),
        (403, "100", False),
        (403, None, False),
        (200, "0", False),
        (429, "0", False),
    ],
)
def test_is_rate_limited(status_code, remaining, expected):
    headers = {}

    if remaining is not None:
        headers["X-RateLimit-Remaining"] = remaining

    response = httpx.Response(status_code, headers=headers)

    assert is_rate_limited(response) is expected

def test_get_retry_delay():
    response = httpx.Response(
        403,
        headers={"X-RateLimit-Reset": "1100"},
    )

    with patch("reporadar.client.time.time", return_value=1000,) as mocked_time:
        assert get_retry_delay(response) == 100

@pytest.mark.parametrize(
    "reset_value",
    [None, "invalid"],
)
def test_get_retry_delay_unavailable(reset_value):
    headers = {}

    if reset_value is not None:
        headers["X-RateLimit-Reset"] = reset_value

    response = httpx.Response(403, headers=headers)

    assert get_retry_delay(response) is None


@respx.mock
@pytest.mark.asyncio
async def test_request_retries_after_rate_limit():

    route = respx.get(
        "https://api.github.com/repos/python/cpython/issues"
    ).mock(
        side_effect=[
            httpx.Response(
                403,
                headers={
                    "X-RateLimit-Remaining": "0",
                    "X-RateLimit-Reset": "1100",
                },
            ),
            httpx.Response(200, json=[]),
        ]
    )

    with patch(
        "reporadar.client.time.time",
        return_value=1000,
    ), patch(
        "reporadar.client.asyncio.sleep",
        new_callable=AsyncMock,
    ) as mocked_sleep:

        async with GitHubClient(max_rate_limit_wait=120) as client:
            response = await client._request(
                "/repos/python/cpython/issues",
                params={"state": "open", "per_page": 10},
            )

    assert response.status_code == 200
    assert route.call_count == 2
    mocked_sleep.assert_awaited_once_with(100)