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

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Repository":
        return cls(
            id = data["id"],
            name = data["name"],
            full_name = data["full_name"],
            description = data["description"],
            html_url = data["html_url"],
            stargazers_count = data["stargazers_count"],
            forks_count = data["forks_count"],
            language = data["language"],
            private = data["private"],
            default_branch = data["default_branch"]

        )