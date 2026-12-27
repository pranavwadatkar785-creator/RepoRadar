import json
from pathlib import Path

import httpx
import pytest
import respx

from reporadar.client import GitHubClient
from reporadar.models import Issue, Repository


@respx.mock
async def test_get_repository():
    
    #load fixture data
    fixture_path = Path(__file__).parents[1] / "fixtures" / "repository.json"
    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file) 
        

    route = respx.get(  #Register mocked Get route
            'https://api.github.com/repos/python/cpython'
        )

    route.mock(  #configure fake HTTP response
            return_value=httpx.Response(
                200,
                json=data
            )
        )
    
    async with GitHubClient() as client:
        repository = await client.get_repository('python','cpython')

        assert route.called
        assert isinstance(repository,Repository)
        assert repository.name == 'cpython'
        assert repository.full_name == 'python/cpython'

@respx.mock
async def test_get_issues():
    #load fixture data
    fixture_path = Path(__file__).parents[1] / "fixtures" / "issues.json"
    with fixture_path.open(encoding='utf-8') as file:
        data = json.load(file)

    pull_request = data.copy()
    pull_request["pull_request"] = {"url": "https://api.github.com/example"}
    second_issue = data.copy()
    second_issue["id"] = data["id"] + 1
    second_issue["number"] = data["number"] + 1

    route = respx.get( #Register mocked Get route
        'https://api.github.com/repos/python/cpython/issues'
    )

    route.mock( #configure fake HTTP response
        return_value=httpx.Response(
            200,
            json=[data, pull_request, second_issue]
        )
    )

    async with GitHubClient() as client:
        issues = await client.get_issues('python', 'cpython')

        assert route.called
        assert isinstance(issues, list)
        assert len(issues) == 2
        assert all(isinstance(issue, Issue) for issue in issues)
        assert issues[0].number == data["number"]
        assert issues[1].number == second_issue["number"]

@respx.mock
async def test_get_repository_not_found():
    route = respx.get(
        "https://api.github.com/repos/python/nonexistent"
    )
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
    route = respx.get(
        "https://api.github.com/repos/python/cpython/issues"
    )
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