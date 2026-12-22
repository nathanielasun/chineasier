"""The speech service: its first line, its loop of requests and its end.

`docs/architecture/06-pronunciation-scoring.md` sections 3.3 and 4.11, and
`docs/architecture/00-contracts.md` section 9. The signatures are unit 06.11a's interface.
"""

from __future__ import annotations

from collections.abc import Callable


def ping(request: dict[str, object]) -> dict[str, object]:
    """The fields that the answer to a `ping` adds to `id` and `ok` (section 3.3)."""
    raise NotImplementedError


# The operations the service has, each by its name in a request. A later unit adds its own
# here and nowhere else: the gate's check of the seams reads this table.
OPERATIONS: dict[str, Callable[[dict[str, object]], dict[str, object]]] = {"ping": ping}


def main(arguments: list[str] | None = None) -> int:
    """Runs the service on the folder that `arguments` names, and returns its exit status.

    With no `arguments`, those of the process are taken.
    """
    raise NotImplementedError
