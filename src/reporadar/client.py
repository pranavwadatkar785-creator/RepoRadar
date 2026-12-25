from types import TracebackType

import httpx

from reporadar.models import Issue, Repository


class GitHubClient:

    def __init__(self, timeout: float=10.0) -> None: #create a http client
        self._client = httpx.AsyncClient(
            base_url="https://api.github.com",
            timeout=timeout,
            headers={
                'Accept': 'application/vnd.github+json'
            },
        )

    async def __aenter__(self) -> 'GitHubClient':
        return self

    async def __aexit__(self, exc_type: type[BaseException] | None, 
                        exc: BaseException | None, tb: TracebackType | None,) -> None:
        await self._client.aclose()

    async def get_repository(self, owner: str, name: str) -> "Repository":
        reponse = await self._client.get(f"/repos/{owner}/{name}")

        reponse.raise_for_status()
        data = reponse.json()
        return Repository.from_dict(data)

    async def get_issues(self, owner: str, name: str) -> list[Issue]:
        iresponse = await self._client.get(
                        f'repos/{owner}/{name}/issues',
                        params={
                        "state": "open",
                        "per_page": 10,
                    },)

        iresponse.raise_for_status()
        issues = iresponse.json()

        print('----------------------') #Necessary
        print("Total items:", len(issues))
        print("Items with pull_request key:", sum(
                 1 for issue in issues if "pull_request" in issue))
        
        actual_issues = [Issue.from_dict(issue) for issue in issues 
                         if "pull_request" not in issue]
        
        print("Actual issues:", len(actual_issues))
        for issue in actual_issues:
            print(issue.number, issue.title)
        return actual_issues

