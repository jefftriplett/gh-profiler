"""Tests for profile data fetching utilities."""

import pytest

from gh_profiler.utils import profile_utils
from gh_profiler.utils.infra_utils import CommandResult


def test_ensure_gh_exits_when_not_authenticated(monkeypatch):
    """A failed gh auth status should stop before API calls are made."""

    monkeypatch.setattr(profile_utils.infra_utils, "run_cmd", lambda cmd: "gh version 2")
    monkeypatch.setattr(
        profile_utils.infra_utils,
        "run_cmd_result",
        lambda cmd: CommandResult(
            stdout="",
            stderr="X Failed to log in to github.com account example",
            returncode=1,
        ),
    )

    with pytest.raises(SystemExit) as exc_info:
        profile_utils.ensure_gh()

    msg = str(exc_info.value)
    assert "not authenticated for github.com" in msg
    assert "gh auth login -h github.com" in msg
    assert "Failed to log in to github.com" in msg


def test_ensure_gh_allows_authenticated_github_cli(monkeypatch):
    """An authenticated gh CLI should pass the preflight check."""

    monkeypatch.setattr(profile_utils.infra_utils, "run_cmd", lambda cmd: "gh version 2")
    monkeypatch.setattr(
        profile_utils.infra_utils,
        "run_cmd_result",
        lambda cmd: CommandResult(
            stdout="Logged in to github.com account example",
            stderr="",
            returncode=0,
        ),
    )

    profile_utils.ensure_gh()


def test_parse_pr_activity_exits_cleanly_for_api_error_response():
    """GraphQL error responses should not raise KeyError."""

    with pytest.raises(SystemExit) as exc_info:
        profile_utils._parse_pr_activity('{"message": "Bad credentials"}')

    assert "Couldn't get recent PR activity" in str(exc_info.value)
