"""Build the traceability table, and stop at every gap (R9.03).

It reads the requirements, the specs and the tests, and then writes the
table in docs/requirements/traceability.md. It never runs a test.
"""

import argparse
import ast
import os
import re
import sys
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = "docs/requirements/requirements.md"
TABLE_PAGE = "docs/requirements/traceability.md"
TABLE_START = "<!-- Table: start. tools/build_traceability.py writes it, so don't edit it. -->"
TABLE_END = "<!-- Table: end. -->"

ID = r"(R\d+\.|FSD-\d{3}\.|WT-)(\d+)"
ID_OR_RANGE = re.compile(rf"\b{ID}(?: to {ID})?\b")
# How a docstring starts: "R2.02: ", or "R2.02, FSD-003.4: ".
PROVEN = re.compile(r"(?:(?:R\d+|FSD-\d{3})\.\d+(?:, | to |: ))+(?<=: )")
TEST_FILE_OR_NAME = re.compile(r"`(?:(tests/test_\w+\.py)|(test_\w+))`")
FENCE = re.compile(r" {0,3}(`{3,}|~{3,})")


class PageError(Exception):
    """A file that this script can't read as it needs to."""


class Row(NamedTuple):
    """One row of a Markdown table."""

    place: str
    intro: str  # the text between the heading and the table
    cells: dict[str, str]  # by the name of their column

    def read(self, column: str) -> str:
        """Return the text of one cell."""
        if column not in self.cells:
            message = f"{self.place}: this table has no column called {column!r}."
            raise PageError(message)
        return self.cells[column]


class Requirement(NamedTuple):
    """One requirement, from the requirements list."""

    id: str
    place: str
    priority: str
    release: str


class Statement(NamedTuple):
    """One statement of a spec."""

    id: str
    place: str
    page: str
    source: str  # the requirements it belongs to, or a link

    @property
    def requirements(self) -> list[str]:
        """The IDs of the requirements it belongs to."""
        return read_ids(self.source)


class Proof(NamedTuple):
    """What a table names as proof for one statement or requirement."""

    id: str
    place: str
    tests: list[tuple[str, str]]  # file and name
    mentions: list[str]
    by_person: bool

    @property
    def walkthroughs(self) -> list[str]:
        """The IDs of the walkthroughs that are part of the proof."""
        return [name for name in self.mentions if name.startswith("WT-")]


class Test(NamedTuple):
    """One test, and the IDs that its docstring starts with."""

    place: str
    file: str
    name: str
    proves: list[str]


class Project(NamedTuple):
    """Everything that the table is made of."""

    requirements: list[Requirement]
    statements: list[Statement]
    proofs: list[Proof]
    walkthroughs: list[str]
    tests: list[Test]
    newest_release: tuple[int, ...]


def read_ids(text: str) -> list[str]:
    """Return the IDs in a text, with "A to B" written out in full."""
    ids = []
    for prefix, first, last_prefix, last in ID_OR_RANGE.findall(text):
        if last and prefix == last_prefix and int(first) < int(last):
            numbers = range(int(first), int(last) + 1)
            ids.extend(f"{prefix}{number:0{len(first)}}" for number in numbers)
        else:
            ids.append(prefix + first)
            if last:
                ids.append(last_prefix + last)
    return ids


def read_version(text: str) -> tuple[int, ...]:
    """Return a version, such as v0.1.0, as numbers to compare."""
    return tuple(int(number) for number in re.findall(r"\d+", text))


def is_out(release: str, newest: tuple[int, ...]) -> bool:
    """Return whether a release, such as v0.1.0 or later, is out."""
    version = read_version(release)
    return bool(version) and version <= newest


def read_page(root: Path, page: str) -> str:
    """Return the text of a page."""
    try:
        return (root / page).read_text(encoding="utf-8")
    except UnicodeDecodeError as error:
        message = f"{page}: this isn't UTF-8 text."
        raise PageError(message) from error


def read_rows(root: Path, page: str) -> list[Row]:
    """Return the rows of a page's tables, code blocks left out."""
    rows = []
    columns: list[str] = []
    fence = intro = ""
    for number, line in enumerate(read_page(root, page).split("\n"), start=1):
        if fence:
            if line.strip().startswith(fence) and not line.strip(f" {fence[0]}"):
                fence = ""
        elif opening := FENCE.match(line):
            fence = opening[1]
        elif not line.lstrip().startswith("|"):
            columns = []
            intro = "" if line.startswith("#") else f"{intro}{line}\n"
        elif not columns:
            columns = split_row(line)
        elif line.strip(" |-:"):
            cells = split_row(line)
            if len(cells) != len(columns):
                message = (
                    f"{page}:{number}: this row has {len(cells)} cells, "
                    f"but its table has {len(columns)} columns."
                )
                raise PageError(message)
            rows.append(Row(f"{page}:{number}", intro, dict(zip(columns, cells, strict=True))))
    return rows


def split_row(line: str) -> list[str]:
    """Return the cells of a table row."""
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip())[1:-1]]


def read_proofs(root: Path, page: str, id_column: str, proof_column: str) -> list[Proof]:
    """Return what a table names as proof for each of its IDs."""
    proofs = []
    for row in read_rows(root, page):
        if proof_column not in row.cells:
            continue
        cell = row.cells[proof_column]
        file = ""
        tests = []
        for named_file, name in TEST_FILE_OR_NAME.findall(row.intro + cell):
            if named_file:
                file = named_file
            else:
                tests.append((file, name))
        by_person = re.search(r"\bperson\b", cell) is not None
        for name in read_ids(row.read(id_column)):
            proofs.append(Proof(name, row.place, tests, read_ids(cell), by_person))
    return proofs


def read_tests(root: Path) -> list[Test]:
    """Return every test in the tests folder."""
    tests = []
    for path in sorted((root / "tests").glob("test_*.py")):
        file = f"tests/{path.name}"
        try:
            code = ast.parse(read_page(root, file))
        except SyntaxError as error:
            message = f"{file}:{error.lineno}: Python can't read this: {error.msg}."
            raise PageError(message) from error
        for part in ast.walk(code):
            is_function = isinstance(part, ast.FunctionDef | ast.AsyncFunctionDef)
            if is_function and part.name.startswith("test"):
                start = PROVEN.match(ast.get_docstring(part) or "")
                proves = read_ids(start[0]) if start else []
                tests.append(Test(f"{file}:{part.lineno}", file, part.name, proves))
    return tests


def read_project(root: Path) -> Project:
    """Read everything that the table is made of."""
    requirements = [
        Requirement(row.read("ID"), row.place, row.read("Priority"), row.read("Release"))
        for row in read_rows(root, REQUIREMENTS)
        if "Release" in row.cells
    ]
    statements = []
    proofs = read_proofs(root, TABLE_PAGE, "Requirement", "What checks it")
    for path in sorted((root / "docs/specs/fsd").glob("FSD-*.md")):
        page = path.relative_to(root).as_posix()
        proofs += read_proofs(root, page, "Statement", "Test")
        statements += [
            Statement(row.cells["ID"], row.place, page, row.cells["Requirement"])
            for row in read_rows(root, page)
            if "ID" in row.cells and "Requirement" in row.cells
        ]
    walkthroughs = [
        row.cells["ID"]
        for path in sorted((root / "docs/specs").glob("test-plan-*.md"))
        for row in read_rows(root, path.relative_to(root).as_posix())
        if row.cells.get("ID", "").startswith("WT-")
    ]
    changelog = read_page(root, "CHANGELOG.md")
    released = re.findall(r"^## \[(\d+\.\d+\.\d+)\]", changelog, re.MULTILINE)
    newest_release = max((read_version(version) for version in released), default=())
    tests = read_tests(root)
    return Project(requirements, statements, proofs, walkthroughs, tests, newest_release)


def find_gaps(project: Project) -> list[str]:
    """Return everything that keeps the table from being complete."""
    gaps = [
        *find_duplicates(project.requirements),
        *find_duplicates(project.statements),
        *find_duplicates(project.proofs),
        *find_unknown_ids(project),
        *find_loose_ends(project),
        *find_overdue_tests(project),
    ]
    # One row can be about several statements. Report it once.
    return list(dict.fromkeys(gaps))


def find_duplicates(items: list[Requirement] | list[Statement] | list[Proof]) -> list[str]:
    """Return a finding for every ID that stands in two places."""
    findings = []
    places: dict[str, str] = {}
    for item in items:
        first = places.setdefault(item.id, item.place)
        if first != item.place:
            findings.append(f"{item.place}: {item.id} is already at {first}.")
    return findings


def find_unknown_ids(project: Project) -> list[str]:
    """Return a finding for every ID that leads to nothing."""
    known = {item.id for item in [*project.requirements, *project.statements]}
    known.update(project.walkthroughs)
    mentions = [
        *((item.place, item.requirements) for item in project.statements),
        *((item.place, [item.id, *item.mentions]) for item in project.proofs),
        *((item.place, item.proves) for item in project.tests),
    ]
    return [
        f"{place}: there's no {name}."
        for place, names in mentions
        for name in names
        if name not in known
    ]


def find_loose_ends(project: Project) -> list[str]:
    """Return a finding for everything that isn't tied to the rest."""
    findings = []
    proofs = {proof.id: proof for proof in project.proofs}
    covered = {name for statement in project.statements for name in statement.requirements}
    for item in project.requirements:
        if item.id not in covered and item.id not in proofs:
            findings.append(
                f"{item.place}: no spec has a statement for {item.id}. "
                f"Add one, or say why there's none in {TABLE_PAGE}."
            )
        if item.id in covered and item.id in proofs:
            findings.append(
                f"{proofs[item.id].place}: {item.id} has a spec, so take it out of this table."
            )
        if not re.fullmatch(r"v\d+\.\d+\.\d+|later", item.release):
            findings.append(f'{item.place}: the release has to be like v0.1.0, or "later".')
    for item in project.statements:
        if not item.requirements and "](" not in item.source:
            findings.append(f"{item.place}: {item.id} belongs to no requirement.")
        proof = proofs.get(item.id)
        if not proof:
            findings.append(f"{item.place}: {item.id} isn't in the spec's table of tests.")
        elif not (proof.tests or proof.walkthroughs or proof.by_person):
            findings.append(f"{proof.place}: nothing here can show that {item.id} works.")
    findings.extend(
        f"{test.place}: {test.name} doesn't say what it proves. "
        'Start its docstring with an ID, as in "R2.02: ".'
        for test in project.tests
        if not test.proves
    )
    return findings


def find_missing_tests(project: Project) -> dict[str, list[str]]:
    """Return the tests still to come, by the ID that needs them."""
    missing = {}
    for proof in project.proofs:
        existing = [(test.file, test.name) for test in project.tests if proof.id in test.proves]
        # A spec that doesn't name the file accepts any.
        existing += [("", name) for _, name in existing]
        names = [f"{name} in {file}" for file, name in proof.tests if (file, name) not in existing]
        if not (names or proof.tests or existing or proof.walkthroughs or proof.by_person):
            names = ["a test"]
        if names:
            missing[proof.id] = names
    return missing


def find_overdue_tests(project: Project) -> list[str]:
    """Return a finding for every missing test that can't wait.

    A planned test can wait until its release, unless another test
    already proves the same statement: then it was forgotten.
    """
    released = {
        item.id for item in project.requirements if is_out(item.release, project.newest_release)
    }
    due = {name for test in project.tests for name in test.proves} | released
    due |= {item.id for item in project.statements if released & set(item.requirements)}
    missing = find_missing_tests(project)
    return [
        f'{proof.place}: {proof.id} needs {name}, with a docstring that starts with "{proof.id}".'
        for proof in project.proofs
        if proof.id in due
        for name in missing.get(proof.id, [])
    ]


def build_table(project: Project) -> str:
    """Return the table and the two lines below it."""
    missing = find_missing_tests(project)
    proofs = {proof.id: proof for proof in project.proofs}
    lines = ["| R-ID | Priority | Spec | Tests | Release |", "|---|---|---|---|---|"]
    for item in project.requirements:
        statements = [each for each in project.statements if item.id in each.requirements]
        names = [item.id, *(statement.id for statement in statements)]
        tests = describe_tests(
            [test for test in project.tests if set(names) & set(test.proves)],
            [proofs[name] for name in names if name in proofs],
            some_missing=any(name in missing for name in names),
        )
        spec = describe_specs(statements) or "none"
        lines.append(f"| {item.id} | {item.priority} | {spec} | {tests} | {item.release} |")

    releases = Counter(item.release for item in project.requirements)
    in_order = sorted(releases, key=lambda name: (name == "later", read_version(name)))
    counts = ", ".join(f"{releases[name]} for {name}" for name in in_order)
    planned = sum(item.id in missing for item in project.statements)
    tested = sum(
        bool(proofs[item.id].tests) and item.id not in missing for item in project.statements
    )
    by_people = len(project.statements) - planned - tested
    lines += [
        "",
        f"**{len(project.requirements)} requirements:** {counts}.",
        "",
        f"**{len(project.statements)} statements in the specs:** {tested} tested, "
        f"{by_people} for people to check, {planned} with tests still planned.",
    ]
    return "\n".join(lines)


def describe_specs(statements: list[Statement]) -> str:
    """Return links to the specs, with the statements' numbers."""
    numbers: dict[str, list[int]] = {}
    for statement in statements:
        numbers.setdefault(statement.page, []).append(int(statement.id.rpartition(".")[2]))
    return "; ".join(
        f"[{Path(page).name[:7]}](../{page.removeprefix('docs/')}): {join_numbers(found)}"
        for page, found in numbers.items()
    )


def join_numbers(numbers: list[int]) -> str:
    """Return numbers as short text, such as "1, 3–5"."""
    ranges: list[list[int]] = []
    for number in sorted(numbers):
        if ranges and number == ranges[-1][1] + 1:
            ranges[-1][1] = number
        else:
            ranges.append([number, number])
    return ", ".join(f"{first}" if first == last else f"{first}–{last}" for first, last in ranges)


def describe_tests(tests: list[Test], proofs: list[Proof], *, some_missing: bool) -> str:
    """Return what proves a requirement, as the text of one cell."""
    files = sorted({test.file for test in tests})
    parts = [f"[{Path(file).name}](../../{file})" for file in files]
    parts += sorted({name for proof in proofs for name in proof.walkthroughs})
    if any(proof.by_person for proof in proofs):
        parts.append("a person")
    if some_missing:
        parts.append("more planned" if parts else "planned")
    return ", ".join(parts)


def replace_table(page: str, table: str) -> str:
    """Return the page with a new table between the two marks."""
    before, start, rest = page.partition(TABLE_START)
    _, end, after = rest.partition(TABLE_END)
    if not start or not end:
        message = f"{TABLE_PAGE}: the lines that mark the start and end of the table are missing."
        raise PageError(message)
    return f"{before}{start}\n\n{table}\n\n{end}{after}"


def write_page(path: Path, text: str) -> None:
    """Replace a page in one step, so nobody ever finds half of it."""
    temporary = path.with_name(f"{path.name}.new")
    temporary.write_text(text, encoding="utf-8", newline="\n")
    os.replace(temporary, path)


def main(argv: list[str] | None = None) -> int:
    """Write the table, or print what's missing for it."""
    parser = argparse.ArgumentParser(
        description="Build the traceability table, and stop at every gap.", allow_abbrev=False
    )
    parser.add_argument(
        "root",
        nargs="?",
        type=Path,
        default=ROOT,
        help="the repository (default: the one that holds this script)",
    )
    parser.add_argument(
        "--check", action="store_true", help="write nothing, and fail if the table is out of date"
    )
    arguments = parser.parse_args(argv)

    try:
        project = read_project(arguments.root)
        old_page = read_page(arguments.root, TABLE_PAGE)
        gaps = find_gaps(project)
        new_page = old_page if gaps else replace_table(old_page, build_table(project))
    except OSError as error:
        parser.error(f"{error.filename}: {error.strerror}")
    except PageError as error:
        print(error)
        return 1

    if not project.requirements:
        print(f"{REQUIREMENTS}: no requirements, so nothing was checked", file=sys.stderr)
        return 1
    if gaps:
        print("\n".join(gaps))
        print(f"Gaps: {len(gaps)}. The table stays as it was.")
        return 1
    if new_page == old_page:
        print(f"{TABLE_PAGE}: no gaps, and the table is up to date.")
        return 0
    if arguments.check:
        print(f"{TABLE_PAGE}: the table is out of date. Run tools/build_traceability.py.")
        return 1
    try:
        write_page(arguments.root / TABLE_PAGE, new_page)
    except OSError as error:
        parser.error(f"{TABLE_PAGE} can't be written: {error.strerror}")
    print(f"{TABLE_PAGE}: no gaps. Wrote the new table.")
    return 0


if __name__ == "__main__":
    # File names can be in any script. Windows needs to be told.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
