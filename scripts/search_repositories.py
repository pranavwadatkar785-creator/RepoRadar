import asyncio

from reporadar.client import GitHubClient
from reporadar.filters import RepositoryFilters


async def main() -> None:
    async with GitHubClient() as client:
        filters = RepositoryFilters(
            language="Python",
            min_stars=10000,
            exclude_archived=True,
        )
        result = await client.search_repositories(
            query="language:Python stars:>1000 topic:machine-learning",
            sort="stars",
            order="desc",
            per_page=100,
            max_pages=None,
            filters=filters,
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
        print(f"Repositories after filtering: {len(result.repositories)}")
        print(f"Incomplete result: {result.incomplete_results}")

if __name__ == "__main__":
    asyncio.run(main())