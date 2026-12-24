"""What several test files need."""

import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType
from typing import NamedTuple
from unittest import SkipTest, mock

ROOT = Path(__file__).resolve().parent.parent


class Result(NamedTuple):
    """What came out of a script."""

    code: int
    output: str
    errors: str


def load_script(path: str) -> ModuleType:
    """Return one of our scripts as a module, by its path."""
    name = Path(path).stem
    folder = str((ROOT / path).parent)
    if folder not in sys.path:  # where a script finds its neighbours
        sys.path.append(folder)
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def run_main(script: ModuleType, *arguments: str | Path) -> Result:
    """Call a script's main function, and return what came out."""
    output, errors = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
        try:
            code = script.main([str(argument) for argument in arguments])
        except SystemExit as stop:  # how argparse reports wrong use
            code = stop.code
    return Result(code, output.getvalue(), errors.getvalue())


def run_program(path: str, *arguments: str | Path) -> Result:
    """Start a script as a person does, and return what came out."""
    command = [sys.executable, ROOT / path, *arguments]
    done = subprocess.run(command, capture_output=True, encoding="utf-8", check=False)
    return Result(done.returncode, done.stdout, done.stderr)


def write_files(folder: Path, files: dict[str, str]) -> None:
    """Write small text files, by their paths inside a folder."""
    for name, text in files.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def list_names(folder: Path) -> list[str]:
    """Return the names in a folder, sorted."""
    return sorted(path.name for path in folder.iterdir())


def make_shortcut(place: Path, target: Path) -> None:
    """Make a symbolic link, or skip the test where that's forbidden."""
    try:
        place.symlink_to(target, target_is_directory=target.is_dir())
    except OSError as error:  # Windows asks for special rights
        reason = f"this computer can't make shortcuts: {error}"
        raise SkipTest(reason) from error


def run_git(*arguments: str) -> str:
    """Run git in the current folder, and return what it printed."""
    command = ["git", *arguments]
    return subprocess.run(command, capture_output=True, check=True, encoding="utf-8").stdout


@contextlib.contextmanager
def git_repository() -> Iterator[Path]:
    """Work in an empty git repository that's gone afterwards.

    Your own git settings and hooks don't count in there. Neither does
    the repository that git points to while it runs one of its hooks.
    """
    settings = {name: value for name, value in os.environ.items() if not name.startswith("GIT_")}
    settings |= {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    for role in ("AUTHOR", "COMMITTER"):
        settings |= {f"GIT_{role}_NAME": "Sam Rivera", f"GIT_{role}_EMAIL": "sam@example.com"}
    with (
        tempfile.TemporaryDirectory() as folder,
        mock.patch.dict(os.environ, settings, clear=True),
        contextlib.chdir(folder),
    ):
        run_git("init", "--quiet", "--initial-branch=main")
        yield Path(folder)
