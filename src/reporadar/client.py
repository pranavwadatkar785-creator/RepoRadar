import re
from types import TracebackType

import httpx

from reporadar.models import Issue, Repository


class GitHubClient:
    def __init__(self, timeout: float = 10.0) -> None:  # create a http client
        self._client = httpx.AsyncClient(
            base_url="https://api.github.com",
            timeout=timeout,
            headers={"Accept": "application/vnd.github+json"},
        )

    async def __aenter__(self) -> "GitHubClient":
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        await self._client.aclose()

    async def get_repository(self, owner: str, name: str) -> "Repository":
        response = await self._client.get(f"/repos/{owner}/{name}")

        response.raise_for_status()
        data = response.json()
        return Repository.from_dict(data)

    async def get_issues(self, owner: str, name: str) -> list[Issue]:
        url: str | None = f"/repos/{owner}/{name}/issues"
        params: dict[str, str | int] | None = {"state": "open", "per_page": 10}
        all_issues: list[Issue] = []
        while url:
            response = await self._client.get(url, params=params)
            response.raise_for_status()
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
