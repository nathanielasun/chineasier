"""The gate's check of the licences of every dependency. Check name: `licences`.

`AGENTS.md` allows a dependency only if its licence is on the list of those allowed, which
is `licences.toml` beside this file. The dependencies are read where they are locked and
installed, with the network unused: Cargo's by `cargo metadata`, the interface's by pnpm's
own listing of what it installed, and each Python package's from the metadata of its
environment. The packages of the program itself are not dependencies, and are left out.

A licence is read as an SPDX expression: `OR` passes when one of its sides does, `AND`
when both do, and a licence `WITH` an exception only when the list holds the two whole.
Brackets group, and `AND` binds more tightly than `OR`, as SPDX has it. A `/` between two
licences is read as `OR`, which is what Cargo's manifests meant by it before they took
SPDX. A package that states no licence the gate can read fails, as one whose licence is
not allowed does: the gate reports it and does not guess. An exception in `licences.toml`
lets one package pass by name, and one that no dependency needs fails.
"""

from __future__ import annotations

import email.message
import email.parser
import json
import re
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

import toolchain
from documents import Failure

CHECK = "licences"
LIST = "tools/gate/licences.toml"
PLACES = ("cargo", "app", "pipeline", "speech")
# Where each place's dependencies are required.
LOCKS = {
    "cargo": "Cargo.lock",
    "app": "app/pnpm-lock.yaml",
    "pipeline": "pipeline/uv.lock",
    "speech": "speech/uv.lock",
}

# The classifiers of Python's package index that name one licence and one version of it,
# with that licence's SPDX identifier. A package whose metadata gives no expression is read
# by these, and only where it names exactly one licence; any other classifier is not read.
CLASSIFIERS = {
    "License :: OSI Approved :: MIT License": "MIT",
    "License :: OSI Approved :: MIT No Attribution License (MIT-0)": "MIT-0",
    "License :: OSI Approved :: Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
    "License :: OSI Approved :: ISC License (ISCL)": "ISC",
    "License :: OSI Approved :: The Unlicense (Unlicense)": "Unlicense",
    "License :: OSI Approved :: Zero-Clause BSD (0BSD)": "0BSD",
    "License :: OSI Approved :: Boost Software License 1.0 (BSL-1.0)": "BSL-1.0",
    "License :: OSI Approved :: Apache Software License 2.0 (Apache-2.0)": "Apache-2.0",
    "License :: CC0 1.0 Universal (CC0 1.0) Public Domain Dedication": "CC0-1.0",
}


@dataclass(frozen=True)
class Package:
    where: str  # "cargo", "app", "pipeline" or "speech"
    name: str
    version: str
    licence: str | None  # the SPDX expression it states, if it states one


@dataclass(frozen=True)
class Excepted:
    where: str
    name: str
    licence: str
    reason: str


# ---------------------------------------------------------------------------------------
# Expressions
# ---------------------------------------------------------------------------------------

TOKEN = re.compile(r"\s*(\(|\)|/|[A-Za-z0-9.+:-]+)")
OPERATORS = frozenset({"AND", "OR", "WITH"})


class Unreadable(ValueError):
    """An expression that is not one."""


def tokens(expression: str) -> list[str]:
    found: list[str] = []
    at = 0
    text = expression.strip()
    while at < len(text):
        match = TOKEN.match(text, at)
        if match is None or not match.group(1):
            raise Unreadable(expression)
        found.append(match.group(1))
        at = match.end()
        while at < len(text) and text[at].isspace():
            at += 1
    return found


def allows(expression: str, allowed: frozenset[str]) -> bool:
    """Whether a dependency that states this licence may be used."""
    return judge(expression, allowed) is True


def judge(expression: str, allowed: frozenset[str]) -> bool | None:
    """Whether the expression is allowed, or nothing where it is not an expression."""
    wanted = {" ".join(item.split()).casefold() for item in allowed}
    try:
        found = tokens(expression)
        place, verdict = either(found, 0, wanted)
    except (Unreadable, IndexError):
        return None
    return verdict if found and place == len(found) else None


def either(found: list[str], at: int, wanted: set[str]) -> tuple[int, bool]:
    """`A OR B`: true when one side is. A `/` stands for `OR`."""
    at, verdict = both(found, at, wanted)
    while at < len(found) and found[at] in ("OR", "/"):
        at, other = both(found, at + 1, wanted)
        verdict = verdict or other
    return at, verdict


def both(found: list[str], at: int, wanted: set[str]) -> tuple[int, bool]:
    """`A AND B`: true when both sides are."""
    at, verdict = one(found, at, wanted)
    while at < len(found) and found[at] == "AND":
        at, other = one(found, at + 1, wanted)
        verdict = verdict and other
    return at, verdict


def one(found: list[str], at: int, wanted: set[str]) -> tuple[int, bool]:
    """A licence, a licence `WITH` an exception, or an expression in brackets."""
    word = found[at]
    if word == "(":
        at, verdict = either(found, at + 1, wanted)
        if at >= len(found) or found[at] != ")":
            raise Unreadable(" ".join(found))
        return at + 1, verdict
    if word in OPERATORS or word in (")", "/"):
        raise Unreadable(" ".join(found))
    if at + 1 < len(found) and found[at + 1] == "WITH":
        if at + 2 >= len(found) or found[at + 2] in OPERATORS or found[at + 2] in ("(", ")", "/"):
            raise Unreadable(" ".join(found))
        return at + 3, f"{word} WITH {found[at + 2]}".casefold() in wanted
    return at + 1, word.casefold() in wanted


# ---------------------------------------------------------------------------------------
# Packages
# ---------------------------------------------------------------------------------------


def check_packages(packages: list[Package], allowed: frozenset[str], excepted: list[Excepted]) -> list[Failure]:
    """A failure for each package whose licence is not allowed or cannot be read, and for
    each exception that no package needs.

    An exception lets a package pass when it names the package and its place and gives a
    reason, and only while the package states the licence that the exception records: a
    package that has changed its licence since a person read it is read again. Where the
    package states no licence, the exception records the one a person read elsewhere, and
    holds."""
    failures: list[Failure] = []
    granted = {(item.where, item.name): item for item in excepted if item.reason.strip()}
    needed: set[tuple[str, str]] = set()
    for package in sorted(set(packages), key=lambda item: (item.where, item.name, item.version)):
        if package.licence is not None and allows(package.licence, allowed):
            continue
        key = (package.where, package.name)
        exception = granted.get(key)
        if exception is not None:
            needed.add(key)
            if package.licence is None or same(exception.licence, package.licence):
                continue
        path = LOCKS.get(package.where, package.where)
        if package.licence is None:
            message = (
                f"{package.name} {package.version}, required in {package.where}, states no licence "
                "that the gate can read"
            )
        else:
            message = (
                f"{package.name} {package.version}, required in {package.where}, carries "
                f"{package.licence}, which {LIST} does not allow"
            )
            if exception is not None:
                message += f"; the exception for it records {exception.licence}, which is not the licence it states"
        failures.append(Failure(CHECK, path, 0, message))
    for item in excepted:
        if (item.where, item.name) in needed:
            continue
        if not item.reason.strip():
            message = f"the exception for {item.name} in {item.where} gives no reason, and excepts nothing"
        else:
            message = f"the exception for {item.name} in {item.where} is needed by no dependency"
        failures.append(Failure(CHECK, LIST, 0, message))
    return failures


def same(one: str, other: str) -> bool:
    """Whether two expressions of licences are written alike. SPDX reads its identifiers
    without regard to case, and spaces between words do not count."""
    return " ".join(one.split()).casefold() == " ".join(other.split()).casefold()


def packages(root: Path) -> list[Package]:
    return read_packages(root)[0]


def read_packages(root: Path) -> tuple[list[Package], list[Failure]]:
    """Every dependency of the four places, and a failure for each place that could not be
    read."""
    found: list[Package] = []
    failures: list[Failure] = []
    environment = toolchain.offline_environment()
    for where, reader in (
        ("cargo", lambda: cargo_packages(root, environment)),
        ("app", lambda: app_packages(root, environment)),
        ("pipeline", lambda: python_packages(root, "pipeline")),
        ("speech", lambda: python_packages(root, "speech")),
    ):
        try:
            read = reader()
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
            failures.append(Failure(CHECK, LOCKS[where], 0, f"the dependencies of {where} could not be read: {error}"))
            continue
        if not read:
            failures.append(Failure(CHECK, LOCKS[where], 0, f"no dependency of {where} was found where it is installed"))
        found += read
    return found, failures


def cargo_packages(root: Path, environment: dict[str, str]) -> list[Package]:
    """Every package that `Cargo.lock` resolves, for every platform, but the workspace's own."""
    words = ["cargo", "metadata", "--locked", "--offline", "--format-version", "1"]
    done = subprocess.run(words, cwd=root, env=environment, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ValueError((done.stderr.strip() or "cargo metadata failed").splitlines()[-1])
    return read_cargo_metadata(done.stdout)


def read_cargo_metadata(printed: str) -> list[Package]:
    """The packages in what `cargo metadata --format-version 1` prints, but the members of
    the workspace, each with the licence its manifest states."""
    metadata = json.loads(printed)
    own = set(metadata["workspace_members"])
    return [
        Package("cargo", item["name"], item["version"], item.get("license") or None)
        for item in metadata["packages"]
        if item["id"] not in own
    ]


def app_packages(root: Path, environment: dict[str, str]) -> list[Package]:
    """What pnpm installed for the interface, as its own listing of licences gives it."""
    words = ["pnpm", "licenses", "list", "--json"]
    done = subprocess.run(words, cwd=root / "app", env=environment, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ValueError((done.stderr.strip() or done.stdout.strip() or "pnpm licenses failed").splitlines()[-1])
    return read_pnpm_licences(done.stdout)


def read_pnpm_licences(printed: str) -> list[Package]:
    """The packages in what `pnpm licenses list --json` prints: a list of packages under
    each licence, each with its versions. pnpm puts a package whose licence it cannot read
    under `Unknown`."""
    listing = json.loads(printed or "{}")
    found: list[Package] = []
    for heading, items in listing.items():
        for item in items:
            stated = item.get("license") or heading
            licence = None if not stated or stated.casefold() == "unknown" else stated
            for version in item.get("versions") or [""]:
                found.append(Package("app", item["name"], version, licence))
    return found


def python_packages(root: Path, package: str) -> list[Package]:
    """What the package's environment holds, read from each distribution's metadata."""
    found: list[Package] = []
    for metadata in sorted((root / package / ".venv").glob("lib/python*/site-packages/*.dist-info/METADATA")):
        read = email.parser.Parser().parsestr(metadata.read_text(errors="replace"), headersonly=True)
        name = read.get("Name", "")
        if normal(name) == normal(package):
            continue  # The program's own package.
        found.append(Package(package, name, read.get("Version", ""), python_licence(read)))
    return found


def normal(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).casefold()


def python_licence(read: email.message.Message) -> str | None:
    """The licence a distribution states: its expression, else a `License` field that is
    one, else the one licence its classifiers name. Nothing where none of them says."""
    expression = (read.get("License-Expression") or "").strip()
    if expression:
        return expression
    field = (read.get("License") or "").strip()
    if field and "\n" not in field and judge(field, frozenset()) is not None:
        return field
    classifiers = [item.strip() for item in read.get_all("Classifier") or [] if item.startswith("License ::")]
    if len(classifiers) == 1 and classifiers[0] in CLASSIFIERS:
        return CLASSIFIERS[classifiers[0]]
    return None


# ---------------------------------------------------------------------------------------
# The list and the check
# ---------------------------------------------------------------------------------------


def read_list(root: Path) -> tuple[frozenset[str], list[Excepted], list[Failure]]:
    """The licences allowed and the exceptions, from `licences.toml`."""
    path = root / LIST
    try:
        data = tomllib.loads(path.read_text())
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        return frozenset(), [], [Failure(CHECK, LIST, 0, f"the list cannot be read: {error}")]
    failures: list[Failure] = []
    allowed = data.get("allowed")
    if not isinstance(allowed, list) or not all(isinstance(item, str) for item in allowed):
        failures.append(Failure(CHECK, LIST, 0, "`allowed` is a list of the licences allowed"))
        allowed = []
    excepted: list[Excepted] = []
    for item in data.get("exception") or []:
        fields = [item.get(key) if isinstance(item, dict) else None for key in ("where", "name", "licence", "reason")]
        if not all(isinstance(value, str) and value.strip() for value in fields) or fields[0] not in PLACES:
            failures.append(
                Failure(
                    CHECK,
                    LIST,
                    0,
                    "an exception gives its place (cargo, app, pipeline or speech), the package's name, "
                    "the licence a person read, and the reason it may stay",
                )
            )
            continue
        excepted.append(Excepted(*[str(value) for value in fields]))
    return frozenset(allowed), excepted, failures


def check(root: Path) -> list[Failure]:
    allowed, excepted, failures = read_list(root)
    found, unread = read_packages(root)
    failures += unread
    if unread:
        # An exception may be needed by a place that could not be read.
        places = {failure.path for failure in unread}
        excepted_here = [item for item in excepted if LOCKS[item.where] not in places]
        return failures + check_packages(found, allowed, excepted_here)
    return failures + check_packages(found, allowed, excepted)
