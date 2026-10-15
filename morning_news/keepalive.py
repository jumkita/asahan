"""公開リポジトリの schedule が無活動で止まらないようにする判定。"""

from __future__ import annotations

import argparse

# GitHub は公開リポジトリで 60 日活動が無いと schedule を無効化する。
# Pages へのデプロイはコミットにならないため、無効化の手前で活動を残す。
INACTIVITY_DISABLE_DAYS = 60
STALE_DAYS = 21
SECONDS_PER_DAY = 86400


def commit_age_days(last_commit_epoch: int, now_epoch: int) -> int:
    elapsed = now_epoch - last_commit_epoch
    if elapsed <= 0:
        return 0
    return elapsed // SECONDS_PER_DAY


def should_record_activity(
    last_commit_epoch: int,
    now_epoch: int,
    stale_days: int = STALE_DAYS,
) -> bool:
    if stale_days < 1 or stale_days >= INACTIVITY_DISABLE_DAYS:
        raise ValueError(
            f"stale_days must be between 1 and {INACTIVITY_DISABLE_DAYS - 1}"
        )
    return commit_age_days(last_commit_epoch, now_epoch) >= stale_days


def decide_keepalive(
    last_commit_epoch: int,
    now_epoch: int,
    stale_days: int = STALE_DAYS,
) -> str:
    """ワークフローが分岐できるよう record か skip だけを返す。"""
    if should_record_activity(last_commit_epoch, now_epoch, stale_days):
        return "record"
    return "skip"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="最終コミットが古ければ record、新しければ skip を出す"
    )
    parser.add_argument("--last-commit-epoch", type=int, required=True)
    parser.add_argument("--now-epoch", type=int, required=True)
    parser.add_argument("--stale-days", type=int, default=STALE_DAYS)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    print(
        decide_keepalive(
            args.last_commit_epoch,
            args.now_epoch,
            args.stale_days,
        )
    )


if __name__ == "__main__":
    main()
