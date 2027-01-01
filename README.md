# RepoRadar

An asynchronous GitHub repository and issue explorer built with Python and HTTPX.

RepoRadar is a Python project focused on building a reliable, testable client for the GitHub REST API. It retrieves repository information and issues, converts API responses into structured Python objects, handles pagination, and implements automatic handling of GitHub's primary API rate limits.

The project is being developed with an emphasis on practical Python engineering, asynchronous programming, testing, error handling, and production-quality code.

## Current Features

- Asynchronous GitHub REST API client using HTTPX.
- Repository information retrieval.
- GitHub issue retrieval.
- Structured repository and issue models using Python dataclasses.
- JSON response conversion into Python objects.
- Filtering pull requests from issue results.
- Automatic pagination using GitHub's `Link` response header.
- Primary GitHub API rate-limit detection.
- Automatic retries after primary rate-limit responses.
- Configurable retry count and maximum waiting time.
- Custom exceptions for rate-limit failures.
- Unit testing with pytest and mocked HTTP requests using RESPX.
- Type checking with mypy and code quality checks using Ruff.

## Project Structure

```text
RepoRadar/
│
├── src/
│   └── reporadar/
│       ├── __init__.py
│       ├── client.py
│       ├── exceptions.py
│       └── models.py
│
├── tests/
│   ├── fixtures/
│   │   ├── repository.json
│   │   └── issues.json
│   │
│   └── unit/
│       ├── test_client.py
│       ├── test_exceptions.py
│       └── test_models.py
│
├── scripts/
│   └── async_test.py
│
├── fetch_issues.py
├── pyproject.toml
├── .gitignore
└── README.md
```

## Implementation Details

### 1. Data Models

RepoRadar uses Python dataclasses to represent GitHub API resources.

The `Repository` model stores repository information, including:

- Repository ID and name.
- Full repository name.
- Description.
- HTML URL.
- Star and fork counts.
- Primary programming language.
- Visibility status.
- Default branch.

The `Issue` model stores issue information, including:

- Issue ID and number.
- Title and description.
- Open or closed state.
- HTML URL.
- Comment count.
- Creation and update timestamps.
- Author information.
- Labels.

Both models provide a `from_dict()` method to convert GitHub API JSON dictionaries into structured Python objects.

### 2. Asynchronous GitHub API Client

The `GitHubClient` class uses `httpx.AsyncClient` to communicate with the GitHub REST API.

It implements asynchronous context management to ensure that the underlying HTTP client is properly closed after use.

The client currently supports:

- `get_repository(owner, name)` to retrieve repository details.
- `get_issues(owner, name)` to retrieve repository issues.

Both methods use a shared internal `_request()` method to perform HTTP requests and centralize request handling.

### 3. GitHub Issue Pagination

GitHub limits the number of resources returned in a single API response.

RepoRadar handles pagination by reading the `Link` response header and extracting the URL associated with `rel="next"`.

The issue retrieval workflow:

1. Sends the initial request with the configured query parameters.
2. Parses the returned issue data.
3. Converts issue dictionaries into `Issue` objects.
4. Excludes pull requests from the issue results.
5. Extracts the next-page URL from the response headers.
6. Continues requesting pages until no next-page URL is available.
7. Returns the collected issues as a single list.

This allows the client to retrieve issues across multiple API response pages instead of stopping at the first page.

### 4. GitHub API Rate Limit Handling

RepoRadar implements automatic handling of GitHub's primary API rate limits through the shared asynchronous `_request()` method.

**Rate-limit detection**

The `is_rate_limited()` helper checks whether the response has:

- HTTP status code `403`.
- `X-RateLimit-Remaining` header equal to `"0"`.

**Retry-delay calculation**

The `get_retry_delay()` helper reads the `X-RateLimit-Reset` header and calculates the remaining waiting time using the current Unix timestamp.

**Configurable retry behaviour**

The `GitHubClient` constructor supports:

- `max_rate_limit_wait`: Maximum time the client is willing to wait before retrying.
- `max_retries`: Maximum number of retry attempts after the initial request.

**Automatic retry workflow**

When a primary rate limit is detected:

1. The client calculates the required waiting time.
2. It checks whether the waiting time is within the configured limit.
3. It checks whether retry attempts remain.
4. It waits asynchronously using `asyncio.sleep()`.
5. It retries the original request.

If the reset time is unavailable, the waiting time exceeds the configured limit, or retry attempts are exhausted, the client raises the custom `RateLimitExceeded` exception.

Rate-limit handling is centralized in `_request()`, so both repository and issue requests use the same logic.

## Installation

Clone the repository:

```bash
git clone https://github.com/pranavwadatkar785-creator/RepoRadar.git
cd RepoRadar
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the project with development dependencies:

```bash
pip install -e ".[dev]"
```

## Usage

The GitHub client can be used asynchronously with Python's `asyncio` module.

Example:

```python
import asyncio

from reporadar.client import GitHubClient


async def main() -> None:
    async with GitHubClient() as client:
        repository = await client.get_repository(
            "python",
            "cpython",
        )

        print(f"Repository: {repository.full_name}")
        print(f"Stars: {repository.stargazers_count}")
        print(f"Language: {repository.language}")

        issues = await client.get_issues(
            "python",
            "cpython",
        )

        print(f"Total issues retrieved: {len(issues)}")

        for issue in issues:
            print(f"#{issue.number}: {issue.title}")


if __name__ == "__main__":
    asyncio.run(main())
```

## Testing and Code Quality

RepoRadar uses the following development tools:

| Tool | Purpose |
|---|---|
| pytest | Unit testing |
| RESPX | Mocking HTTPX requests |
| unittest.mock | Mocking functions and asynchronous operations |
| Ruff | Linting and code quality |
| mypy | Static type checking |

Run the complete test suite:

```bash
pytest -v
```

Run Ruff:

```bash
ruff check .
```

Run mypy:

```bash
mypy src
```

Check Git whitespace errors:

```bash
git diff --check
```

The current test suite contains 19 passing tests covering models, API requests, pagination, rate-limit detection, retry-delay calculation, retry behaviour, and custom exceptions.

## Development Roadmap

### Phase 1: Data Modelling and Validation
<ins>Core implementation completed</ins>

- [x] Understand GitHub API JSON responses.
- [x] Convert dictionaries into Python objects.
- [x] Model repositories and issues.
- [x] Handle optional fields.
- [x] Test model conversion and validation.

### Phase 2: HTTP Client Engineering
<ins>Core implementation completed; further improvements planned</ins>

- [x] HTTP fundamentals.
- [x] HTTPX asynchronous client.
- [x] Async/await and context managers.
- [x] GitHub REST API requests.
- [ ] GitHub API authentication and token management.

### Phase 3: Error Handling and Testing
<ins>Core implementation completed; further improvements planned</ins>

- [x] Custom exceptions.
- [x] HTTP status-code handling.
- [x] Configurable primary rate-limit retries.
- [x] Mock API requests using RESPX.
- [x] Unit tests.
- [ ] Broader timeout and network-error handling.
- [ ] More integration tests.

### Phase 4: GitHub API Features
<ins>Core repository and issue retrieval implemented</ins>

- [x] Fetch repository details.
- [x] Fetch repository issues.
- [x] Filter pull requests from issue results.
- [x] Pagination.
- [x] Primary rate-limit handling.
- [x] Search repositories.
- [ ] Dedicated pull-request retrieval.
- [ ] Additional API filters.

### Phase 5: Production-Quality Engineering
<ins>In progress</ins>

- [x] Type checking with mypy.
- [x] Code quality checks with Ruff.
- [x] Asynchronous client architecture.
- [x] Unit testing.
- [ ] Structured logging.
- [ ] Continuous integration with GitHub Actions.
- [ ] Expanded documentation and integration testing.

### Phase 6: Make RepoRadar Usable
<ins>Planned</ins>

- [ ] Command-line interface.
- [ ] Search filters and sorting.
- [ ] Export results to JSON.
- [ ] Usage examples and complete documentation.

## Technologies Used

- Python 3.11+
- HTTPX
- pytest
- RESPX
- Ruff
- mypy
- Git and GitHub

## Project Goal

RepoRadar is being developed as a practical Python engineering project to build experience with asynchronous programming, API integration, software testing, error handling, and collaborative open-source development.

The long-term goal is to evolve it from a basic GitHub API client into a reliable repository exploration tool.
