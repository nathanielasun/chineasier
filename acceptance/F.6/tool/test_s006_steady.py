"""Statement 6 of unit F.6, the part for statement 9: nothing blinks and nothing comes late.

Made-up sessions in the form of `harness/F.6/SESSION.md`, with the numbers worked out by hand. A
comment of one line on a session says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import NAMES, RESULT_FILES, Reckoned, session
from f6_sessions import good, PINCH_MKD, PINCH_SM, PINCH_SQ, PINCH_SR, frame, leg, leg_line, slide

SLIDES = {"slide_far": (0, 0.5, 0, 1.25, [1, 2]), "slide_read": (0.5, 0, 0, 0, [2, 3]), "slide_near": (1, 0, 0.5, 0, [1, 1])}


def pinch(sr=None, sm=None, sq=None, mkd=None) -> list[str]:
    return leg(
        "pinch-steps",
        [16] * 8,
        secs=0,
        p=[7, 8, 9, 10, 11, 12, 13, 14],
        sr=sr or PINCH_SR,
        sm=sm or PINCH_SM,
        sq=sq or PINCH_SQ,
        mkd=mkd or PINCH_MKD,
    )


class Holds(Reckoned):
    def test_s006_s009_a_session_that_holds_gives_the_numbers_the_form_names(self) -> None:
        # Wrong if: a number is worked out over the wrong frames, or a seen line of an unlisted kind or leg is counted.
        out = self.reckon(session())
        s9 = self.form(out, "s009", "holds")
        self.numbers_are(
            s9,
            slide_changed_frames=0,
            slid_lines=30,
            slid_not_ok=0,
            slid_diff_max=3,
            cover_missing=0,
            upload_frames=0,
            pinch_steps_change_max=0.06,
            pinch_steps_mkd_max=0.055,
            steady=1,
        )
        counted = {name: value for name, value in s9.items() if name.startswith("seen_")}
        self.assertEqual(32, len(counted))
        expected = {"seen_late_owner_steady": 2, "seen_flicker_owner_steady": 1, "seen_flicker_pinch_steps": 1}
        for name, value in counted.items():
            self.assertEqual(expected.get(name, 0), value, name)

    def test_s006_s009_the_seen_lines_are_reported_and_in_no_rule(self) -> None:
        # Wrong if: a flicker or a late press turns the verdict, or the counts are not by leg and kind.
        many = [f"seen what=flicker leg=slide-read at={i} p=7 cx=0 cy=0" for i in range(50)]
        s9 = self.form(self.reckon(session(seen=many)), "s009", "holds")
        self.numbers_are(s9, seen_flicker_slide_read=50, seen_late_slide_read=0, seen_flicker_owner_steady=0)
        s9 = self.form(self.reckon(session(seen=[])), "s009", "holds")
        self.assertEqual(0, sum(v for k, v in s9.items() if k.startswith("seen_")))

    def test_s006_s009_a_failing_session_leaves_the_other_results_as_they_were(self) -> None:
        out = self.reckon(session(steady=["answer name=steady value=0"]))
        self.numbers_are(self.form(out, "s009", "fails"), steady=0)
        self.others_hold(out, "s009")


class Slides(Reckoned):
    """(a): on a slide, nothing changes, every readback is as it was, and nothing is missing."""

    def slides(self, **legs: list[str]) -> dict:
        return session(**legs)

    def test_s006_s009_a_strength_that_changes_in_one_frame_of_a_slide_fails_it(self) -> None:
        # Wrong if: a strength is compared with the frame before, not the first, or one of the four is not read.
        for key, (sr, sm, sq, mk, diff) in SLIDES.items():
            name = key.replace("_", "-")
            for field in ("sr", "sm", "sq", "mk", "mkd"):
                with self.subTest(leg=name, field=field):
                    base = dict(sr=sr, sm=sm, sq=sq, mk=mk, mkd=0)
                    base[field] = [base[field]] * 99 + [base[field] + 0.01]
                    lines = slide(name, base["sr"], base["sm"], base["sq"], base["mk"], diff, mkd=base["mkd"])
                    s9 = self.form(self.reckon(session(**{key: lines})), "s009", "fails")
                    self.assertEqual(1, s9["slide_changed_frames"])

    def test_s006_s009_a_slow_drift_that_every_frame_follows_still_fails_it(self) -> None:
        # Wrong if: a frame is compared with the one before, so that a drift of 0.001 a frame passes.
        drift = [0.5 + 0.001 * i for i in range(100)]
        lines = slide("slide-read", drift, 0, 0, 0, [2, 3])
        s9 = self.form(self.reckon(session(slide_read=lines)), "s009", "fails")
        self.assertEqual(99, s9["slide_changed_frames"])

    def test_s006_s009_the_first_second_is_not_compared_and_the_first_counted_frame_is_the_pattern(self) -> None:
        # Wrong if: the warm-up frames set the pattern, or are counted as differing from it.
        lines = slide("slide-read", 0.3, 0, 0, 0, [2, 3], warm=dict(sr=0.9, sm=0.7, mk=5, mkd=0.5))
        s9 = self.form(self.reckon(session(slide_read=lines)), "s009", "holds")
        self.numbers_are(s9, slide_changed_frames=0)

    def test_s006_s009_a_readback_that_is_not_ok_fails_it(self) -> None:
        # Wrong if: slid lines are read for their diff and not their ok, or only the first leg's are read.
        for key, (sr, sm, sq, mk, diff) in SLIDES.items():
            with self.subTest(leg=key):
                lines = slide(key.replace("_", "-"), sr, sm, sq, mk, diff, bad=3)
                s9 = self.form(self.reckon(session(**{key: lines})), "s009", "fails")
                self.numbers_are(s9, slid_not_ok=1, slid_lines=30)

    def test_s006_s009_the_diff_alone_does_not_fail_it(self) -> None:
        # Wrong if: the reckoning works ok out again from diff_max and its own bound.
        lines = slide("slide-read", 0.5, 0, 0, 0, [90, 91])
        s9 = self.form(self.reckon(session(slide_read=lines)), "s009", "holds")
        self.numbers_are(s9, slid_diff_max=91, slid_not_ok=0)

    def test_s006_s009_a_cover_line_with_something_missing_fails_it_on_each_slide_leg(self) -> None:
        # Wrong if: a kind of missing is left out, or the cover lines of a slide leg are not read.
        for key, (sr, sm, sq, mk, diff) in SLIDES.items():
            for kind in ("tiles", "chars", "squares", "stitches"):
                with self.subTest(leg=key, kind=kind):
                    lines = slide(key.replace("_", "-"), sr, sm, sq, mk, diff, gone={kind: 2})
                    out = self.reckon(session(**{key: lines}))
                    s9 = self.form(out, "s009", "fails")
                    self.assertEqual(2, s9["cover_missing"])
                    # Wrong if: every cover line is summed for statement 2 too: its sum is over its four legs.
                    self.assertEqual(0, self.form(out, "s002", "holds")["cover_missing"])

    def test_s006_s009_a_slide_leg_without_a_readback_lacks_it(self) -> None:
        # Wrong if: no slid line passes for every slid line being ok.
        for key, (sr, sm, sq, mk, diff) in SLIDES.items():
            with self.subTest(leg=key):
                lines = [x for x in slide(key.replace("_", "-"), sr, sm, sq, mk, diff) if not x.startswith("slid ")]
                self.lacks(self.reckon(session(**{key: lines})), "s009", "slid")


class Uploads(Reckoned):
    """(b): nothing is written to the chip after a leg's first frame, but for a change of sheet."""

    def test_s006_s009_an_upload_in_any_leg_but_wake_fails_it(self) -> None:
        # Wrong if: only the legs of the slides are read, or only the frames counted, or a leg is left out.
        cases = [
            ("far-60k", dict(sheet="full", plates=60000, uploads=[0] * 99 + [1]), "far_60k"),
            ("owner-far", dict(sheet="full", hand=1, plates=60000, uploads=[0] * 49 + [4]), "owner_far"),
            ("owner-steady", dict(hand=1, uploads=[0] * 19 + [2]), "owner_steady"),
            ("slide-read", dict(sr=0.5, sm=0, sq=0, mk=0, plates=5000, uploads=[0] * 99 + [1]), "slide_read"),
        ]
        for name, fields, key in cases:
            with self.subTest(leg=name):
                lines = leg(name, [16] * len(fields.get("uploads", [])), **fields)
                if name == "slide-read":
                    lines = slide(name, 0.5, 0, 0, 0, [2, 3], uploads=fields["uploads"])
                s9 = self.form(self.reckon(session(**{key: lines})), "s009", "fails")
                self.assertEqual(1, s9["upload_frames"])

    def test_s006_s009_a_frame_of_the_first_second_counts_for_the_uploads(self) -> None:
        # Wrong if: the uploads are read from the frames counted alone.
        lines = leg("pinch-60k", [16] * 100, sheet="full", read_low=5.75, p=[3] * 50 + [12] * 50,
                    plates=[60000] * 50 + [8000] * 50, warm=dict(uploads=6))  # fmt: skip
        s9 = self.form(self.reckon(session(pinch_60k=lines)), "s009", "fails")
        self.assertEqual(4, s9["upload_frames"])

    def test_s006_s009_an_upload_in_each_leg_but_wake_counts_and_in_wake_does_not(self) -> None:
        # Wrong if: the reckoning keeps a list of legs and leaves one out (most-13k, shader-check, pinch-steps and
        # owner-marks among them), or reads the frames of one kind of leg alone.
        legs = [name for name in good() if name not in ("wake", "head") and good()[name][:1] and good()[name][0].startswith("leg ")]
        self.assertEqual(15, len(legs), legs)
        for name in legs:
            with self.subTest(leg=name):
                lines = list(good()[name])
                at = next(k for k, x in enumerate(lines) if x.startswith("frame at=") and float(x.split()[1][3:]) >= 1000)
                self.assertIn(" uploads=0 ", lines[at])
                lines[at] = lines[at].replace(" uploads=0 ", " uploads=1 ")
                s9 = self.form(self.reckon(session(**{name.replace("-", "_"): lines})), "s009", "fails")
                self.assertEqual(1, s9["upload_frames"])

    def test_s006_s009_the_leg_after_waking_may_write(self) -> None:
        # Wrong if: wake is held to the rule, which is for a leg that only slides or pinches.
        out = self.reckon(session(wake=leg("wake", [16] * 100, secs=10, uploads=5)))
        self.numbers_are(self.form(out, "s009", "holds"), upload_frames=0)

    def test_s006_s009_the_first_frame_after_a_change_of_sheet_may_write_and_no_other(self) -> None:
        # Wrong if: any frame after a set line is spared, or the spared frame is the one before the set line.
        def reading(*body: str) -> list[str]:
            return [leg_line("owner-read", sheet="day", hand=1, secs=600, p_from=3, p_to=48), *body]

        cases = [
            ("a value changed: its frame may not write", reading(frame(1000, 16), "set name=char_height value=0.9 at=1 p=7", frame(1017, 40, uploads=3)), 1),
            ("the second frame after a sheet change may not write", reading(frame(1000, 16), "set name=sheet value=mid at=1 p=7", frame(1017, 40, uploads=3), frame(1034, 16, uploads=3)), 1),
            ("the frame before a sheet change may not write", reading(frame(1000, 16, uploads=3), "set name=sheet value=mid at=1 p=7", frame(1017, 16)), 1),
            ("the frame after a sheet change may", reading(frame(1000, 16), "set name=sheet value=mid at=1 p=7", frame(1017, 40, uploads=3), frame(1034, 16)), 0),
            ("each change of sheet spares its own frame", reading(frame(1000, 16), "set name=sheet value=mid at=1 p=7", frame(1017, 40, uploads=3), "set name=sheet value=day at=2 p=7", frame(1034, 40, uploads=2)), 0),
        ]
        for why, lines, count in cases:
            with self.subTest(why=why):
                s9 = self.form(self.reckon(session(owner_read=lines)), "s009", "fails" if count else "holds")
                self.assertEqual(count, s9["upload_frames"])

    def test_s006_s009_a_sheet_change_spares_no_frame_of_another_leg(self) -> None:
        # Wrong if: the sparing of owner-read is taken for every leg.
        lines = leg("owner-steady", [16] * 20, hand=1, secs=60, uploads=[0, 0, 3] + [0] * 17)
        lines.insert(7, "set name=sheet value=mid at=1 p=7")
        s9 = self.form(self.reckon(session(owner_steady=lines)), "s009", "fails")
        self.assertEqual(1, s9["upload_frames"])


class Pinch(Reckoned):
    """(c): through a pinch every strength fades, by at most 0.1 between frames."""

    def test_s006_s009_a_change_of_0_1_is_allowed_and_one_over_it_fails(self) -> None:
        # Wrong if: the bound is under 0.1, or the change is worked in floats (0.8 less 0.7 is over 0.1 there).
        for field in ("sr", "sm", "sq"):
            for after, verdict, change in ((0.8, "holds", 0.1), (0.8001, "fails", 0.1001)):
                with self.subTest(field=field, after=after):
                    parts = session(pinch_steps=pinch(**{field: [0.7] + [after] * 7}))
                    s9 = self.form(self.reckon(parts), "s009", verdict)
                    self.numbers_are(s9, pinch_steps_change_max=change)

    def test_s006_s009_the_largest_change_is_the_largest_of_the_three_strengths(self) -> None:
        # Wrong if: only sr is read, or the change is signed (a fall is a change as a rise is).
        s9 = self.form(self.reckon(session(pinch_steps=pinch(sm=[0.9, 0.9, 0.82, 0.82, 0.82, 0.82, 0.82, 0.82]))), "s009", "holds")
        self.numbers_are(s9, pinch_steps_change_max=0.08)
        s9 = self.form(self.reckon(session(pinch_steps=pinch(sq=[0.0, 0.0, 0.2, 0.0, 0.0, 0.0, 0.0, 0.0]))), "s009", "fails")
        self.numbers_are(s9, pinch_steps_change_max=0.2)

    def test_s006_s009_a_mark_that_changes_by_more_than_0_1_in_a_frame_fails_it(self) -> None:
        # Wrong if: mkd is read on the slides alone.
        for mkd, verdict in (([0, 0, 0.1, 0, 0, 0, 0, 0], "holds"), ([0, 0, 0.1001, 0, 0, 0, 0, 0], "fails")):
            with self.subTest(mkd=mkd[2]):
                s9 = self.form(self.reckon(session(pinch_steps=pinch(mkd=mkd))), "s009", verdict)
                self.numbers_are(s9, pinch_steps_mkd_max=mkd[2])

    def test_s006_s009_the_frames_of_the_first_second_are_in_the_pinchs_changes(self) -> None:
        # Wrong if: the changes are read from the frames counted alone: SESSION.md has them over all frame lines.
        lines = pinch()
        last_of_first_second = next(k for k, x in enumerate(lines) if x.startswith("frame at=999 "))
        self.assertIn(" sr=0 ", lines[last_of_first_second])
        lines[last_of_first_second] = lines[last_of_first_second].replace(" sr=0 ", " sr=0.4 ")
        s9 = self.form(self.reckon(session(pinch_steps=lines)), "s009", "fails")
        self.numbers_are(s9, pinch_steps_change_max=0.4, pinch_steps_mkd_max=0.055)
        lines = pinch()
        self.assertIn(" mkd=0 ", lines[last_of_first_second])
        lines[last_of_first_second] = lines[last_of_first_second].replace(" mkd=0 ", " mkd=0.3 ")
        s9 = self.form(self.reckon(session(pinch_steps=lines)), "s009", "fails")
        self.numbers_are(s9, pinch_steps_mkd_max=0.3, pinch_steps_change_max=0.06)

    def test_s006_s009_the_pinch_needs_two_frames(self) -> None:
        # Wrong if: a leg of one frame passes for a pinch with no change.
        one = [leg_line("pinch-steps", secs=0), frame(1000, 16)]
        self.lacks(self.reckon(session(pinch_steps=one)), "s009", "pinch-steps")


class Answer(Reckoned):
    def test_s006_s009_a_session_that_does_not_say_it_was_steady_fails_it(self) -> None:
        # Wrong if: the answer is not read, or 0 is taken as yes.
        s9 = self.form(self.reckon(session(steady=["answer name=steady value=0"])), "s009", "fails")
        self.assertEqual(0, s9["steady"])


class Lacking(Reckoned):
    def test_s006_s009_each_part_it_needs_is_named_when_it_is_missing(self) -> None:
        # Wrong if: a missing leg or answer passes for a steady sheet.
        for key, part in (
            ("slide_far", "slide-far"),
            ("slide_read", "slide-read"),
            ("slide_near", "slide-near"),
            ("pinch_steps", "pinch-steps"),
            ("steady", "steady"),
        ):
            with self.subTest(part=part):
                out = self.reckon(session(**{key: None}))
                self.lacks(out, "s009", part)
                names = NAMES["s002"] - {n for n in NAMES["s002"] if n.startswith("slide_read_")} if key == "slide_read" else None
                for other in RESULT_FILES:
                    if other != "s009":
                        self.form(out, other, "holds", names if other == "s002" else None)

    def test_s006_s009_a_slide_leg_with_only_a_first_second_is_missing(self) -> None:
        # Wrong if: a leg with no frame counted passes with every change 0.
        out = self.reckon(session(slide_near=leg("slide-near", [], sr=1, sm=0, sq=0.5, mk=0)))
        self.lacks(out, "s009", "slide-near")


if __name__ == "__main__":
    unittest.main()
