"""Run all our checks on this computer, in Docker (R8.01).

What it covers, and what it can't, is explained in
docs/engineering/testing-standard.md.
"""

import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
PYTHONS = ("3.11", "3.12", "3.13", "3.14", "3.15")

# Docker uses these when the container itself couldn't start.
NOT_STARTED = (125, 126, 127)


class Check(NamedTuple):
    """One command, and the image it runs in."""

    name: str
    image: str
    command: tuple[str, ...]


TESTS = ("python", "-m", "unittest", "discover", "-s", "tests")
CHECKS = (
    *(
        Check(f"Tests, Python {python}", f"folderflow-checks:{python}", TESTS)
        for python in PYTHONS
    ),
    Check("Style", "folderflow-checks:tools", ("ruff", "check")),
    Check("Formatting", "folderflow-checks:tools", ("ruff", "format", "--check")),
    Check(
        "Skill format",
        "folderflow-checks:tools",
        ("python", "-m", "skills_ref.cli", "validate", "skills/folderflow"),
    ),
    Check(
        "Links",
        "folderflow-checks:tools",
        ("python", "skills/folderflow/scripts/check_links.py", "."),
    ),
    Check(
        "Commits",
        "folderflow-checks:tools",
        ("python", "tools/check_commits.py"),
    ),
)


def run_docker(*arguments: str) -> subprocess.CompletedProcess[str]:
    """Run Docker, and return its result with all output as one text."""
    return subprocess.run(
        ["docker", *arguments],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def build_image(image: str) -> subprocess.CompletedProcess[str]:
    """Build one image. Docker keeps it, so the next time is quick."""
    kind = image.partition(":")[2]
    options = ["--target=tools"] if kind == "tools" else ["--target=tests"]
    if kind != "tools":
        options.append(f"--build-arg=PYTHON={kind}")
    dockerfile = ROOT / "tools/checks.Dockerfile"
    return run_docker(
        "build", "--quiet", *options, f"--tag={image}", f"--file={dockerfile}", str(ROOT)
    )


def run_check(check: Check) -> subprocess.CompletedProcess[str]:
    """Run one check, without a network and without write access."""
    options = [
        "--rm",
        "--network=none",
        "--cap-drop=ALL",
        "--security-opt=no-new-privileges",
        f"--volume={ROOT}:/project:ro",
    ]
    if hasattr(os, "getuid"):
        # On Linux, your files may be closed to other users.
        options.append(f"--user={os.getuid()}:{os.getgid()}")
    return run_docker("run", *options, check.image, *check.command)


def main(argv: list[str] | None = None) -> int:
    """Run every check at the same time, and print what came out."""
    parser = argparse.ArgumentParser(
        description="Run all our checks on this computer, in Docker.",
        allow_abbrev=False,
    )
    parser.parse_args(argv)

    if not (ROOT / ".git").is_dir():
        parser.error(
            f"{ROOT} isn't the main folder of a git repository. "
            "In an extra worktree, git's data is elsewhere, and Docker can't see it."
        )
    try:
        answer = run_docker("version")
    except FileNotFoundError:
        parser.error("Docker isn't installed, and this script needs it")
    if answer.returncode:
        parser.error(f"Docker doesn't answer. Is it running?\n{answer.stdout.strip()}")

    print("Preparing Docker. The first time takes a few minutes.", flush=True)
    images = sorted({check.image for check in CHECKS})
    with ThreadPoolExecutor() as pool:
        for image, built in zip(images, pool.map(build_image, images), strict=True):
            if built.returncode:
                parser.error(f"Docker couldn't build {image}:\n{built.stdout.strip()}")
        results = list(pool.map(run_check, CHECKS))

    failed = []
    for check, result in zip(CHECKS, results, strict=True):
        if result.returncode in NOT_STARTED:
            parser.error(f"Docker couldn't start {check.name!r}:\n{result.stdout.strip()}")
        print(f"{'FAILED' if result.returncode else 'ok':<8}{check.name}")
        if result.returncode:
            failed.append(check.name)
            print(f"\n{result.stdout.strip()}\n")
    print(f"Checks: {len(CHECKS)}. Failed: {len(failed)}.")
    print("This was Linux only. Nothing was tested on Windows or macOS.")
    return 1 if failed else 0


if __name__ == "__main__":
    # Names and titles can be in any script. Windows needs to be told.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
