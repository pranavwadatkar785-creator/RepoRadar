from dataclasses import dataclass

from reporadar.models import Repository


@dataclass
class RepositoryFilters:
    language: str | None = None
    min_stars: int | None = None
    max_stars: int | None = None
    min_forks: int | None = None
    exclude_archived: bool = True

    def __post_init__(self) -> None:
        if self.language is not None:
            self.language = self.language.strip()
            if not self.language:
                raise ValueError("Language cannot be empty.")
    
        if self.min_stars is not None:
            if self.min_stars < 0:
                raise ValueError("Min stars cannot be less than 0.")

        if self.min_stars is not None and self.max_stars is not None:
            if self.min_stars > self.max_stars:
                raise ValueError("Min Stars cannot be greater than Max Stars.")

        if self.max_stars is not None:
            if self.max_stars < 0:
                raise ValueError("Max Stars cannot be less than 0.")

        if self.min_forks is not None:
            if self.min_forks < 0:
                raise ValueError("Min Forks cannot be less than 0.")

def filter_repositories(
    repositories: list[Repository],
    filters: RepositoryFilters,
) -> list[Repository]:

    filtered: list[Repository] = []

    for repo in repositories:
        if filters.language is not None:
            if (
                repo.language is None
                or repo.language.casefold() != filters.language.casefold()
            ):
                continue

        if filters.min_stars is not None:
            if repo.stargazers_count < filters.min_stars:
                continue

        if filters.max_stars is not None:
            if repo.stargazers_count > filters.max_stars:
                continue

        if filters.min_forks is not None:
            if repo.forks_count < filters.min_forks:
                continue

        if filters.exclude_archived and repo.archived:
            continue

        filtered.append(repo)

    return filtered