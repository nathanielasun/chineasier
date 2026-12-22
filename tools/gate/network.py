"""The gate's check that the program uses no network. Check name: `network`.

`AGENTS.md` has the rule: as it runs, the program calls nothing on the network, and the
only downloads are those the architecture names. A script can hold four things to it.

- The content security policy of the program's window is set, has a `default-src`, and
  names no host. A policy that restricts nothing fails, as one that is empty or has no
  `default-src` does, or one of a shape that Tauri does not read (`"app": null`, a
  directive that gives null), and so does a source that lets the page reach every host, as
  `*` or a scheme of the network alone does. The policy for development (`devCsp`), where there
  is one, is held to the same, except that it may name `localhost` and the names that end
  in `.localhost`, which Tauri gives its own schemes. The policy is read from `POLICY`
  alone, so no other file that Tauri reads as configuration may be beside it, whatever it
  holds (`CONFIGURATIONS`): Tauri would lay the file of a platform over it, and read
  `tauri.conf.json5` or `Tauri.toml` where it is missing.
- No crate that speaks to the network is among the workspace's dependencies, unless
  `EXCEPTED` names it with a reason. The dependencies are the crates that Cargo's own
  resolution for the program's target, `TARGET`, holds (`TREE`), each of which a member of
  the workspace reaches (`built`) in what `cargo metadata` prints. A crate that the
  resolution holds and the metadata does not reach fails, as the two readings disagree.
  The crates are those of `CRATES`, and a failure names the path by which one is required.
- No Python module of the two packages imports a module of the network, but the files of
  `MAY_FETCH`. The modules are those of `MODULES`.
- No address of a host but `localhost` is written in the program's own sources, under
  `app/src/`, `src-tauri/src/` and `crates/`, and in `src-tauri/tauri.conf.json` and under
  `src-tauri/capabilities/`, comments included. An address is one of a scheme of the
  network, `http`, `https`, `ws`, `wss`, `ftp` or `ftps`, followed by `://`; one whose
  host is not written where it begins, but put together as the program runs, fails as
  well. The names of the XML namespaces of `NAMESPACES` pass when they are written whole.

A file of those the check reads that cannot be read, or is not UTF-8, fails by name, since
the check would otherwise pass over what it holds. It is read all the same, each stray
byte taken as a mark of its own, so that one byte hides nothing else in the file. A file of
the sources that is a picture, a font or a sound by its name (`NOT_TEXT`) is not text, and
is not read; every other file must be UTF-8, an `.svg` among them.
"""

from __future__ import annotations

import ast
import json
import re
import subprocess
from collections import deque
from collections.abc import Iterator, Mapping, Set
from pathlib import Path
from urllib.parse import urlsplit

import toolchain
from documents import Failure

CHECK = "network"
POLICY = "src-tauri/tauri.conf.json"
LOCK = "Cargo.lock"

# The platforms for which Tauri reads a file of configuration of their own, by the word of
# the file's name, with the name a reader knows them by.
PLATFORMS = {"macos": "macOS", "windows": "Windows", "linux": "Linux", "android": "Android", "ios": "iOS"}
# Each name of a file that Tauri reads as its configuration in the folder of `POLICY`, with
# the platform it is read for, or nothing: tauri-utils' `src/config/parse.rs`, whose
# `read_from` reads `tauri.conf.json`, else `tauri.conf.json5`, else `Tauri.toml`, and lays
# over it, by JSON Merge Patch, the file of the platform it builds for, in any of the three
# forms. The program has one target and one file, `POLICY`: a file of any other of these
# names fails whatever it holds, since the policy the program is built with would not be
# the one that is checked. The names are held the same in capitals and small letters, as
# macOS's disk holds them by default, so that Tauri finds `Tauri.MacOS.conf.json` there.
CONFIGURATIONS: dict[str, str | None] = {
    "tauri.conf.json": None,
    "tauri.conf.json5": None,
    "Tauri.toml": None,
    **{
        name: platform
        for platform in PLATFORMS
        for name in (f"tauri.{platform}.conf.json", f"tauri.{platform}.conf.json5", f"Tauri.{platform}.toml")
    },
}

# The crates that speak to the network: clients and servers of HTTP, of WebSockets and of
# QUIC, resolvers of names, mail, the plugins of Tauri that reach a server, and the crates
# of sockets under all of them, `mio` and `socket2`.
CRATES = frozenset(
    {
        "actix-web",
        "async-tungstenite",
        "attohttpc",
        "awc",
        "axum",
        "curl",
        "h2",
        "h3",
        "hickory-resolver",
        "hyper",
        "hyper-util",
        "isahc",
        "lettre",
        "mio",
        "quinn",
        "reqwest",
        "rocket",
        "socket2",
        "surf",
        "tauri-plugin-http",
        "tauri-plugin-updater",
        "tauri-plugin-upload",
        "tauri-plugin-websocket",
        "tiny_http",
        "tokio-tungstenite",
        "trust-dns-resolver",
        "tungstenite",
        "ureq",
        "warp",
        "websocket",
    }
)
# The platform that the program is built for, and so the one whose dependencies are read:
# "macOS on this laptop (M1, 16 GB) is the only target for now" (docs/architecture/README.md).
# A crate that the lock file holds only for another platform, as Tauri requires `reqwest`
# only on iOS and Android, is never built into the program. Nor is one that only a feature
# turned on for another platform brings in, as `reqwest` turns on tokio's `net`, and with it
# `mio` and `socket2`.
TARGET = "aarch64-apple-darwin"
# What Cargo resolves for `TARGET` alone, with the features worked out for that target: every
# package that a member of the workspace builds there, by its normal, build and development
# dependencies, one to a line, its name first. `cargo metadata` would not do alone: it leaves
# out the edges declared for another platform, but works the features out across all of them.
TREE = (
    "cargo",
    "tree",
    "--locked",
    "--offline",
    "--workspace",
    "--target",
    TARGET,
    "-e",
    "normal,build,dev",
    "--prefix",
    "none",
    "--format",
    "{p}",
)
# A line of what `TREE` prints: a package's name, `v` and its version, and what Cargo adds in
# brackets: the folder of a package of a path, `(proc-macro)`, or `(*)` for a package whose
# dependencies were printed before.
TREE_LINE = re.compile(r"(\S+) v(\d\S*)(?: \(.*\))?")
# A crate of `CRATES` that may stay among the dependencies, by name, with the reason a
# person gave. The lead writes an entry, and the owner sees it in a stage's pull request.
EXCEPTED: dict[str, str] = {}

# The modules of Python that speak to the network: the sockets under all of them and their
# encryption (`socket`, `ssl`), those of its standard library that are clients or servers
# of a protocol of the network, the clients that are packages of their own, and the
# package that fetches models from their hub. A module counts with every module under it.
MODULES = (
    "aiohttp",
    "ftplib",
    "http.client",
    "http.server",
    "httpx",
    "huggingface_hub",
    "imaplib",
    "poplib",
    "pycurl",
    "requests",
    "smtplib",
    "socket",
    "socketserver",
    "ssl",
    "urllib.request",
    "urllib3",
    "websocket",
    "websockets",
    "wsgiref.simple_server",
    "xmlrpc.client",
    "xmlrpc.server",
)
# The files that may import one, because a file of the architecture has them fetch: the
# pipeline's `fetch` (file 01 section 2.1).
MAY_FETCH = frozenset({"pipeline/src/pipeline/fetch.py"})
PYTHON_PACKAGES = ("pipeline", "speech")

# The program's own sources, where no address of another host may be written: its code,
# and the configuration of its window and of what the window's page may call.
SOURCES = ("app/src", "src-tauri/src", "crates", "src-tauri/tauri.conf.json", "src-tauri/capabilities")
# The files of `SOURCES` that are a picture, a font or a sound by their names, in small
# letters or capitals, as a component may import one from `app/src/lib/assets/`. They are
# not text, and are not read (statement 41 of unit `00.a`). An `.svg` is text, and is read.
NOT_TEXT = (
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".avif",
    ".gif",
    ".ico",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".flac",
    ".wav",
    ".mp3",
    ".ogg",
    ".opus",
)
SCHEMES = ("http", "https", "ws", "wss", "ftp", "ftps")
# The scheme; what follows `//` up to the path, where brackets are kept for an address of
# IPv6 and braces for a host put in by a template; and the rest of the address. A quote,
# a space or a round bracket ends it.
ADDRESS = re.compile(r"\b(" + "|".join(SCHEMES) + r")://([^\s/?#'\"`<>\\()]*)([^\s'\"`<>\\()]*)", re.I)
# The names of the XML namespaces that a page uses. Each has the form of an address and
# names no place that is reached: it passes when it is written whole, and only then.
NAMESPACES = frozenset(
    {
        "http://www.w3.org/2000/svg",
        "http://www.w3.org/1999/xlink",
        "http://www.w3.org/1999/xhtml",
        "http://www.w3.org/1998/Math/MathML",
        "http://www.w3.org/XML/1998/namespace",
        "http://www.w3.org/2000/xmlns/",
    }
)


def local(host: str) -> bool:
    host = host.casefold().rstrip(".")
    return host == "localhost" or host.endswith(".localhost")


def host_of(authority: str) -> str:
    """The host of the part of an address between `//` and the path."""
    host = authority.rpartition("@")[2]
    if host.startswith("["):
        return host[1 : host.find("]")] if "]" in host else host[1:]
    return host.partition(":")[0]


# ---------------------------------------------------------------------------------------
# The content security policy
# ---------------------------------------------------------------------------------------


def directives(policy: str) -> list[tuple[str, list[str]]]:
    """Each directive of a policy: its name, in small letters as CSP reads it, and its
    sources."""
    found: list[tuple[str, list[str]]] = []
    for directive in policy.split(";"):
        words = directive.split()
        if words:
            found.append((words[0].casefold(), words[1:]))
    return found


def source_host(source: str) -> str | None:
    """The host that a source of a policy names, or nothing for a keyword, a nonce, a hash
    or a scheme alone."""
    if source.startswith("'") or re.fullmatch(r"[a-z][a-z0-9+.-]*:", source, re.I):
        return None
    try:
        return urlsplit(source if "://" in source else "//" + source).hostname or source
    except ValueError:
        return source  # not a source that a browser could read: it fails as a host


def check_policy(path: str, policy: str) -> list[Failure]:
    """A failure for a policy that restricts nothing, as one that is empty or has no
    `default-src` does, and for each source that lets the window reach a host other than
    `localhost`: a host, `*`, or a scheme of the network alone.

    This is the rule for the policy for development (`devCsp`). The policy in use is held
    to it and to `check_no_host` besides (statement 32 of unit `00.a`)."""
    read = directives(policy)
    if not read:
        return [Failure(CHECK, path, 0, "the content security policy is empty, and restricts nothing")]
    failures: list[Failure] = []
    if "default-src" not in {name for name, _ in read}:
        message = "the content security policy has no `default-src`, so what it does not name may reach any host"
        failures.append(Failure(CHECK, path, 0, message))
    for name, sources in read:
        for source in sources:
            scheme = re.fullmatch(r"([a-z][a-z0-9+.-]*):", source, re.I)
            if scheme and scheme.group(1).casefold() in SCHEMES:
                message = f"`{name}` allows `{source}`, which lets the window reach any host"
                failures.append(Failure(CHECK, path, 0, message))
                continue
            host = source_host(source)
            if host is not None and (source == "*" or not local(host)):
                message = f"`{name}` names `{source}`, a host other than `localhost`"
                failures.append(Failure(CHECK, path, 0, message))
    return failures


def check_no_host(path: str, policy: str) -> list[Failure]:
    """A failure for each source of the policy in use that names `localhost` or a name
    under it: that policy names no host at all, and only the one for development may name
    this machine's. `check_policy` fails every other host."""
    failures: list[Failure] = []
    for name, sources in directives(policy):
        for source in sources:
            host = source_host(source)
            if host is not None and source != "*" and local(host):
                message = (
                    f"`{name}` names `{source}`, a host: the policy in use names none, and only the policy "
                    "for development (`devCsp`) may name `localhost`"
                )
                failures.append(Failure(CHECK, path, 0, message))
    return failures


def kind(value: object) -> str:
    """What a value read from JSON is, as a reader of the file would say it."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "a boolean"
    if isinstance(value, (int, float)):
        return "a number"
    if isinstance(value, str):
        return "a text"
    return "a list" if isinstance(value, list) else "an object"


def security_of(config: object) -> tuple[str, dict[str, object] | None]:
    """The object `app.security` of `tauri.conf.json`, which is empty where it or `app` is
    missing; or, where the file, `app` or `app.security` is not an object, what it is
    instead, and nothing: Tauri would not read the file, and the gate reads no policy."""
    if not isinstance(config, dict):
        return f"the file holds {kind(config)}, where an object is read", None
    app = config.get("app", {})
    if not isinstance(app, dict):
        return f"`app` is {kind(app)}, where an object is read", None
    security = app.get("security", {})
    if not isinstance(security, dict):
        return f"`app.security` is {kind(security)}, where an object is read", None
    return "", security


def policy_text(value: object) -> str | None:
    """A policy as Tauri reads it: a text, or an object each of whose directives gives a
    source or a list of sources, which is joined into a text. Nothing where it is not set,
    as missing or null. Any other shape raises `ValueError` with what it is: Tauri would not
    read it, and a policy that is not read restricts nothing."""
    if value is None or isinstance(value, str):
        return value
    if not isinstance(value, dict):
        raise ValueError(f"it is {kind(value)}, where a text or an object of directives is read")
    joined: list[str] = []
    for name, sources in value.items():
        if isinstance(sources, str):
            joined.append(f"{name} {sources}")
        elif isinstance(sources, list) and all(isinstance(source, str) for source in sources):
            joined.append(" ".join([name, *sources]))
        else:
            raise ValueError(f"its directive `{name}` gives {kind(sources)}, where a source or a list of sources is read")
    return "; ".join(joined)


# ---------------------------------------------------------------------------------------
# Crates
# ---------------------------------------------------------------------------------------


def check_crates(names: list[str], excepted: Mapping[str, str]) -> list[Failure]:
    """A failure for each crate that speaks to the network among `names`, unless an
    exception with a reason names it, and for each exception that no crate needs."""
    failures: list[Failure] = []
    present = sorted({name for name in names if name in CRATES})
    for name in present:
        if (excepted.get(name) or "").strip():
            continue
        message = (
            f"`{name}` speaks to the network, and is among the workspace's dependencies; "
            "tools/gate/network.py allows one only by name, with a reason"
        )
        failures.append(Failure(CHECK, LOCK, 0, message))
    for name, reason in sorted(excepted.items()):
        if name in present and reason.strip():
            continue
        if name not in present:
            message = f"the exception for `{name}` is needed by no dependency"
            failures.append(Failure(CHECK, LOCK, 0, message))
    return failures


def built(metadata: dict[str, object]) -> list[str]:
    """The names of the crates that a member of the workspace reaches, by the
    `dependencies` of `resolve.nodes`, in what `cargo metadata --format-version 1`
    prints. The members themselves are left out. A package that is listed under
    `packages` and that no member reaches is left out too."""
    names, requires, members = graph(metadata)
    seen = set(members)
    queue = deque(members)
    while queue:
        for following in requires.get(queue.popleft(), []):
            if following not in seen:
                seen.add(following)
                queue.append(following)
    return sorted({name_of(names, identifier) for identifier in seen - set(members)})


def graph(metadata: dict[str, object]) -> tuple[dict[str, str], dict[str, list[str]], list[str]]:
    """From what `cargo metadata` prints: each package's name by its ID, what each one
    requires by `resolve.nodes`, and the members of the workspace."""
    packages = metadata.get("packages")
    names = {
        str(item["id"]): str(item["name"])
        for item in (packages if isinstance(packages, list) else [])
        if isinstance(item, dict) and "id" in item and "name" in item
    }
    resolve = metadata.get("resolve")
    nodes = resolve.get("nodes") if isinstance(resolve, dict) else None
    requires = {
        str(node["id"]): [str(item) for item in node.get("dependencies") or []]
        for node in (nodes if isinstance(nodes, list) else [])
        if isinstance(node, dict) and "id" in node
    }
    members = metadata.get("workspace_members")
    return names, requires, [str(item) for item in (members if isinstance(members, list) else [])]


def name_of(names: dict[str, str], identifier: str) -> str:
    """A package's name: as `packages` gives it, else as its ID holds it. Cargo writes an
    ID as `source#name@version`, or `source#version` where the name is the folder's, and
    before Rust 1.77 as `name version (source)`."""
    if identifier in names:
        return names[identifier]
    source, hash_sign, fragment = identifier.rpartition("#")
    if not hash_sign:
        return identifier.split(" ", 1)[0]
    if "@" in fragment:
        return fragment.split("@", 1)[0]
    return source.rstrip("/").rsplit("/", 1)[-1]


def workspace_metadata(root: Path) -> dict[str, object]:
    """What `cargo metadata` prints for the program's target: `resolve` then holds only the
    edges that are declared for the target. Cargo still works the features out across every
    platform, so it may hold an edge that only a feature of another platform turns on, which
    is why `TREE` is read as well."""
    words = ["cargo", "metadata", "--locked", "--offline", "--format-version", "1", "--filter-platform", TARGET]
    environment = toolchain.offline_environment()
    done = subprocess.run(words, cwd=root, env=environment, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ValueError((done.stderr.strip() or "cargo metadata failed").splitlines()[-1])
    metadata = json.loads(done.stdout)
    if not isinstance(metadata, dict):
        raise ValueError("cargo metadata printed no object")
    return metadata


def read_tree(printed: str) -> set[str]:
    """The names of the packages in what `TREE` prints. Each line begins with a package's
    name, a package may be given more than once, and a blank line stands between the trees
    of two members of the workspace. A line of another form, or a text that names no package,
    cannot be read, and raises `ValueError`: nothing is passed over in silence."""
    names: set[str] = set()
    for number, line in enumerate(printed.splitlines(), 1):
        if not line.strip():
            continue
        read = TREE_LINE.fullmatch(line.rstrip())
        if read is None:
            raise ValueError(f"line {number} of what `cargo tree` printed names no package: {line.strip()!r}")
        names.add(read.group(1))
    if not names:
        raise ValueError("`cargo tree` printed no package")
    return names


def target_tree(root: Path) -> set[str]:
    """The names of the packages that Cargo resolves for `TARGET` alone, by `TREE`, run as
    the gate runs its other tools."""
    environment = toolchain.offline_environment()
    done = subprocess.run(list(TREE), cwd=root, env=environment, capture_output=True, text=True, check=False)
    if done.returncode != 0:
        raise ValueError((done.stderr.strip() or "cargo tree failed").splitlines()[-1])
    return read_tree(done.stdout)


def chain(names: dict[str, str], requires: dict[str, list[str]], members: list[str], target: str) -> list[str]:
    """The shortest path by which a member of the workspace requires a crate."""
    seen = set(members)
    queue = deque([[member] for member in members])
    while queue:
        path = queue.popleft()
        if name_of(names, path[-1]) == target:
            return [name_of(names, item) for item in path]
        for following in requires.get(path[-1], []):
            if following not in seen:
                seen.add(following)
                queue.append([*path, following])
    return []


def check_metadata(metadata: dict[str, object], resolved: Set[str], excepted: Mapping[str, str]) -> list[Failure]:
    """`check_crates` on the crates that `built` finds in the metadata and that `resolved`,
    what Cargo resolves for the target (`target_tree`), holds too, each failure with the
    path by which a member of the workspace requires its crate, as the metadata gives it.

    A crate that `resolved` holds, that is no member of the workspace and that `built` does
    not find, fails: the two readings disagree, and the check does not choose between
    them."""
    names, requires, members = graph(metadata)
    reached = built(metadata)
    own = {name_of(names, member) for member in members}
    shown: list[Failure] = []
    for name in sorted(resolved - set(reached) - own):
        message = (
            f"`{name}` is among what Cargo resolves for {TARGET}, but no member of the workspace reaches it "
            "in what `cargo metadata` prints: the two readings of the dependencies disagree"
        )
        shown.append(Failure(CHECK, LOCK, 0, message))
    for failure in check_crates([name for name in reached if name in resolved], excepted):
        named = re.match(r"^`([^`]+)` speaks", failure.message)
        path = chain(names, requires, members, named.group(1)) if named else []
        if path:
            failure = Failure(failure.check, failure.path, failure.line, f"{failure.message}; required by {' → '.join(path)}")
        shown.append(failure)
    return shown


def check_workspace(root: Path) -> list[Failure]:
    """The crates of the workspace, read from `cargo metadata` and from what Cargo resolves
    for the target. Where either cannot be read, the check says so and goes no further."""
    failures: list[Failure] = []
    metadata: dict[str, object] | None = None
    resolved: set[str] | None = None
    try:
        metadata = workspace_metadata(root)
    except (OSError, ValueError) as error:
        failures.append(Failure(CHECK, LOCK, 0, f"the workspace's dependencies could not be read: {error}"))
    try:
        resolved = target_tree(root)
    except (OSError, ValueError) as error:
        failures.append(Failure(CHECK, LOCK, 0, f"what Cargo resolves for {TARGET} could not be read: {error}"))
    if metadata is None or resolved is None:
        return failures
    return check_metadata(metadata, resolved, EXCEPTED)


# ---------------------------------------------------------------------------------------
# Python
# ---------------------------------------------------------------------------------------


def network_module(name: str) -> str | None:
    for module in MODULES:
        if name == module or name.startswith(module + "."):
            return module
    return None


def check_python(path: str, text: str) -> list[Failure]:
    """A failure for each import of a module of the network, unless the file may fetch."""
    if path in MAY_FETCH:
        return []
    try:
        tree = ast.parse(text, filename=path)
    except (SyntaxError, ValueError):
        # A file that is not Python imports nothing when it is run, since it cannot be;
        # the package's own tools fail it.
        return []
    failures: list[Failure] = []
    for node in ast.walk(tree):
        imported: list[str] = []
        if isinstance(node, ast.Import):
            imported = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            imported = [node.module, *[f"{node.module}.{alias.name}" for alias in node.names]]
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            called = node.func
            name = called.attr if isinstance(called, ast.Attribute) else called.id if isinstance(called, ast.Name) else ""
            if name in ("import_module", "__import__") and isinstance(node.args[0].value, str):
                imported = [node.args[0].value]
        for name in imported:
            module = network_module(name)
            if module is not None:
                message = f"it imports `{module}`, a module of the network, and is not among the files that may fetch"
                failures.append(Failure(CHECK, path, getattr(node, "lineno", 0), message))
                break
    return sorted(failures, key=lambda failure: failure.line)


# ---------------------------------------------------------------------------------------
# Addresses
# ---------------------------------------------------------------------------------------


def check_addresses(path: str, text: str) -> list[Failure]:
    """A failure for each address of a host other than `localhost` in a source file, and for
    each address whose host is not written there but put together as the program runs. The
    name of an XML namespace, written whole, is no address."""
    failures: list[Failure] = []
    for match in ADDRESS.finditer(text):
        # A full stop or a comma after an address, in a sentence, is not part of it.
        whole = match.group(0).rstrip(".,;:!?")
        if whole in NAMESPACES:
            continue
        host = host_of(match.group(2))
        written = bool(host) and not re.search(r"[{}$%]", host)
        if written and local(host):
            continue
        line = text.count("\n", 0, match.start()) + 1
        if written:
            message = f"`{whole}` is the address of a host other than `localhost`"
        else:
            begun = match.group(1) + "://" + match.group(2)
            message = f"`{begun}` begins an address whose host is not written, and may be any"
        failures.append(Failure(CHECK, path, line, message))
    return failures


# ---------------------------------------------------------------------------------------
# The whole check
# ---------------------------------------------------------------------------------------


def check_config(root: Path) -> list[Failure]:
    """The policies of `tauri.conf.json`: the one in use must be set, and is held to
    `check_policy` and `check_no_host`; the one for development, where there is one, to
    `check_policy`. Each failure is put on the line that names its policy."""
    if not (root / POLICY).is_file():
        return [Failure(CHECK, POLICY, 0, "the file is missing, and with it the content security policy")]
    text, unread = read(root, POLICY)
    try:
        config = json.loads(text)
    except json.JSONDecodeError as error:
        return [*unread, Failure(CHECK, POLICY, error.lineno, "the file cannot be read as JSON")]

    def line_of(key: str) -> int:
        return next((number for number, row in enumerate(text.splitlines(), 1) if f'"{key}"' in row), 0)

    wrong, security = security_of(config)
    if security is None:
        place = wrong.split("`")[1].rpartition(".")[2] if "`" in wrong else ""
        message = f"{wrong}, so Tauri would not read the file, and no content security policy is read"
        return [*unread, Failure(CHECK, POLICY, line_of(place) if place else 1, message)]
    failures: list[Failure] = list(unread)
    for key in ("csp", "devCsp"):
        line = line_of(key)
        try:
            policy = policy_text(security.get(key))
        except ValueError as error:
            message = f"{key}: the policy is not of a shape that Tauri reads, and restricts nothing: {error}"
            failures.append(Failure(CHECK, POLICY, line, message))
            continue
        if policy is None:
            if key == "csp":
                failures.append(Failure(CHECK, POLICY, line, "no content security policy is set"))
            continue
        found = check_policy(POLICY, policy)
        if key == "csp":
            found += check_no_host(POLICY, policy)
        failures += [Failure(f.check, f.path, line, f"{key}: {f.message}") for f in found]
    return failures


def check_one_config(root: Path) -> list[Failure]:
    """A failure for each file beside `POLICY`, among those git tracks or would track, that
    Tauri would read as configuration (`CONFIGURATIONS`), whatever it holds. Tauri reads
    only the folder itself, so a file in a folder under it is not read, and passes."""
    folder, _, own = POLICY.rpartition("/")
    names = {name.casefold(): name for name in CONFIGURATIONS}
    failures: list[Failure] = []
    for path in toolchain.files_of(root, [folder]):
        parent, _, name = path.rpartition("/")
        known = names.get(name.casefold())
        if parent != folder or path == POLICY or known is None:
            continue
        platform = CONFIGURATIONS[known]
        if known == own:
            role = (
                f"its name differs from `{own}`'s in capitals alone, and a disk that does not tell capitals from "
                "small letters, as macOS's by default does not, reads the two names as one file"
            )
        else:
            if platform is not None:
                role = f"Tauri lays this file over `{POLICY}` when it builds for {PLATFORMS[platform]}"
            else:
                role = f"Tauri reads this file as its configuration where `{POLICY}` is missing"
            if name != known:
                role += (
                    f", as `{known}`, on a disk that does not tell capitals from small letters, as macOS's by "
                    "default does not"
                )
        message = f"{role}: the configuration has one file, `{POLICY}`, whose policy alone the gate checks"
        failures.append(Failure(CHECK, path, 0, message))
    return failures


def check(root: Path) -> list[Failure]:
    failures = check_config(root) + check_one_config(root)

    failures += check_workspace(root)

    failures += check_modules(root)

    # `POLICY` is among the sources too, and a fault in reading it is told once.
    return list(dict.fromkeys(failures + check_sources(root)))


def check_modules(root: Path) -> list[Failure]:
    """`check_python` on every Python module of `PYTHON_PACKAGES` that git tracks or would
    track."""
    failures: list[Failure] = []
    for path in toolchain.files_of(root, list(PYTHON_PACKAGES)):
        if path.endswith(".py"):
            text, unread = read(root, path)
            failures += unread + check_python(path, text)
    return failures


def check_sources(root: Path) -> list[Failure]:
    """`check_addresses` on every file of `SOURCES` that git tracks or would track and that
    is text."""
    failures: list[Failure] = []
    for path, text, unread in texts(root, list(SOURCES)):
        failures += unread + check_addresses(path, text)
    return failures


def texts(root: Path, folders: list[str], check: str = CHECK) -> Iterator[tuple[str, str, list[Failure]]]:
    """Each file of the folders that git tracks or would track, but those that are a picture,
    a font or a sound by their names (`NOT_TEXT`), with what `read` gives of it for the check
    of the name `check`. `english.py` reads the web view's files with it."""
    for path in toolchain.files_of(root, folders):
        if not path.lower().endswith(NOT_TEXT):
            text, unread = read(root, path, check)
            yield path, text, unread


def read(root: Path, path: str, check: str = CHECK) -> tuple[str, list[Failure]]:
    """The text of one of the files that a check reads, and a failure that names it where it
    cannot be read or is not UTF-8: the check would otherwise pass over what it holds. A file
    that is not UTF-8 is read all the same, each byte that is not taken as a mark of its own,
    so that one stray byte hides nothing else in it. A file that git tracks and that is no
    longer there holds nothing, and is no failure."""
    try:
        data = (root / path).read_bytes()
    except FileNotFoundError:
        return "", []
    except OSError as error:
        message = f"the file cannot be read, so the check cannot tell what it holds: {error.strerror or error}"
        return "", [Failure(check, path, 0, message)]
    try:
        return data.decode("utf-8"), []
    except UnicodeDecodeError as error:
        line = data.count(b"\n", 0, error.start) + 1
        message = "the file is not UTF-8: a byte on this line cannot be read as text, and could hide what the check looks for"
        return data.decode("utf-8", errors="replace"), [Failure(check, path, line, message)]
