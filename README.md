# RepoRadar

An asynchronous GitHub repository and issue explorer built with Python.

1. Phase 1: Data modelling and validation
   Current phase
   - Understand GitHub API JSON responses.
   - Convert dictionaries into Python objects.
   - Validate required and optional fields.
   - Handle malformed API responses.
   - Model repositories and issues.
2. Phase 2: HTTP client engineering
   - HTTP fundamentals.
   - HTTPX synchronous vs asynchronous clients.
   - Async/await and context managers.
   - GitHub REST API requests.
   - Authentication and headers.
3. Phase 3: Error handling and testing
   - Custom exceptions.
   - HTTP status codes.
   - Timeouts and retries.
   - Mocking API requests using respx.
   - Unit and integration tests.
4. Phase 4: GitHub API features
   - Search repositories.
   - Fetch repository details.
   - Fetch issues and pull requests.
   - Pagination.
   - Rate-limit handling.
5. Phase 5: Production-quality engineering
   - Logging.
   - Type checking with mypy.
   - Async testing.
   - Code quality and documentation.
   - CI/CD with GitHub Actions.
6. Phase 6: Make RepoRadar usable
   - CLI interface.
   - Search filters and sorting.
   - Export results to JSON.
   - README, examples and documentation.


## GitHub API Rate Limit Handling

The `GitHubClient` implements automatic handling of GitHub's primary API rate limits through a shared asynchronous `_request()` method.

### How it works

1. **Rate-limit detection:** The `is_rate_limited()` helper checks whether the response status is `403` and the `X-RateLimit-Remaining` header is `"0"`.
2. **Retry-delay calculation:** The `get_retry_delay()` helper reads `X-RateLimit-Reset` and calculates the remaining wait time using the current Unix timestamp.
3. **Retry configuration:** `GitHubClient` accepts `max_rate_limit_wait` and `max_retries` parameters to control how long it is willing to wait and how many retries it can perform.
4. **Automatic retry:** When a primary rate limit is detected, `_request()` waits asynchronously using `asyncio.sleep()` and retries the request.
5. **Custom exception:** If the reset time is unavailable, the required wait exceeds the configured limit, or all retries are exhausted, `RateLimitExceeded` is raised.

Both `get_repository()` and `get_issues()` use the shared `_request()` method, so rate-limit handling is centralized rather than duplicated across API methods.

### Testing

The rate-limit implementation is tested using `pytest`, `respx`, and `unittest.mock`. Tests cover rate-limit detection, retry-delay calculation, unavailable reset timestamps, automatic retries, and exception behavior without intentionally exhausting the real GitHub API quota.