import asyncio

from reporadar.client import GitHubClient


async def main():
    async with GitHubClient() as client:
        repository = await client.get_repository("python", "cpython")
        issues = await client.get_issues("python", "cpython")


        print('----------------------') #Necessary 
        print("Repo Name:",repository.name)
        print("Stars:",repository.stargazers_count)

        print('----------------------') #Necessary
        print("Actual issues:", len(issues))
        for issue in issues:
            print(issue.number, issue.title)

if __name__ == "__main__":
    asyncio.run(main())