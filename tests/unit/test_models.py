import pytest # type: ignore

from reporadar.models import Repository # pyright: ignore[reportMissingImports]


def test_repository_model():
    repository = Repository(
        id=123456,
        name="cpython",
        full_name="python/cpython",
        description=None,
        html_url="https://github.com/python/cpython",
        stargazers_count=70000,
        forks_count=35000,
        language="Python",
        private=False,
        default_branch="main",
    )

    assert repository.name == "cpython"
    assert repository.description is None
    assert repository.stargazers_count == 70000

data = data = {
    "id": 123456,
    "name": "cpython",
    "full_name": "python/cpython",
    "description": None,
    "html_url": "https://github.com/python/cpython",
    "stargazers_count": 70000,
    "forks_count": 35000,
    "language": "Python",
    "private": False,
    "default_branch": "main",
}

def test_repository_from_dict():
    repository = Repository.from_dict(data)

    assert isinstance(repository, Repository)
    assert repository.name == "cpython"
    assert repository.description is None
    assert repository.stargazers_count == 70000
    assert repository.default_branch == "main"

in_data = data.copy()
in_data.pop("name")

def test_repository_missing_value():

    with pytest.raises(KeyError) as excinfo:
        Repository.from_dict(in_data)
    assert "name" in str(excinfo.value)