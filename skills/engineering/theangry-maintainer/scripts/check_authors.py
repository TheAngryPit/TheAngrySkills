"""Check the exact set of GitHub accounts credited on one landed commit."""
import argparse
from collections import Counter
import json
import re
import subprocess
import sys

QUERY = """
query($owner:String!, $repo:String!, $sha:GitObjectID!) {
  repository(owner:$owner, name:$repo) {
    object(oid:$sha) {
      ... on Commit {
        oid
        author { user { login } }
        authors(first:100) {
          pageInfo { hasNextPage }
          nodes { user { login } }
        }
      }
    }
  }
}
"""


def compare(commit, sha, expected):
    authors = commit["authors"]
    if commit["oid"] != sha or authors["pageInfo"]["hasNextPage"] or not authors["nodes"]:
        raise ValueError("Incomplete authors or wrong commit")
    primary = commit["author"]["user"]
    actual = primary["login"].casefold() if primary else None
    accounts = Counter(node["user"]["login"].casefold() if node["user"] else None
                       for node in authors["nodes"])
    unlinked = accounts.pop(None, 0)
    print("Linked:", ", ".join(sorted(accounts)) or "none")
    print("Primary:", actual or "unlinked")
    groups = {
        "Missing": set(expected) - accounts.keys(),
        "Unexpected": accounts.keys() - expected,
        "Repeated": {name for name, count in accounts.items() if count > 1},
    }
    for label, names in groups.items():
        if names:
            print(label + ":", ", ".join(sorted(names)))
    if unlinked:
        print("Unlinked:", unlinked)
    if actual != expected[0]:
        print("Expected primary:", expected[0])
        return 1
    return int(bool(unlinked or any(groups.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", metavar="OWNER/REPO")
    parser.add_argument("sha")
    parser.add_argument("login", nargs="+", help="primary author first, then all co-authors")
    args = parser.parse_args()
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", args.repository) or not re.fullmatch(r"[0-9a-f]{40}", args.sha):
        parser.error("Use OWNER/REPO and a full lowercase commit SHA")
    owner, repo = args.repository.split("/")
    expected = [login.removeprefix("@").casefold() for login in args.login]
    if "" in expected or len(set(expected)) != len(args.login):
        parser.error("Supply each expected login once")
    try:
        result = subprocess.run(
            ["gh", "api", "graphql", "--hostname", "github.com", "-f", "query=" + QUERY,
             "-f", "owner=" + owner, "-f", "repo=" + repo, "-f", "sha=" + args.sha],
            capture_output=True, check=True, timeout=30,
        )
        response = json.loads(result.stdout)
        if response.get("errors"):
            raise ValueError("Incomplete response")
        return compare(response["data"]["repository"]["object"], args.sha, expected)
    except (OSError, subprocess.SubprocessError, KeyError, ValueError, TypeError, AttributeError):
        print("Unverified. Check gh access, repository, commit and complete GitHub author list.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
