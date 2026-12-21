"""Statement 6 of unit F.6, the part for statement 19 and a slow call: a `taps-off why=slow` line fails it wherever it stands.

The lead's decision 12 of the repair of round 5c: statement 19 fails on a `taps-off why=slow` line anywhere in the session,
with or without the leg `owner-taps` and the answer `tap_form` (SESSION.md, "Statement 19" and "A slow call in `taps-free`,
and statements 13, 15 and 18"). The sessions here are ones the harness can write (the plan's section 2, "Where a tap call takes
too long"): the call that is slow is never the first made in the start (decision 13), the leg in which it came goes on to its
end with no tap, the leg's own question is asked, and every part still to come that needs a tap is left out, so that no
`taps-held`, `taps-kinds` or `owner-taps` stands after a slow call in `taps-free`, and no `taps-kinds` or `owner-taps` after
one in `taps-held`; `named-taps` is sat with no tap (`taps form=0`, every `choice` `taps=0`, no `pass` or `tap` line).
A comment of one line on a session says which wrong reckoning it catches. These tests fail until the builder's repair.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import S13, S13_TAPS, S15, S15_LONG, S15_MAX, Reckoned
from f6_sessions_c import (
    FREE_BASE,
    FREE_PRESSES,
    FREE_TAPS,
    HELD_BASE,
    HELD_TAPS,
    held,
    held_pad,
    named_c,
    probe_leg,
    session_c,
    taps_named_rows,
)

SLOW = "taps-off why=slow at=4500 call_us=61000"
# The second call made in the start is the slow one: the first (412 us) did not set the breaker, and nothing is asked after.
SLOW_FREE_TAPS = [FREE_TAPS[0], (4500, 1, 0, 0, 61000)]
SLOW_HELD_TAPS = [HELD_TAPS[0], (6000, 1, 1, 1, 61000)]
S15_NAMES = S15 | S15_MAX | S15_LONG
S13_NAMES = S13 | S13_TAPS


def with_line(lines: list[str], after_seq: int, line: str) -> list[str]:
    """`line` put directly after the `tap` line of that `seq`."""
    at = next(k for k, x in enumerate(lines) if x.startswith(f"tap seq={after_seq} "))
    return lines[: at + 1] + [line] + lines[at + 1 :]


def untapped_named() -> list[str]:
    """`named-taps` sat with no tap: its `taps` line says form 0 and its twenty choices say `taps=0`."""
    return held(named_c("named-taps", [{**row, "taps": 0} for row in taps_named_rows()], taps=0))


def slow_in_free() -> dict[str, list[str]]:
    """A session of 5c in which the second call of `taps-free` was slow: no taps-held, taps-kinds or owner-taps, none of their answers."""
    free = with_line(probe_leg("taps-free", FREE_BASE, SLOW_FREE_TAPS, FREE_PRESSES[:2], seq0=1, secs=24), 2, SLOW)
    parts = dict(
        taps_free=free, taps_held=None, felt_held=None, taps_kinds=None, kinds_answers=None, owner_taps=None,
        named_taps=untapped_named(), pad_jsonl=held_pad()[:1],
    )  # fmt: skip
    return session_c(**parts)


def slow_in_held() -> dict[str, list[str]]:
    """The slow call was the second of `taps-held`: the leg stands with the taps made until then, `felt_held` is answered, and
    the kinds and part 4 are left out."""
    leg = with_line(probe_leg("taps-held", HELD_BASE, SLOW_HELD_TAPS, [3400, 6400], seq0=7, secs=40), 8, SLOW)
    taps = [HELD_TAPS[0], SLOW_HELD_TAPS[1]]
    return session_c(
        taps_held=held(leg), taps_kinds=None, kinds_answers=None, owner_taps=None, named_taps=untapped_named(),
        pad_jsonl=held_pad(after=(), before=(), clicks=(), pressure_after=(), pressure_before=(), taps=taps),
    )  # fmt: skip


def slow_in_kinds() -> dict[str, list[str]]:
    """The slow call was the second of `taps-kinds`: its three answers are asked, and part 4 is left out."""
    parts = session_c(owner_taps=None, named_taps=untapped_named())
    parts["taps-kinds"] = parts["taps-kinds"][:-1] + [SLOW] + parts["taps-kinds"][-1:]
    return parts


class SlowCall(Reckoned):
    def test_s006_s019_a_slow_call_in_taps_free_fails_with_no_leg_and_no_tap_form(self) -> None:
        # Wrong if: a slow line without the leg `owner-taps` and the answer `tap_form` gives no result naming the leg.
        out = self.only_c(slow_in_free())
        s19 = self.form(out, "s019", "fails", {"taps_off_slow"})
        self.numbers_are(s19, taps_off_slow=1)

    def test_s006_s019_a_slow_call_in_taps_held_fails_with_no_leg_and_no_tap_form(self) -> None:
        # Wrong if: only a slow line in the leg's own session is read, or the answers of the held stretch are numbers of it.
        out = self.only_c(slow_in_held())
        s19 = self.form(out, "s019", "fails", {"taps_off_slow"})
        self.numbers_are(s19, taps_off_slow=1)

    def test_s006_s019_a_slow_call_in_taps_kinds_fails_and_gives_the_kinds_answers_beside_it(self) -> None:
        # Wrong if: the answers of the kinds, which the session holds, are left out of the numbers, or are asked of the leg.
        out = self.only_c(slow_in_kinds())
        s19 = self.form(out, "s019", "fails", {"taps_off_slow", "patterns_differ", "softest", "main_kind"})
        self.numbers_are(s19, taps_off_slow=1, patterns_differ=1, softest=3, main_kind=2)

    def test_s006_s019_a_slow_line_fails_it_with_the_leg_there_and_no_tap_form(self) -> None:
        # Wrong if: the verdict of a slow line waits for the answer `tap_form`, which a session that has the leg may still lack.
        parts = session_c()
        parts["owner-taps"] = [x for x in parts["owner-taps"] if not x.startswith(("answer name=tap_form ", "answer name=tap_value "))]
        parts["owner-taps"] = parts["owner-taps"][:-1] + [SLOW] + parts["owner-taps"][-1:]
        out = self.only_c(parts)
        self.assertEqual("fails", out.results["s019"]["verdict"], out.describe())
        self.numbers_are(out.results["s019"]["numbers"], taps_off_slow=1)

    def test_s006_s013_and_s015_of_a_slow_session_read_their_own_legs(self) -> None:
        # Satisfied by the code as it stands (it pins what must stay). Wrong if: the slow line, or the missing legs of part 3 and 4, touches the verdict of 13 or 15.
        out = self.only_c(slow_in_free())
        s13 = self.form(out, "s013", "holds", S13_NAMES)
        self.numbers_are(s13, heavy_choices=20, heavy_right=19)
        self.form(out, "s015", "holds", S15_NAMES)

    def test_s006_s018_of_a_slow_call_in_taps_free_has_no_result_naming_taps_held(self) -> None:
        # Satisfied by the code as it stands (it pins what must stay). Wrong if: the missing leg is read as a failure, or `pad.jsonl`'s device line is named first, or a result is written.
        out = self.only_c(slow_in_free())
        self.lacks(out, "s018", "taps-held")

    def test_s006_s018_of_a_slow_call_in_taps_held_has_no_result_naming_taps_for_the_taps_missing(self) -> None:
        # Satisfied by the code as it stands (it pins what must stay). Wrong if: two taps made are enough, or the leg's slow call makes the leg count as not there.
        out = self.only_c(slow_in_held())
        self.lacks(out, "s018", "taps")

    def test_s006_the_slow_line_is_read_whichever_leg_it_stands_in(self) -> None:
        # Satisfied by the code as it stands (it pins what must stay). Wrong if: `read taps_off` is the line of one leg alone.
        for name, parts in (("taps-free", slow_in_free()), ("taps-held", slow_in_held()), ("taps-kinds", slow_in_kinds())):
            with self.subTest(leg=name):
                self.assertEqual("slow", self.only_c(parts).read["taps_off"])


if __name__ == "__main__":
    unittest.main()
