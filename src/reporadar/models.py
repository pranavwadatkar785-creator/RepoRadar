from dataclasses import dataclass
from typing import Any


@dataclass
class Repository:
    """Represent a GitHub repository."""
    id: int
    name: str
    full_name: str
    description: str | None
    html_url: str
    stargazers_count: int
    forks_count: int
    language: str | None
    private: bool
    default_branch: str
    archived: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Repository":
        return cls(
            id=data["id"],
            name=data["name"],
            full_name=data["full_name"],
            description=data["description"],
            html_url=data["html_url"],
            stargazers_count=data["stargazers_count"],
            forks_count=data["forks_count"],
            language=data["language"],
            private=data["private"],
            default_branch=data["default_branch"],
            archived=data["archived"]
        )

@dataclass
class RepositorySearchResult:
    """Represent the result of repository search result."""

    repositories: list[Repository]
    total_count: int
    incomplete_results: bool

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RepositorySearchResult":
        return cls(
            repositories=[
                Repository.from_dict(item) for item in data["items"]
            ],
            total_count = data["total_count"],
            incomplete_results = data["incomplete_results"],
        )

@dataclass
class Issue:
    id: int
    number: int
    title: str
    body: str | None
    state: str
    html_url: str
    comments: int
    created_at: str
    updated_at: str
    author: str
    labels: list[str]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Issue":
        return cls(
            id=data["id"],
            number=data["number"],
            title=data["title"],
            body=data["body"],
            state=data["state"],
            html_url=data["html_url"],
            comments=data["comments"],
            created_at=data["created_at"],
            updated_at=data["updated_at"],
            author=data["user"]["login"],
            labels=[label["name"] for label in data["labels"]]
        )