class RateLimitExceeded(Exception):
    def __init__(self, retry_after: float | None) -> None:
        self.retry_after = retry_after
        message = (
            f"GitHub API rate limit exceeded. Retry after {retry_after:g} seconds."
            if retry_after is not None
            else "GitHub API rate limit exceeded. Retry time unavailable."
        )

        super().__init__(message)
