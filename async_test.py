import asyncio

from reporadar.client import GitHubClient

# async def main():
#     owner = input('Enter owner')
#     repo = input('Enter repo name')
#     url = f'https://api.github.com/repos/{owner}/{repo}'
#     async with httpx.AsyncClient(timeout=10.0) as client:
#         repository = await client.get(url)
#         issues = await client.get(f'https://api.github.com/repos/{owner}/{repo}/issues',
#                                   params={
#                                             "state": "open",
#                                             "per_page": 10,
#                                         })

#         repository.raise_for_status()
#         rdata=repository.json()
#         print(rdata['name'])
#         print(rdata['stargazers_count'])

#         issues.raise_for_status()
#         idata=issues.json()
#         actual_issues = [
#             issue for issue in idata if 'pull_request' not in issue
#         ]
#         for issue in actual_issues:
#             print(issue['number'], issue['title'])


async def main():
    async with GitHubClient() as client:
        repository = await client.get_repository("python", "cpython")
        issues = await client.get_issues("python", "cpython")


        print('----------------------') #Necessary 
        print(repository)
        print("Repo Name:",repository.name)
        print("Stars:",repository.stargazers_count)

        print('----------------------') #Necessary
        for issue in issues:
            print("Issue Number:",issue.number,"\nIssue Title:", issue.title)     
            print('Author:', issue.author)     
            print('Labels:', issue.labels)     
                

if __name__ == "__main__":
    asyncio.run(main())