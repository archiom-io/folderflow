"""Check the title and the sign-off of every commit on a branch (R9.07).

The rules it checks are in docs/engineering/git-workflow.md.
"""

import argparse
import re
import subprocess
import sys
from typing import NamedTuple

TYPES = ("feat", "fix", "docs", "test", "refactor", "ci", "chore", "revert")
TITLE_LIMIT = 72

TITLE = re.compile(r"(?P<type>\w+)(?:\([^()]+\))?(?P<breaking>!)?: (?P<text>\S.*)")
# GitHub adds this to the title when it merges a pull request.
MERGED_NUMBER = re.compile(r" \(#\d+\)$")
BREAKING_LINE = re.compile(r"^BREAKING[ -]CHANGE: \S", re.MULTILINE)
SIGN_OFF = re.compile(r"^Signed-off-by: .*<([^<>]+)>\s*$", re.MULTILINE)


class Commit(NamedTuple):
    """One commit, as git describes it."""

    short_hash: str
    parents: str
    author: str
    author_email: str
    committer_email: str
    message: str


def read_commits(commit_range: str) -> list[Commit]:
    """Return the commits in a range, such as main..HEAD."""
    fields = ("%h", "%P", "%an", "%ae", "%ce", "%B")
    command = [
        "git",
        "log",
        "-z",
        "--reverse",
        "--encoding=UTF-8",
        # Checking signatures would start another program.
        "--no-show-signature",
        "--format=" + "%x00".join(fields),
        "--end-of-options",
        commit_range,
        "--",
    ]
    output = subprocess.run(command, capture_output=True, check=True).stdout
    values = output.decode("utf-8", errors="replace").split("\0")[:-1]
    size = len(fields)
    return [Commit(*values[start : start + size]) for start in range(0, len(values), size)]


def find_title_problems(title: str) -> list[str]:
    """Return what's wrong with a commit's or pull request's title."""
    title = MERGED_NUMBER.sub("", title)
    parts = TITLE.fullmatch(title)
    if not parts:
        return [
            'the title has to look like "docs: explain the backup step". '
            f"The word before the colon is one of {', '.join(TYPES)}."
        ]
    problems = []
    if parts["type"] not in TYPES:
        problems.append(f"{parts['type']!r} isn't one of our types: {', '.join(TYPES)}.")
    if parts["text"][0].isupper():
        problems.append("the title goes on in lowercase after the colon.")
    if title.endswith("."):
        problems.append("the title ends with a full stop. Leave it out.")
    if len(title) >= TITLE_LIMIT:
        problems.append(f"the title has {len(title)} characters. Keep it under {TITLE_LIMIT}.")
    return problems


def find_message_problems(message: str) -> list[str]:
    """Return what's wrong with the text that belongs to a title."""
    title, _, text = message.partition("\n")
    problems = []
    if text and not text.startswith("\n"):
        problems.append("the line below the title isn't empty, so git adds it to the title.")
    parts = TITLE.fullmatch(title)
    if parts and parts["breaking"] and not BREAKING_LINE.search(text):
        problems.append(
            'the "!" announces a breaking change. '
            'End the message with "BREAKING CHANGE: " and what people have to do.'
        )
    if parts and not parts["breaking"] and BREAKING_LINE.search(text):
        problems.append('the text announces a breaking change. Put "!" before the colon, too.')
    return problems


def find_sign_off_problems(commit: Commit) -> list[str]:
    """Return what's wrong with a commit's sign-off."""
    signers = [email.casefold() for email in SIGN_OFF.findall(commit.message)]
    if {commit.author_email.casefold(), commit.committer_email.casefold()} & set(signers):
        return []
    expected = f"Signed-off-by: {commit.author} <{commit.author_email}>"
    if signers:
        return [
            f"the sign-off is from {', '.join(signers)}, but the commit isn't. "
            f"It needs this line: {expected}"
        ]
    # AI agents read this message too, and they must not sign off.
    return [
        "the sign-off is missing. Only a person can add it, after reading the change: "
        f"git rebase --signoff main. It adds this line: {expected}"
    ]


def main(argv: list[str] | None = None) -> int:
    """Check the commits in a range, and print what needs attention."""
    parser = argparse.ArgumentParser(
        description="Check the title and the sign-off of every commit on a branch.",
        allow_abbrev=False,
    )
    parser.add_argument(
        "range",
        nargs="?",
        default="main..HEAD",
        help="the commits to check (default: %(default)s, the ones on your branch)",
    )
    parser.add_argument("--title", help="the title of the pull request, to check it as well")
    arguments = parser.parse_args(argv)

    try:
        found = read_commits(arguments.range)
    except FileNotFoundError:
        parser.error("git isn't installed, and this script needs it")
    except subprocess.CalledProcessError as error:
        reason = error.stderr.decode("utf-8", errors="replace").strip()
        parser.error(f"git can't list the commits in {arguments.range!r}: {reason}")

    commits = [commit for commit in found if " " not in commit.parents]
    if not commits:
        print(f"{arguments.range}: no commits, so nothing was checked", file=sys.stderr)
        return 1

    findings = []
    for commit in commits:
        title = commit.message.partition("\n")[0]
        problems = [
            *find_title_problems(title),
            *find_message_problems(commit.message),
            *find_sign_off_problems(commit),
        ]
        findings.extend(f"{commit.short_hash} {title!r}: {problem}" for problem in problems)
    if arguments.title is not None:
        problems = find_title_problems(arguments.title)
        findings.extend(f"pull request {arguments.title!r}: {problem}" for problem in problems)

    for finding in findings:
        print(finding)
    print(f"Findings: {len(findings)}. Commits checked: {len(commits)}.")
    if len(found) > len(commits):
        print(f"Merge commits, not checked: {len(found) - len(commits)}.")
    return 1 if findings else 0


if __name__ == "__main__":
    # Names and titles can be in any script. Windows needs to be told.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
