import pytest

from reporadar.exceptions import RateLimitExceeded


def test_rate_limit_exceeded():
    retry_after = 300
    with pytest.raises(RateLimitExceeded) as excinfo:
        raise RateLimitExceeded(retry_after=retry_after)

    assert excinfo.value.retry_after == 300
    assert "300 seconds" in str(excinfo.value)
    assert isinstance(excinfo.value, Exception)