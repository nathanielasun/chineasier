"""Statement 6 of unit F.6, the part for statements 11, 12 and 16: the shader, the reading of the face
and the marks' clutter.

Made-up sessions in the form of `harness/F.6/SESSION.md`, with the numbers worked out by hand. A comment
of one line on a session says which wrong reckoning it catches.
"""

from __future__ import annotations

import unittest

from f6_reckon_case import Reckoned, session
from f6_sessions import FACE, SHADER, fields, frame, leg, leg_line

WHATS = ("corner", "inside", "s20", "s25", "s30", "s40")


def shader(**ok: int) -> list[str]:
    return [
        f"shader what={what} p={p} expect={expect} got={got} diff={diff} ok={ok.get(what, 1)}"
        for what, p, expect, got, diff in SHADER
    ]


class Shader(Reckoned):
    def test_s006_s011_the_six_lines_and_the_uploads_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: a diff or an ok is read from the wrong line.
        s11 = self.form(self.reckon(session()), "s011", "holds")
        self.numbers_are(s11, corner_diff=0, corner_ok=1, inside_diff=1, inside_ok=1, s20_diff=0, s25_diff=1, s30_diff=2,
                         s40_diff=3, shader_ok_count=6, uploads_max=0)  # fmt: skip

    def test_s006_s011_one_line_that_is_not_ok_fails_it(self) -> None:
        # Wrong if: a kind of line is left out of the rule.
        for what in WHATS:
            with self.subTest(what=what):
                s11 = self.form(self.reckon(session(shader=shader(**{what: 0}))), "s011", "fails")
                self.numbers_are(s11, shader_ok_count=5, **{f"{what}_ok": 0})

    def test_s006_s011_the_reckoning_reads_ok_and_does_not_work_it_out_again(self) -> None:
        # Wrong if: ok is worked out again from diff and a bound of the reckoning's own.
        lines = [x.replace("diff=3 ok=1", "diff=9 ok=1") for x in shader()]
        self.numbers_are(self.form(self.reckon(session(shader=lines)), "s011", "holds"), s40_diff=9, shader_ok_count=6)

    def test_s006_s011_where_a_kind_stands_twice_the_last_stands(self) -> None:
        # Wrong if: the first line of a kind is the one read.
        again = shader(s25=0) + ["shader what=s25 p=25 expect=215,215,215 got=215,215,215 diff=0 ok=1"]
        self.numbers_are(self.form(self.reckon(session(shader=again)), "s011", "holds"), s25_ok=1, s25_diff=0, shader_ok_count=6)
        again = shader() + ["shader what=s25 p=25 expect=215,215,215 got=100,215,215 diff=115 ok=0"]
        self.numbers_are(self.form(self.reckon(session(shader=again)), "s011", "fails"), s25_ok=0, shader_ok_count=5)

    def test_s006_s011_an_upload_in_any_frame_of_the_leg_fails_it(self) -> None:
        # Wrong if: the frames of the first second are left out here, or only the first of the leg is skipped twice.
        cases = [
            ("a counted frame", [frame(1000, 16), frame(1017, 16, uploads=2), frame(1034, 16)], 2),
            ("a frame of the first second", [frame(0, 16, uploads=5), frame(1000, 16)], 5),
            ("the most of several", [frame(1000, 16, uploads=1), frame(1017, 16, uploads=4), frame(1034, 16, uploads=3)], 4),
        ]
        for why, frames, most in cases:
            with self.subTest(why=why):
                lines = [leg_line("shader-check", secs=0), *frames]
                s11 = self.form(self.reckon(session(shader_check=lines)), "s011", "fails")
                self.numbers_are(s11, uploads_max=most)

    def test_s006_s011_a_leg_that_has_no_frame_is_enough(self) -> None:
        # Wrong if: a frame is needed, where the leg's reads are all that it has.
        s11 = self.form(self.reckon(session(shader_check=[leg_line("shader-check", secs=0)])), "s011", "holds")
        self.numbers_are(s11, uploads_max=0)

    def test_s006_s011_each_part_it_needs_is_named_when_it_is_missing(self) -> None:
        # Wrong if: a missing leg or a missing line passes.
        for change, part in (
            (dict(shader_check=None), "shader-check"),
            (dict(shader=shader()[:5]), "shader"),
            (dict(shader=shader()[1:]), "shader"),
            (dict(shader=None), "shader"),
        ):
            with self.subTest(part=part, change=len(change.get("shader") or [])):
                out = self.reckon(session(**change))
                self.lacks(out, "s011", part)
                self.others_hold(out, "s011")


class Reading(Reckoned):
    def answers(self, **changes: object) -> list[str]:
        values = dict(read_px_low=5.75, read_px_high=7.67, char_height=0.88, unmet_ink=0.4, readable=1, pale_readable=1)
        values.update(changes)
        return [f"answer name={name} value={value}" for name, value in values.items() if value is not None]

    def test_s006_s012_the_answers_and_the_open_line_give_the_numbers_of_the_form(self) -> None:
        # Wrong if: the first open line is read for the day's, or the day's line is the mid's.
        s12 = self.form(self.reckon(session()), "s012", "holds")
        self.numbers_are(s12, read_px_low=5.75, read_px_high=7.67, char_height=0.88, unmet_ink=0.4, readable=1, pale_readable=1,
                         open_day_p=7.67, open_day_whole_p=6.84, open_day_read_high=7.67, open_day_middle=1,
                         marks_px_high=5.75, marks_px_low=5.75 * 2 / 3, p_far=5.75 * 2 / 3)  # fmt: skip

    def test_s006_s012_each_of_the_two_questions_decides_it(self) -> None:
        # Wrong if: readable alone decides it, or pale_readable alone, or either is read the wrong way up.
        for changes, verdict in (
            (dict(readable=0), "fails"),
            (dict(pale_readable=0), "fails"),
            (dict(readable=0, pale_readable=0), "fails"),
            (dict(readable=1, pale_readable=1), "holds"),
        ):
            with self.subTest(changes=changes):
                numbers = self.form(self.reckon(session(answers_read=self.answers(**changes))), "s012", verdict)
                self.numbers_are(numbers, **changes)

    def test_s006_s012_marks_px_and_p_far_follow_the_lower_end_of_read_px(self) -> None:
        # Wrong if: the numbers are constants, or marks_px_low is not two thirds of its upper end.
        s12 = self.form(self.reckon(session(look=["look sheet=mid p=4"], answers_read=self.answers(read_px_low=3, read_px_high=4))), "s012", "holds")
        self.numbers_are(s12, marks_px_high=3, marks_px_low=2, p_far=2, read_px_high=4)

    def test_s006_s012_the_note_says_what_the_text_has_it_say(self) -> None:
        # Wrong if: the name keeps its underscores, a phrase is missing, or both phrases of the opening stand.
        out = self.reckon(session())
        note = self.note(out, "s012")
        for words in ("AR PL UKai CN", "marks_px", "p_far", "0.92 units", "opens on its middle", "two thirds", "a reading"):
            self.assertIn(words, note)
        self.assertNotIn("opens whole", note)
        self.assertNotIn("AR_PL_UKai_CN", note)
        self.assertIn("quad", note)
        whole = ["open sheet=day p=6.84 whole_p=6.84 how=whole read_high=7.67 kept=1", "open sheet=mid p=7.67 whole_p=2 how=middle read_high=7.67 kept=1"]
        out = self.reckon(session(open=whole))
        self.numbers_are(self.form(out, "s012", "holds"), open_day_middle=0, open_day_p=6.84)
        self.assertIn("opens whole", self.note(out, "s012"))
        self.assertNotIn("opens on its middle", self.note(out, "s012"))

    def test_s006_s012_of_several_open_lines_for_the_day_with_kept_1_the_last_stands(self) -> None:
        # Wrong if: the first line stands, or a line with kept=0 is taken for the kept values.
        lines = [
            "open sheet=day p=7.67 whole_p=6.84 how=middle read_high=7.67 kept=1",
            "open sheet=day p=6.84 whole_p=6.84 how=whole read_high=7.67 kept=1",
            "open sheet=day p=9 whole_p=6.84 how=middle read_high=9 kept=0",
        ]
        s12 = self.form(self.reckon(session(open=lines)), "s012", "holds")
        self.numbers_are(s12, open_day_p=6.84, open_day_middle=0)

    def test_s006_s012_each_part_it_needs_is_named_when_it_is_missing(self) -> None:
        # Wrong if: a missing answer, face or open line passes, or names another part.
        for name in ("read_px_low", "read_px_high", "char_height", "unmet_ink", "readable", "pale_readable"):
            with self.subTest(answer=name):
                out = self.reckon(session(answers_read=self.answers(**{name: None})))
                self.lacks(out, "s012", name)
                self.others_hold(out, "s012")
        out = self.reckon(session(face=None))
        self.lacks(out, "s012", "face")
        self.assertEqual(["face"], out.missing.get("s003"), out.stdout)
        out = self.reckon(session(open=["open sheet=day p=8 whole_p=6.84 how=whole read_high=8 kept=0"]))
        self.lacks(out, "s012", "open")
        self.others_hold(out, "s012")
        only_mid = ["open sheet=mid p=7.67 whole_p=2.1 how=middle read_high=7.67 kept=1"]
        self.lacks(self.reckon(session(open=only_mid)), "s012", "open")

    def test_s006_s012_two_parts_missing_print_one_line_naming_the_first_in_the_listed_order(self) -> None:
        # Wrong if: a line is printed for each part, or the last is named, or an answer is named after the open line.
        late = ["open sheet=day p=8 whole_p=6.84 how=whole read_high=8 kept=0"]
        cases = [
            ("read_px_high", dict(answers_read=self.answers(read_px_high=None), open=late)),
            ("read_px_low", dict(answers_read=self.answers(read_px_low=None, pale_readable=None), open=late)),
            ("readable", dict(answers_read=self.answers(readable=None, pale_readable=None))),
            ("pale_readable", dict(answers_read=self.answers(pale_readable=None), open=late)),
            ("face", dict(face=None, open=late)),
        ]
        for part, change in cases:
            with self.subTest(first=part):
                out = self.reckon(session(**change))
                self.lacks(out, "s012", part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s012 no result ")]), out.stdout)

    def test_s006_s012_the_face_that_loaded_is_named_not_the_stand_in(self) -> None:
        # Wrong if: the note names a face of its own and not the line's.
        line = fields("face", {**FACE, "name": "LXGW_WenKai_GB"})
        out = self.reckon(session(face=[line]))
        self.assertIn("LXGW WenKai GB", self.note(out, "s012"))


class Look(Reckoned):
    """The `look` line and statement 12's rule on it (decision 5 of the repair of round 5a). Its `p` is compared
    with the answer `read_px_high` as decimals as written, their difference rounded to nine places."""

    answers = Reading.answers

    def answered(self, high: str = "7.67") -> list[str]:
        return [x.replace("value=7.67", f"value={high}") for x in self.answers()]

    def test_s006_s012_a_look_at_the_kept_upper_end_holds(self) -> None:
        # Wrong if: the look line is read for another sheet's, or its p is compared with a number of the reckoning's own.
        self.form(self.reckon(session()), "s012", "holds")

    def test_s006_s012_a_look_at_another_p_than_read_px_high_fails_it(self) -> None:
        # Wrong if: the line's presence alone is enough, or p is compared with read_px_low, open's p or a tolerance.
        for p, why in (("7", "a size of its own"), ("5.75", "read_px_low"), ("6.84", "the day's whole size"),
                       ("7.68", "a hundredth over: a tolerance"), ("7.66", "a hundredth under"), ("0", "no p at all")):  # fmt: skip
            with self.subTest(p=p, why=why):
                out = self.reckon(session(look=[f"look sheet=mid p={p}"]))
                numbers = self.form(out, "s012", "fails")
                self.numbers_are(numbers, read_px_high=7.67, readable=1, pale_readable=1)
                self.others_hold(out, "s012")

    def test_s006_s012_p_and_the_answer_are_compared_as_decimals_as_written(self) -> None:
        # Wrong if: they are compared as text (7.60 is not 7.6) or as floats with no rounding to nine places.
        for p, high, verdict in (("7.670", "7.67", "holds"), ("7.67", "7.6700", "holds"), ("7.6700000004", "7.67", "holds"),
                                 ("7.6700000006", "7.67", "fails"), ("0.30", "0.3", "holds")):  # fmt: skip
            with self.subTest(p=p, answer=high):
                answers = self.answered(high)
                out = self.reckon(session(look=[f"look sheet=mid p={p}"], answers_read=answers))
                self.form(out, "s012", verdict)

    def test_s006_s012_of_several_look_lines_the_last_stands(self) -> None:
        # Wrong if: the first line stands, or any line that agrees is enough.
        out = self.reckon(session(look=["look sheet=mid p=5", "look sheet=mid p=7.67"]))
        self.form(out, "s012", "holds")
        out = self.reckon(session(look=["look sheet=mid p=7.67", "look sheet=mid p=5"]))
        self.form(out, "s012", "fails")

    def test_s006_s012_a_session_with_no_look_line_has_no_result_for_it(self) -> None:
        # Wrong if: a session without the line passes, or names another part.
        out = self.reckon(session(look=None))
        self.lacks(out, "s012", "look")
        self.others_hold(out, "s012")

    def test_s006_s012_a_look_line_with_no_answer_names_the_answer_and_not_the_look(self) -> None:
        # Wrong if: the look line is compared with an answer that is not there, or the parts are named in another order.
        out = self.reckon(session(answers_read=self.answered_without("read_px_high")))
        self.lacks(out, "s012", "read_px_high")

    def answered_without(self, name: str) -> list[str]:
        return [x for x in self.answers() if f"name={name} " not in x]

    def test_s006_s012_the_look_part_comes_after_face_and_open_in_the_order_of_the_parts(self) -> None:
        # Wrong if: two parts missing name the look before the open line.
        late = ["open sheet=day p=8 whole_p=6.84 how=whole read_high=8 kept=0"]
        out = self.reckon(session(open=late, look=None))
        self.lacks(out, "s012", "open")
        self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith("s012 no result ")]), out.stdout)


class Statement2Note(Reckoned):
    """The note of statement 2 on file 08 section 4.7's figures (decision 4 of the repair of round 5a)."""

    SAYS = ("most_wide_need", "most_wide_chars_need", "what the stage itself touches", "at its centre", "3,708", "7,976",
            "the most over the trial's slide", "with a margin")  # fmt: skip
    NEVER = ("same view", "per cent", "about 9", "9%")

    def hold_to_it(self, out, why: str) -> None:
        note = self.note(out, "s002")
        for words in self.SAYS:
            self.assertIn(words, note, f"{why}: the note lacks {words!r}")
        for words in self.NEVER:
            self.assertNotIn(words, note, f"{why}: the note has {words!r}")

    def test_s006_s002_the_note_tells_the_stages_own_count_from_4_7s_figures_over_the_slide(self) -> None:
        # Wrong if: the note keeps the old sentence that calls 4.7's figures the same view about 9 per cent over, or says nothing of them.
        self.hold_to_it(self.reckon(session()), "a session that holds")

    def test_s006_s002_the_note_has_those_words_whatever_the_verdict_and_the_fallback(self) -> None:
        # Wrong if: the words stand only where the statement holds, or the fallback's sentence pushes them out.
        stuttered = self.reckon(session(stutter_most=["answer name=stutter_most value=1"]))
        self.form(stuttered, "s002", "fails")
        self.hold_to_it(stuttered, "a statement that fails")
        trial = [x.replace("what=range ok=1 how=texture", "what=range ok=0 how=none") for x in session()["trial"]]
        culled = self.reckon(session(trial=trial))
        self.assertIn("culled in the shader", self.note(culled, "s002"))
        self.hold_to_it(culled, "a session with the fallback")


class Marks(Reckoned):
    def owner_marks(self, on: list[int], mid: list[int], **warm: int) -> list[str]:
        return leg("owner-marks", [16] * len(on), hand=1, secs=30, warm=warm, mk_on=on, mk_mid=mid)

    def test_s006_s016_the_most_marks_on_the_stage_and_half_given_way(self) -> None:
        # Wrong if: the least or the last is taken, or mk_on and mk_mid are swapped.
        s16 = self.form(self.reckon(session()), "s016", "holds")
        self.numbers_are(s16, marks_clear=1, mk_on_max=31, mk_mid_max=9)
        self.assertIn("stand-in pictures", self.note(self.reckon(session()), "s016"))

    def test_s006_s016_the_first_second_is_in_the_most(self) -> None:
        # Wrong if: only the frames counted are read, which the form does not say for this statement.
        lines = self.owner_marks([10, 12, 11], [2, 3, 1], mk_on=40, mk_mid=12)
        s16 = self.form(self.reckon(session(owner_marks=lines)), "s016", "holds")
        self.numbers_are(s16, mk_on_max=40, mk_mid_max=12)

    def test_s006_s016_the_most_is_of_the_leg_owner_marks_alone(self) -> None:
        # Wrong if: the most is taken over every leg of the session, in which other legs have marks on the stage.
        loud = leg("owner-steady", [16] * 20, hand=1, secs=60, mk_on=99, mk_mid=50)
        s16 = self.form(self.reckon(session(owner_steady=loud)), "s016", "holds")
        self.numbers_are(s16, mk_on_max=31, mk_mid_max=9)

    def test_s006_s016_a_marks_that_read_as_clutter_fails_it(self) -> None:
        # Wrong if: the answer is taken the other way up, or the frames decide it.
        out = self.reckon(session(marks_clear=["answer name=marks_clear value=0"]))
        self.numbers_are(self.form(out, "s016", "fails"), marks_clear=0, mk_on_max=31)
        self.others_hold(out, "s016")

    def test_s006_s016_each_part_it_needs_is_named_when_it_is_missing(self) -> None:
        # Wrong if: a missing leg or answer passes.
        for change, part in ((dict(owner_marks=None), "owner-marks"), (dict(marks_clear=None), "marks_clear"),
                             (dict(owner_marks=leg("owner-marks", [], hand=1)), "owner-marks")):  # fmt: skip
            with self.subTest(part=part):
                out = self.reckon(session(**change))
                self.lacks(out, "s016", part)
                self.others_hold(out, "s016")


if __name__ == "__main__":
    unittest.main()
