#!/usr/bin/env python3
"""Refuse to replace an automation branch that carries commits nobody but the bot should own.

Prints the commit the branch was inspected at (empty when the branch does not
exist) so the caller can push with an explicit --force-with-lease against
exactly what was checked.
"""
import argparse
import subprocess
import sys

BOT_EMAIL = "41898282+github-actions[bot]@users.noreply.github.com"
MISSING_REF = 2


def git(*args: str) -> str:
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()


def remote_head(remote: str, branch: str) -> str:
    result = subprocess.run(
        ["git", "ls-remote", "--exit-code", "--heads", remote, f"refs/heads/{branch}"],
        capture_output=True,
        text=True,
    )
    if result.returncode == MISSING_REF:
        return ""
    if result.returncode:
        raise RuntimeError(f"git ls-remote {remote} {branch} failed: {result.stderr.strip()}")
    return result.stdout.split()[0]


def foreign_commits(remote: str, branch: str, base: str) -> list[str]:
    log = git(
        "log",
        "--right-only",
        "--cherry-pick",
        "--format=%H%x09%ae%x09%s",
        f"{remote}/{base}...{remote}/{branch}",
    )
    foreign = []
    for line in log.splitlines():
        sha, email, subject = line.split("\t", 2)
        if email != BOT_EMAIL:
            foreign.append(f"{sha} {subject} ({email})")
    return foreign


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("branch")
    parser.add_argument("--remote", default="origin")
    parser.add_argument("--base", default="main")
    args = parser.parse_args()

    if not remote_head(args.remote, args.branch):
        return 0
    git(
        "fetch",
        "--no-tags",
        args.remote,
        f"+refs/heads/{args.base}:refs/remotes/{args.remote}/{args.base}",
        f"+refs/heads/{args.branch}:refs/remotes/{args.remote}/{args.branch}",
    )
    foreign = foreign_commits(args.remote, args.branch, args.base)
    if foreign:
        print(
            f"::error::{args.remote}/{args.branch} has {len(foreign)} commit(s) not authored by github-actions[bot] "
            f"and not in {args.base}; refusing to replace it. Merge or cherry-pick them into {args.base}, "
            "or delete the branch, then rerun:",
            file=sys.stderr,
        )
        for commit in foreign:
            print(f"  {commit}", file=sys.stderr)
        return 1
    print(git("rev-parse", f"refs/remotes/{args.remote}/{args.branch}"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
