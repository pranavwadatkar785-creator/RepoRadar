import asyncio
import os
import re
import time
from types import TracebackType

import httpx

from reporadar.exceptions import RateLimitExceeded
from reporadar.filters import RepositoryFilters, filter_repositories
from reporadar.models import Issue, Repository, RepositorySearchResult


class GitHubClient:
    def __init__(
        self,
        timeout: float = 10.0,
        max_rate_limit_wait: float = 60.0,
        max_retries: int = 2,
        github_token: str | None = None,
    ) -> None:
        if max_rate_limit_wait < 0:
            raise ValueError("max_rate_limit_wait cannot be negative")

        if max_retries < 0:
            raise ValueError("max_retries cannot be negative")

        if timeout <= 0:
            raise ValueError("timeout must be positive")

        if github_token is not None and not github_token.strip():
            raise ValueError("github_token cannot be empty")

        if github_token is None:
            github_token = os.getenv("GITHUB_TOKEN")

        headers = {
            "Accept": "application/vnd.github+json",
        }

        if github_token:
            headers["Authorization"] = f"Bearer {github_token}"

        self._client = httpx.AsyncClient(
            base_url="https://api.github.com",
            timeout=timeout,
            headers=headers,
        )

        self._max_rate_limit_wait = max_rate_limit_wait
        self._max_retries = max_retries

    async def __aenter__(self) -> "GitHubClient":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self._client.aclose()

    async def _request(
        self, url: str, params: dict[str, str | int] | None = None
    ) -> httpx.Response:
        for attempt in range(self._max_retries + 1):
            response = await self._client.get(url, params=params)

            if not is_rate_limited(response):
                response.raise_for_status()
                return response

            retry_after = get_retry_delay(response)

            if retry_after is None:
                raise RateLimitExceeded(retry_after)

            if retry_after > self._max_rate_limit_wait:
                raise RateLimitExceeded(retry_after)

            if attempt == self._max_retries:
                raise RateLimitExceeded(retry_after)

            await asyncio.sleep(retry_after)

        raise RuntimeError("Unexpected request retry state")

    async def get_repository(self, owner: str, name: str) -> "Repository":
        response = await self._request(f"/repos/{owner}/{name}")

        data = response.json()
        return Repository.from_dict(data)

    async def search_repositories(
            self,
            query: str,
            sort: str = "stars",
            order: str = "desc",
            per_page: int = 30,
            max_pages: int | None = None,
            filters: RepositoryFilters | None = None,
    ) -> RepositorySearchResult:
        if not 1 <= per_page <= 100:
            raise ValueError("per_page must be between 1 and 100")

        if max_pages is not None and max_pages < 1:
            raise ValueError("max_pages must be at least 1")
        
        params: dict[str, str | int] = {
                    "q":query,
                    "sort": sort,
                    "order": order,
                    "per_page": per_page,
                    "page": 1,
        }
        response = await self._request(
                        "/search/repositories",
                        params=params,
        )

        data = response.json()
        items = data["items"]

        total_count = data["total_count"]
        incomplete_results = data["incomplete_results"]
        
        available_results = min(total_count, 1000)

        required_pages = (
            available_results + per_page - 1
        ) // per_page
        pages_to_fetch = (
            required_pages
            if max_pages is None
            else min(max_pages, required_pages)
        )

        repositories = [
            Repository.from_dict(item)
            for item in items
        ]

        if len(items) < per_page:
            if filters is not None:
                repositories = filter_repositories(repositories, filters)
            return RepositorySearchResult(
                repositories=repositories,
                total_count=total_count,
                incomplete_results=incomplete_results,
            )

        for page in range(2, pages_to_fetch + 1):
            params = {
                "q": query,
                "sort": sort,
                "order": order,
                "per_page": per_page,
                "page": page,
            }

            response = await self._request(
                "/search/repositories",
                params=params,
            )

            data = response.json()
            items = data["items"]

            incomplete_results = (
                incomplete_results or data["incomplete_results"]
            )

            repositories.extend(
                Repository.from_dict(item)
                for item in items
            )

            if len(items) < per_page:
                break

        if filters is not None:
           repositories = filter_repositories(repositories, filters)
        return RepositorySearchResult(
            repositories=repositories,
            total_count=total_count,
            incomplete_results=incomplete_results,
        )

    async def get_issues(self, owner: str, name: str) -> list[Issue]:
        url: str | None = f"/repos/{owner}/{name}/issues"
        params: dict[str, str | int] | None = {"state": "open", "per_page": 10}
        all_issues: list[Issue] = []
        while url:
            response = await self._request(url, params=params)
            issues = response.json()
            actual_issues = [
                Issue.from_dict(issue)
                for issue in issues
                if "pull_request" not in issue
            ]
            all_issues.extend(actual_issues)
            url = get_next_url(response.headers.get("Link"))
            params = None
        return all_issues

def get_next_url(link_header: str | None) -> str | None:
    if not link_header:
        return None

    pattern = r'<([^>]*)>\s*;\s*rel="next"'
    match = re.search(pattern, link_header)

    if match:
        return match.group(1)

    return None


def is_rate_limited(response: httpx.Response) -> bool:
    remaining = response.headers.get("X-RateLimit-Remaining")
    return response.status_code == 403 and remaining == "0"


def get_retry_delay(response: httpx.Response) -> float | None:
    reset_timestamp = response.headers.get("X-RateLimit-Reset")
    if reset_timestamp is None:
        return None

    try:
        return max(0.0, float(reset_timestamp) - time.time())
    except ValueError:
        return None
