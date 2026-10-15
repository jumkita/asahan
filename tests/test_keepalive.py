import pytest

from morning_news import keepalive
from morning_news.keepalive import (
    INACTIVITY_DISABLE_DAYS,
    SECONDS_PER_DAY,
    STALE_DAYS,
    commit_age_days,
    decide_keepalive,
    should_record_activity,
)


def test_skip_when_last_commit_is_newer_than_stale_days():
    last = 1_700_000_000
    now = last + (STALE_DAYS - 1) * SECONDS_PER_DAY
    assert commit_age_days(last, now) == STALE_DAYS - 1
    assert should_record_activity(last, now) is False
    assert decide_keepalive(last, now) == "skip"


def test_record_when_last_commit_reaches_stale_days():
    last = 1_700_000_000
    now = last + STALE_DAYS * SECONDS_PER_DAY
    assert should_record_activity(last, now) is True
    assert decide_keepalive(last, now) == "record"


def test_clock_skew_does_not_record_activity():
    last = 1_700_000_000
    assert commit_age_days(last, last - 60) == 0
    assert decide_keepalive(last, last - 60) == "skip"


def test_cli_prints_record_when_commit_is_stale(monkeypatch, capsys):
    last = 1_700_000_000
    now = last + STALE_DAYS * SECONDS_PER_DAY
    monkeypatch.setattr(
        "sys.argv",
        [
            "keepalive",
            "--last-commit-epoch",
            str(last),
            "--now-epoch",
            str(now),
        ],
    )
    keepalive.main()
    assert capsys.readouterr().out.strip() == "record"


def test_stale_days_must_stay_inside_github_disable_window():
    last = 1_700_000_000
    now = last + INACTIVITY_DISABLE_DAYS * SECONDS_PER_DAY
    with pytest.raises(ValueError):
        should_record_activity(last, now, stale_days=INACTIVITY_DISABLE_DAYS)
    with pytest.raises(ValueError):
        should_record_activity(last, now, stale_days=0)
