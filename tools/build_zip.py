"""Build the ZIP of a release, to upload in an agent app (R10.06).

How a release is made is explained in
docs/engineering/versioning-and-release.md.
"""

import argparse
import hashlib
import io
import re
import subprocess
import sys
import tarfile
import zipfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = "skills/folderflow"
# The license asks that both files go with every copy of the skill.
LEGAL = ("LICENSE", "NOTICE")

VERSION = re.compile(rb'^VERSION = "(\d+\.\d+\.\d+(?:-[0-9A-Za-z.-]+)?)"$', re.MULTILINE)


def read_commit(root: Path, commit: str) -> list[tuple[tarfile.TarInfo, bytes]]:
    """Return the files that belong in the ZIP, as one commit has them.

    Whatever was changed or added since then stays out, and so do the
    caches that Python leaves behind.
    """
    command = [
        "git",
        "-C",
        str(root),
        # Your own setting for line ends mustn't change what we publish.
        "-c",
        "core.autocrlf=false",
        "archive",
        "--format=tar",
        commit,
        "--",
        SKILL,
        *LEGAL,
    ]
    content = subprocess.run(command, capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(content)) as archive:
        return [
            (entry, archive.extractfile(entry).read())
            for entry in archive.getmembers()
            if entry.isfile()
        ]


def find_version(files: list[tuple[tarfile.TarInfo, bytes]]) -> str:
    """Return the version that the tools show, or "" if there's none."""
    for entry, content in files:
        if entry.name == f"{SKILL}/scripts/_common.py" and (found := VERSION.search(content)):
            return found[1].decode("ascii")
    return ""


def build_zip(files: list[tuple[tarfile.TarInfo, bytes]]) -> bytes:
    """Return a ZIP that holds one folder: the skill."""
    folder = Path(SKILL).name
    result = io.BytesIO()
    with zipfile.ZipFile(result, "w", zipfile.ZIP_DEFLATED) as archive:
        for entry, content in sorted(files, key=lambda file: file[0].name):
            name = f"{folder}/{entry.name.removeprefix(f'{SKILL}/')}"
            # With the commit's time, its ZIP is always the same.
            moment = datetime.fromtimestamp(entry.mtime, tz=UTC)
            details = zipfile.ZipInfo(name, moment.timetuple()[:6])
            details.compress_type = zipfile.ZIP_DEFLATED
            details.create_system = 3  # The rights below are Unix ones.
            details.external_attr = (0o100000 | entry.mode & 0o755) << 16
            archive.writestr(details, content)
    return result.getvalue()


def main(argv: list[str] | None = None) -> int:
    """Run the command line. Return 0 if the ZIP is there, 1 if not."""
    parser = argparse.ArgumentParser(description="Build the ZIP of a release.")
    parser.add_argument("--commit", default="HEAD", help="the commit or tag to build from")
    parser.add_argument("--output", type=Path, default=ROOT / "dist", help="where to put the ZIP")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    arguments = parser.parse_args(argv)

    try:
        files = read_commit(arguments.root, arguments.commit)
    except subprocess.CalledProcessError as error:
        reason = error.stderr.decode("utf-8", errors="replace").strip()
        print(f"git can't read this commit: {reason}", file=sys.stderr)
        return 1
    version = find_version(files)
    if not version:
        print("There's no version number in this commit, so it can't be a release.")
        return 1

    content = build_zip(files)
    arguments.output.mkdir(parents=True, exist_ok=True)
    place = arguments.output / f"folderflow-{version}.zip"
    place.write_bytes(content)
    print(f"{place}: {len(files)} files, {len(content)} bytes.")
    print(f"SHA-256: {hashlib.sha256(content).hexdigest()}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
