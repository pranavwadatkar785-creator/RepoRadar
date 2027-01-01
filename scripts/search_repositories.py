import asyncio

from pathlib import Path
from reporadar.client import GitHubClient


async def main() -> None:
    async with GitHubClient() as client:
        result = await client.search_repositories(
            query="language:Python stars:>1000 topic:machine-learning",
            sort="stars",
            order="desc",
            per_page=100,
            max_pages=None,
        )
        print("=" * 50)
        
        for i, repo in enumerate(result.repositories, start=1):
            print(i)
            print(f"Repository: {repo.full_name}")
            print(f"Stars: {repo.stargazers_count}")
            print(f"Language: {repo.language}")
            print(f"URL: {repo.html_url}")
            print("-" * 50)

        print(f"Total matching repositories: {result.total_count}")
        print(f"Incomplete result: {result.incomplete_results}")

if __name__ == "__main__":
    asyncio.run(main())