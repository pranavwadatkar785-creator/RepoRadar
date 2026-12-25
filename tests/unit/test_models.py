import asyncio
import json
from pathlib import Path

from reporadar.client import GitHubClient
from reporadar.models import Issue, Repository  # pyright: ignore[reportMissingImports]

# def test_repository_model():
#     repository = Repository(
#         id=123456,
#         name="cpython",
#         full_name="python/cpython",
#         description=None,
#         html_url="https://github.com/python/cpython",
#         stargazers_count=70000,
#         forks_count=35000,
#         language="Python",
#         private=False,
#         default_branch="main",
#     )

#     assert repository.name == "cpython"
#     assert repository.description is None
#     assert repository.stargazers_count == 70000

# data = data = {
#     "id": 123456,
#     "name": "cpython",
#     "full_name": "python/cpython",
#     "description": None,
#     "html_url": "https://github.com/python/cpython",
#     "stargazers_count": 70000,
#     "forks_count": 35000,
#     "language": "Python",
#     "private": False,
#     "default_branch": "main",
# }

def test_repository_from_dict():
    fixture_path = Path(__file__).parents[1] / "fixtures" / "repository.json"

    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file)

    repository = Repository.from_dict(data)

    assert isinstance(repository, Repository)
    assert repository.name == data["name"]
    assert repository.full_name == data["full_name"]
    assert repository.stargazers_count == data["stargazers_count"]
    assert repository.forks_count == data["forks_count"]
    

# in_data = data.copy()
# in_data.pop("name")

# def test_repository_missing_value():

#     with pytest.raises(KeyError) as excinfo:
#         Repository.from_dict(in_data)
#     assert "name" in str(excinfo.value)


def test_issue_from_dict():
    fixture_path = Path(__file__).parents[1] / "fixtures" / "issues.json"
    
    with fixture_path.open(encoding="utf-8") as file:
        data = json.load(file)
    
    issue = Issue.from_dict(data)

    assert isinstance(issue, Issue)
    assert issue.title == data['title']
    assert issue.number == data['number']
    assert issue.author == data['user']['login']
    assert issue.labels == [label["name"] for label in data["labels"]]


async def main():
    async with GitHubClient() as client:
        print("Client created:", client._client.is_closed)

    print("Client closed:", client._client.is_closed)


asyncio.run(main())