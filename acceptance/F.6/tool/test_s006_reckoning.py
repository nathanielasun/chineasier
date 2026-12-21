"""Statement 6 of unit F.6, the part for statements 1 to 5: the reckoning gives each result from a
session's log.

Each test writes a made-up session in the form of `harness/F.6/SESSION.md`, runs the reckoning
and reads what it wrote. The numbers that are expected are worked out by hand and written as
literals. A comment of one line on a made-up session says which wrong reckoning it catches.
Statement 9 is in `test_s006_steady.py` and statements 11, 12 and 16 in `test_s006_new.py`.
"""

from __future__ import annotations

import sys
import unittest

from f6_reckon_case import ALL_FILES, FROM_C, FROM_D, NAMES, RESULT_FILES, ROUND_A_ONLY, S2, S3, S4, S4_WAKE, S9, S11, Reckoned, leg_names, session
from f6_sessions import ATLAS, CONTEXT, FACE, cover, fields, frame, leg, leg_line, replies, slide as slide_lines
from f6_sessions_b import scripted
from f6_support import RECKON, run, said


class Holds(Reckoned):
    def test_s006_a_session_that_holds_gives_ten_results_that_hold(self) -> None:
        # Wrong if: a result is not written for each statement, or a number is not what the lines give.
        out = self.both(session())
        self.assertEqual([f"{name}.json" for name in RESULT_FILES], out.files)
        s1 = self.form(out, "s001", "holds")
        self.numbers_are(s1, far_60k_median_ms=16, far_60k_p95_ms=16, far_60k_p99_ms=16, far_60k_over_20_share=0,
                         far_60k_over_42_frames=0, far_60k_longest_ms=16, far_60k_frames=100, far_60k_plates_min=60000,
                         far_60k_chars_max=0)  # fmt: skip
        self.numbers_are(s1, pinch_60k_median_ms=16, pinch_60k_p95_ms=18, pinch_60k_p99_ms=18, pinch_60k_over_20_share=0,
                         pinch_60k_over_42_frames=0, pinch_60k_longest_ms=18, pinch_60k_frames=100, pinch_60k_plates_min=8000,
                         pinch_60k_chars_max=0, pinch_60k_far_frames=50, pinch_60k_far_plates_min=60000)  # fmt: skip
        self.numbers_are(s1, owner_far_median_ms=16, owner_far_p95_ms=19, owner_far_p99_ms=19, owner_far_over_20_share=0,
                         owner_far_longest_ms=19, owner_far_frames=50, owner_far_plates_min=60000, stutter_far=0)  # fmt: skip
        s2 = self.form(out, "s002", "holds")
        self.numbers_are(s2, most_13k_median_ms=16, most_13k_frames=100, most_13k_plates_min=13000, most_13k_chars_max=9100,
                         most_60k_plates_min=60000, most_60k_chars_max=8100, most_wide_plates_min=13000, most_wide_chars_max=7900,
                         owner_most_p95_ms=17, owner_most_p99_ms=17, owner_most_longest_ms=17, owner_most_frames=30,
                         owner_most_chars_max=8200, slide_read_frames=100, slide_read_plates_min=5000, slide_read_median_ms=16)  # fmt: skip
        self.numbers_are(s2, most_13k_tiles_need_max=5000, most_13k_chars_need_max=11000, most_60k_tiles_need_max=5100,
                         most_60k_chars_need_max=11200, most_wide_tiles_need_max=3800, most_wide_chars_need_max=8100,
                         owner_most_tiles_need_max=4000, owner_most_chars_need_max=9000, most_wide_need=3700,
                         most_wide_chars_need=7900, cover_missing=0, stutter_most=0)  # fmt: skip
        s3 = self.form(out, "s003", "holds")
        self.numbers_are(s3, **{k: v for k, v in ATLAS.items()})
        self.numbers_are(s3, bytes_per_page=22369621, face_loaded=1, face_stand_in=0, face_missing=0, trial_r8_ok=1, trial_mipmaps_ok=1)
        s4 = self.form(out, "s004", "holds")
        self.numbers_are(s4, context_lost=1, context_restored=1, context_renewed=0, renewed_ok=1, pixel_ok=1, lock_screen=0,
                         no_context=0, sheet_back=1, wake_median_ms=16, wake_over_20_share=0.05, wake_longest_ms=25)  # fmt: skip
        s5 = self.form(out, "s005", "holds")
        self.numbers_are(s5, reply_median_ms=55, reply_longest_ms=200, reply_bytes=16834411, reply_rust_ms=5.5,
                         binary_median_ms=5.5, binary_longest_ms=40, binary_bytes=9000500, binary_rust_ms=1,
                         mid_reply_median_ms=5.5, mid_reply_longest_ms=10, mid_reply_bytes=2000004, mid_reply_rust_ms=1.5,
                         mid_binary_median_ms=1, mid_binary_longest_ms=1, mid_binary_bytes=800000, mid_binary_rust_ms=0.5,
                         mismatches=0)  # fmt: skip
        for name in ("s009", "s011", "s012", "s016"):
            self.form(out, name, "holds")
        # The five statements that draw on round 5c or 5d are the only ones with no result, each in the form's words (5c's three
        # name round 5c, 19 and 21 round 5d).
        self.assertEqual(
            sorted([f"{name} no result round-5c (no session of round 5c was given)" for name in FROM_C]
                   + [f"{name} no result round-5d (no session of round 5d was given)" for name in FROM_D]),
            sorted(line for line in out.stdout.splitlines() if " no result " in line),
            out.stdout,
        )

    def test_s006_the_notes_say_what_the_form_says(self) -> None:
        # Wrong if: a note is missing its words, or the words of a fallback stand where no fallback was taken.
        out = self.both(session())
        self.form(out, "s001", "holds")
        self.assertIn("mains power", self.note(out, "s001"))
        self.assertIn("mains power", self.note(out, "s002"))
        for name in ("s001", "s002"):
            self.assertNotIn("culled in the shader", self.note(out, name))
        self.assertIn("AR PL UKai CN", self.note(out, "s003"))
        self.assertNotIn("AR_PL_UKai_CN", self.note(out, "s003"))
        self.assertIn("worked out from what was uploaded", self.note(out, "s003"))
        self.assertIn("widened pool", self.note(out, "s005"))
        broken = ["trial what=r8 ok=1 how=none ms=0 frames=0", "trial what=mipmaps ok=1 how=none ms=0 frames=0",
                  "trial what=instanced ok=1 how=none ms=12.1 frames=120", "trial what=range ok=0 how=none ms=0 frames=0",
                  "trial what=cull ok=1 how=none ms=15.2 frames=120"]  # fmt: skip
        out = self.both(session(trial=broken))
        self.form(out, "s001", "holds")
        for name in ("s001", "s002"):
            self.assertIn("culled in the shader", self.note(out, name))
            self.assertIn("not 4.15's means", self.note(out, name))
        self.form(out, "s003", "holds")


class Numbers(Reckoned):
    def test_s006_percentiles_median_and_counts_by_the_rules_of_the_form(self) -> None:
        # Wrong if: a percentile takes the place below the rank, the median of an even count is not the mean
        # of the middle two, a time is over 20 at 20, or over 42 at 42.
        scrambled = [(i * 37) % 100 + 1 for i in range(100)]  # 1 to 100, each once, in no order
        parts = session(
            far_60k=leg("far-60k", scrambled, sheet="full", plates=60000),
            pinch_60k=leg("pinch-60k", [50, 10, 30, 20, 40], sheet="full", plates=60000),
            owner_far=leg("owner-far", [10, 1, 3, 2], sheet="full", hand=1, plates=60000),
        )
        s1 = self.form(self.both(parts), "s001", "fails")
        self.numbers_are(s1, far_60k_median_ms=50.5, far_60k_p95_ms=95, far_60k_p99_ms=99, far_60k_over_20_share=0.8,
                         far_60k_over_42_frames=58, far_60k_longest_ms=100, far_60k_frames=100)  # fmt: skip
        self.numbers_are(s1, pinch_60k_median_ms=30, pinch_60k_p95_ms=50, pinch_60k_p99_ms=50, pinch_60k_over_20_share=0.6,
                         pinch_60k_over_42_frames=1, pinch_60k_longest_ms=50, pinch_60k_frames=5)  # fmt: skip
        self.numbers_are(s1, owner_far_median_ms=2.5, owner_far_p95_ms=10, owner_far_p99_ms=10, owner_far_over_20_share=0,
                         owner_far_over_42_frames=0, owner_far_longest_ms=10, owner_far_frames=4)  # fmt: skip

    def test_s006_the_first_second_is_left_out_and_a_frame_at_1000_is_in(self) -> None:
        # Wrong if: a frame before 1000 ms is counted, or one at 1000 is not.
        far = [
            leg_line("far-60k", sheet="full", p_from=4, p_to=4),
            frame(0, 900, p=4, plates=1, chars=0),
            frame(999, 500, p=4, plates=2, chars=0),
            frame(1000, 50, p=4, plates=60000, chars=7),
            frame(1017, 10, p=4, plates=60001, chars=5),
        ]
        s1 = self.form(self.both(session(far_60k=far)), "s001", "fails")
        self.numbers_are(s1, far_60k_frames=2, far_60k_longest_ms=50, far_60k_median_ms=30, far_60k_plates_min=60000,
                         far_60k_chars_max=7, far_60k_over_42_frames=1, far_60k_over_20_share=0.5)  # fmt: skip

    def test_s006_a_field_or_a_keyword_the_form_does_not_list_is_left_out(self) -> None:
        # Wrong if: a field of a line that the form does not list, or a line of a keyword it does not list, spoils a number.
        far = [leg_line("far-60k", sheet="full", p_from=4, p_to=4, extra=1)]
        far += [frame(1000 + 17 * i, 16, plates=60000, chars=0) + " unlisted=zz" for i in range(2)]
        far.insert(2, "window width=1400 height=900")
        s1 = self.form(self.both(session(far_60k=far)), "s001", "holds")
        self.numbers_are(s1, far_60k_frames=2, far_60k_median_ms=16)


class Statement1(Reckoned):
    RULE = [
        # (times of the leg, verdict, over_20_share, over_42_frames, what it catches)
        ([17] * 100, "holds", 0, 0, "a median of 17 is allowed: at most, not under"),
        ([18] * 100, "fails", 0, 0, "a median of 18 is over the rule"),
        ([16] * 95 + [21] * 5, "holds", 0.05, 0, "5 in 100 over 20 ms is allowed"),
        ([16] * 94 + [21] * 6, "fails", 0.06, 0, "6 in 100 over 20 ms is over the rule"),
        ([16] * 90 + [20] * 10, "holds", 0, 0, "a frame of 20 ms is not over 20"),
        ([16] * 98 + [43] * 2, "holds", 0.02, 2, "2 frames over 42 ms are allowed"),
        ([16] * 97 + [43] * 3, "fails", 0.03, 3, "3 frames over 42 ms are over the rule"),
        ([16] * 95 + [42] * 5, "holds", 0.05, 0, "a frame of 42 ms is not over 42"),
    ]

    def test_s006_s001_the_frame_rule_in_each_of_its_conditions_for_each_leg(self) -> None:
        for leg_name, extra in (("far-60k", dict(sheet="full", plates=60000)), ("owner-far", dict(sheet="full", hand=1, plates=60000))):
            for times, verdict, share, over42, why in self.RULE:
                with self.subTest(leg=leg_name, why=why):
                    key = leg_name.replace("-", "_")
                    s1 = self.form(self.both(session(**{key: leg(leg_name, times, **extra)})), "s001", verdict)
                    self.numbers_are(s1, **{f"{key}_over_20_share": share, f"{key}_over_42_frames": over42})

    def test_s006_s001_each_of_the_three_legs_is_in_the_rule(self) -> None:
        # Wrong if: the verdict reads one leg or two, and not all three.
        for key, name, extra in (
            ("far_60k", "far-60k", dict(sheet="full", plates=60000)),
            ("pinch_60k", "pinch-60k", dict(sheet="full", p=[3] * 100, plates=60000)),
            ("owner_far", "owner-far", dict(sheet="full", hand=1, plates=60000)),
        ):
            with self.subTest(leg=name):
                s1 = self.form(self.both(session(**{key: leg(name, [18] * 100, **extra)})), "s001", "fails")
                self.numbers_are(s1, **{f"{key}_median_ms": 18})

    def test_s006_s001_every_counted_frame_of_the_far_leg_has_all_60000_plates(self) -> None:
        # Wrong if: the plates of the leg are judged by their median or their most, not their least.
        out = self.both(session(far_60k=leg("far-60k", [16] * 100, sheet="full", plates=[60000] * 99 + [59999])))
        self.numbers_are(self.form(out, "s001", "fails"), far_60k_plates_min=59999)

    def test_s006_s001_the_plates_of_the_pinch_count_only_under_the_lower_end_of_read_px(self) -> None:
        # Wrong if: every frame of the pinch must have 60,000 plates, or the bound is at most and not under.
        base = dict(sheet="full", read_low=5.75, read_high=7.67)
        cases = [
            # (p, plates, verdict, frames under, least plates under)
            ([3] * 49 + [5.74] + [12] * 50, [60000] * 49 + [59999] + [8000] * 50, "fails", 50, 59999),
            ([3] * 49 + [5.75] + [12] * 50, [60000] * 49 + [100] + [8000] * 50, "holds", 49, 60000),
            ([12] * 100, [8000] * 100, "fails", 0, 0),
        ]
        for p, plates, verdict, frames, least in cases:
            with self.subTest(frames=frames):
                parts = session(pinch_60k=leg("pinch-60k", [16] * 100, p=p, plates=plates, **base))
                s1 = self.form(self.both(parts), "s001", verdict)
                self.numbers_are(s1, pinch_60k_far_frames=frames, pinch_60k_far_plates_min=least)

    def test_s006_s001_the_lower_end_of_read_px_is_the_one_the_leg_line_gives(self) -> None:
        # Wrong if: the bound is a constant of 6, or the owner-set value is not read.
        parts = session(pinch_60k=leg("pinch-60k", [16] * 100, sheet="full", read_low=3.5, read_high=4.7, p=[3] * 50 + [4] * 50,
                                      plates=[60000] * 50 + [100] * 50))  # fmt: skip
        s1 = self.form(self.both(parts), "s001", "holds")
        self.numbers_are(s1, pinch_60k_far_frames=50, pinch_60k_far_plates_min=60000)

    def test_s006_s001_a_stutter_fails_it(self) -> None:
        # Wrong if: the owner's answer is read as 1 meaning that it was smooth.
        s1 = self.form(self.both(session(stutter_far=["answer name=stutter_far value=1"])), "s001", "fails")
        self.assertEqual(1, s1["stutter_far"])

    def test_s006_s001_a_failing_session_leaves_the_other_results_as_they_were(self) -> None:
        out = self.both(session(stutter_far=["answer name=stutter_far value=1"]))
        self.others_hold(out, "s001")


class Statement2(Reckoned):
    def test_s006_s002_the_frame_rule_for_each_of_its_four_legs(self) -> None:
        # Wrong if: a leg of the four is left out of the rule, such as the owner's.
        extra = {
            "most_13k": dict(sheet="mid", plates=13000, chars=8000),
            "most_60k": dict(sheet="full", plates=60000, chars=8000),
            "most_wide": dict(sheet="mid", plates=13000, chars=8000),
            "owner_most": dict(sheet="full", hand=1, plates=60000, chars=8000),
        }
        for key, more in extra.items():
            name = key.replace("_", "-")
            with self.subTest(leg=name):
                parts = session(**{key: leg(name, [18] * 100, **more) + [cover("1500.2", 100, 200)]})
                s2 = self.form(self.both(parts), "s002", "fails")
                self.numbers_are(s2, **{f"{key}_median_ms": 18, f"{key}_tiles_need_max": 100})

    def test_s006_s002_every_cover_line_of_the_four_legs_needs_all_its_missing_0(self) -> None:
        # Wrong if: a kind of missing is left out of the sum, or a leg's cover lines are not read.
        for key, name, more in (
            ("most_13k", "most-13k", dict(sheet="mid", plates=13000, chars=8000)),
            ("owner_most", "owner-most", dict(sheet="full", hand=1, plates=60000, chars=8200)),
        ):
            for kind in ("tiles", "chars", "squares", "stitches"):
                with self.subTest(leg=name, kind=kind):
                    parts = session(**{key: leg(name, [16] * 30, **more) + [cover("500.1", 4000, 9000), cover("1500.2", 4000, 9000, {kind: 1})]})
                    out = self.both(parts)
                    s2 = self.form(out, "s002", "fails")
                    self.assertEqual(1, s2["cover_missing"])
                    # Wrong if: every cover line of the session is summed: statement 9's is over the three slide legs.
                    self.assertEqual(0, self.form(out, "s009", "holds")["cover_missing"])
        parts = session(most_wide=leg("most-wide", [16] * 100, sheet="mid", plates=13000, chars=7900) + [
            cover("500.1", 3700, 7900, dict(squares=2, stitches=1)), cover("1500.2", 3800, 8100, dict(tiles=4))])  # fmt: skip
        out = self.both(parts)
        self.assertEqual(7, self.form(out, "s002", "fails")["cover_missing"])
        self.assertEqual(0, self.form(out, "s009", "holds")["cover_missing"])

    def test_s006_s002_a_cover_line_of_another_leg_is_not_in_its_sum(self) -> None:
        # Wrong if: the sum is over every cover line of the session, or over a leg that statement 2 does not name.
        stray = leg("far-60k", [16] * 100, sheet="full", plates=60000) + [cover("500.1", 10, 20, dict(tiles=5, chars=6))]
        slide = slide_lines("slide-read", 0.5, 0, 0, 0, [2, 3], gone={"stitches": 3})
        out = self.both(session(far_60k=stray, slide_read=slide))
        self.assertEqual(0, self.form(out, "s002", "holds")["cover_missing"])
        self.assertEqual(3, self.form(out, "s009", "fails")["cover_missing"])

    def test_s006_s002_the_wide_stage_need_is_the_first_cover_line_and_the_others_their_most(self) -> None:
        # Wrong if: the wide stage's need is the most of its lines, or the first of the file's last leg.
        parts = session(most_wide=leg("most-wide", [16] * 100, sheet="mid", plates=13000, chars=7900) + [
            cover("500.1", 3600, 7700), cover("1500.2", 3900, 8300), cover("2500.3", 3800, 8000)])  # fmt: skip
        s2 = self.form(self.both(parts), "s002", "holds")
        self.numbers_are(s2, most_wide_need=3600, most_wide_chars_need=7700, most_wide_tiles_need_max=3900, most_wide_chars_need_max=8300)

    def test_s006_s002_a_stutter_fails_it(self) -> None:
        s2 = self.form(self.both(session(stutter_most=["answer name=stutter_most value=1"])), "s002", "fails")
        self.assertEqual(1, s2["stutter_most"])

    def test_s006_s002_the_leg_slide_read_is_given_and_in_no_rule(self) -> None:
        # Wrong if: the slide-read leg's times decide the verdict, or its absence costs the result.
        slow = session(slide_read=leg("slide-read", [100] * 100, sr=0.5, sm=0, sq=0, mk=0, plates=5000))
        out = self.both(slow)
        s2 = self.form(out, "s002", "holds")
        self.numbers_are(s2, slide_read_median_ms=100, slide_read_over_20_share=1, slide_read_over_42_frames=100)
        absent = self.both(session(slide_read=None))
        # Statement 2 gives the nine `slide_read_*` numbers only where that leg is present; two sessions add `sessions`.
        self.form(absent, "s002", "holds", S2 | {"sessions"})

    def test_s006_s002_each_leg_needs_a_cover_line(self) -> None:
        # Wrong if: a leg with no cover line passes for one with every _missing 0.
        out = self.both(session(most_13k=leg("most-13k", [16] * 100, sheet="mid", plates=13000, chars=8000)))
        self.lacks(out, "s002", "cover")


class Statement3(Reckoned):
    def test_s006_s003_each_condition_of_the_rule(self) -> None:
        def atlas(**changes: object) -> dict:
            return dict(atlas=[fields("atlas", {**ATLAS, **changes})])

        def face(**changes: object) -> dict:
            return dict(face=[fields("face", {**FACE, **changes})])

        def trial(what: str) -> dict:
            lines = [f"trial what={w} ok={0 if w == what else 1} how=none ms=0 frames=0" for w in ("r8", "mipmaps", "instanced", "range", "cull")]
            return dict(trial=lines)

        cases = [
            ("max_texture 4096", atlas(max_texture=4096), "holds"),
            ("max_texture 4095", atlas(max_texture=4095), "fails"),
            ("page_side 2048", atlas(page_side=2048), "fails"),
            ("glyphs 3000", atlas(glyphs=3000), "holds"),
            ("glyphs 2999", atlas(glyphs=2999), "fails"),
            ("4 pages", atlas(pages=4, bytes=88000000), "fails"),
            ("23,000,000 a page", atlas(bytes=69000000), "holds"),
            ("23,000,001 a page", atlas(bytes=69000003), "fails"),
            ("upload_ok 0", atlas(upload_ok=0), "fails"),
            ("glyph_ok 0", atlas(glyph_ok=0), "fails"),
            ("mip_ok 0", atlas(mip_ok=0), "fails"),
            ("trial r8 failed", trial("r8"), "fails"),
            ("trial mipmaps failed", trial("mipmaps"), "fails"),
            ("trial instanced failed: no rule of 3", trial("instanced"), "holds"),
            ("trial range failed: no rule of 3", trial("range"), "holds"),
            ("face not loaded", face(loaded=0), "fails"),
            ("face a stand-in", face(stand_in=1), "fails"),
            ("a character missing from the face", face(missing=1), "fails"),
            ("covered is in no rule", face(covered=1), "holds"),
        ]
        for why, change, verdict in cases:
            with self.subTest(why=why):
                out = self.reckon(session(**change))
                numbers = self.form(out, "s003", verdict)
                self.assertEqual(NAMES["s003"], set(numbers))

    def test_s006_s003_the_numbers_follow_the_lines_that_changed(self) -> None:
        # Wrong if: bytes over pages is not worked out, or the face's numbers are read from the wrong line.
        parts = session(atlas=[fields("atlas", {**ATLAS, "pages": 2, "bytes": 45000000})],
                        face=[fields("face", {**FACE, "missing": 3, "loaded": 1})])  # fmt: skip
        s3 = self.form(self.reckon(parts), "s003", "fails")
        self.numbers_are(s3, bytes_per_page=22500000, face_missing=3, face_loaded=1, pages=2)


class Statement4(Reckoned):
    def context(self, answer: int = 1, **changes: int) -> object:
        return self.reckon(session(context=[fields("context", {**CONTEXT, **changes})], sheet_back=[f"answer name=sheet_back value={answer}"]))

    def test_s006_s004_each_condition_of_the_rule(self) -> None:
        cases = [
            (dict(answer=0), "fails"),
            (dict(pixel_ok=0), "fails"),
            (dict(renewed=1, restored=0, renewed_ok=1), "fails"),
            (dict(renewed=1, restored=0, renewed_ok=0), "fails"),
            (dict(no_context=1), "fails"),
            (dict(lock_screen=1), "holds"),
            (dict(lost=0, restored=0), "holds"),
        ]
        for changes, verdict in cases:
            with self.subTest(changes=changes):
                numbers = self.form(self.context(**changes), "s004", verdict)
                self.assertEqual(changes.get("answer", 1), numbers["sheet_back"])
                self.assertEqual(changes.get("renewed", 0), numbers["context_renewed"])
                self.assertEqual(changes.get("pixel_ok", 1), numbers["pixel_ok"])
                self.assertEqual(changes.get("lock_screen", 0), numbers["lock_screen"])

    def no_wake(self, **changes: int) -> object:
        return self.reckon(session(context=[fields("context", {**CONTEXT, **changes})], wake=None))

    def test_s006_s004_no_context_fails_without_the_leg_and_gives_no_numbers_of_it(self) -> None:
        # Wrong if: the missing leg gives no result where no context could be had.
        out = self.no_wake(no_context=1, lost=1, restored=0, renewed=1, renewed_ok=0, pixel_ok=0)
        s4 = self.form(out, "s004", "fails", S4 - S4_WAKE)
        self.assertIn("section 6", self.note(out, "s004"))
        self.assertEqual((1, 1, 1), (s4["no_context"], s4["sheet_back"], s4["context_lost"]))
        self.assertNotIn("s004", out.missing)

    def test_s006_s004_without_the_leg_and_with_a_context_it_is_lacking(self) -> None:
        # Wrong if: the leg is left out of the need for every context, not for no_context 1 alone.
        for changes in ({"no_context": 0}, {"no_context": 0, "lost": 0, "restored": 0}, {"no_context": 0, "pixel_ok": 0}):
            with self.subTest(changes=changes):
                self.lacks(self.no_wake(**changes), "s004", "wake")

    def test_s006_s004_no_context_without_the_leg_still_needs_the_answer_and_the_line(self) -> None:
        # Wrong if: no_context 1 gives a result whatever else is missing.
        for drop, part in (("sheet_back", "sheet_back"), ("context", "context")):
            with self.subTest(drop=drop):
                parts = session(context=[fields("context", {**CONTEXT, "no_context": 1})], wake=None)
                del parts[drop.replace("_", "-")]
                self.lacks(self.reckon(parts), "s004", part)

    def test_s006_s004_the_notes_name_the_sections_of_file_08(self) -> None:
        # Wrong if: the section is not named, or is named where the failure is another.
        out = self.context(no_context=1)
        self.assertIn("section 6", self.note(out, "s004"))
        self.assertNotIn("section 7", self.note(out, "s004"))
        out = self.context(renewed=1, restored=0, renewed_ok=1)
        self.assertIn("section 7", self.note(out, "s004"))
        self.assertNotIn("section 6", self.note(out, "s004"))
        self.assertNotIn("section", self.note(self.context(), "s004"))

    def alone(self, line: str = "alone part=sleep", **changes: int) -> object:
        parts = session(context=[fields("context", {**CONTEXT, **changes})])
        parts["alone"] = [line]
        return self.reckon(parts)

    def test_s006_s004_a_sleep_with_the_squares_alone_says_so_and_changes_nothing_else(self) -> None:
        # Wrong if: the line is left out, said in a number, or turns a verdict, or the words stand without it.
        out = self.alone()
        self.numbers_are(self.form(out, "s004", "holds"), sheet_back=1)
        self.assertIn("squares alone", self.note(out, "s004"))
        self.assertIn("no atlas held", self.note(out, "s004"))
        out = self.alone("alone part=pinch")
        self.form(out, "s004", "holds")
        self.assertNotIn("squares alone", self.note(out, "s004"))
        out = self.alone(no_context=1)
        self.form(out, "s004", "fails")
        self.assertIn("section 6", self.note(out, "s004"))
        self.assertIn("squares alone", self.note(out, "s004"))
        self.assertNotIn("squares alone", self.note(self.context(), "s004"))

    def test_s006_s004_the_leg_after_waking_is_in_no_rule(self) -> None:
        out = self.reckon(session(wake=leg("wake", [100] * 50, secs=10)))
        self.numbers_are(self.form(out, "s004", "holds"), wake_median_ms=100, wake_over_20_share=1, wake_longest_ms=100)


class Statement5(Reckoned):
    def full(self, kind: str, ms: list[int], tiles: int = 60000, threads: int = 128702, same: int = 1) -> dict:
        return {f"full_{kind}": replies("full", kind, ms, [1000] * 10, [1] * 10, tiles, threads, same)}

    def test_s006_s005_the_longest_json_reply_at_most_250_ms(self) -> None:
        # Wrong if: the median is the rule, or 250 is over.
        for longest, verdict in ((250, "holds"), (251, "fails")):
            with self.subTest(longest=longest):
                out = self.reckon(session(**self.full("json", [10] * 9 + [longest])))
                self.numbers_are(self.form(out, "s005", verdict), reply_longest_ms=longest)

    def test_s006_s005_the_binary_reply_is_in_no_rule(self) -> None:
        out = self.reckon(session(**self.full("binary", [900] * 10)))
        self.numbers_are(self.form(out, "s005", "holds"), binary_median_ms=900, binary_longest_ms=900)

    def test_s006_s005_every_reply_of_full_holds_the_whole_sheet_and_the_same_one(self) -> None:
        # Wrong if: a reply's tiles, threads or sameness is not read, or a binary line's is not, or mid's decide.
        cases = [
            ("a json reply with a tile short", self.full("json", [10] * 10, tiles=59999), 10),
            ("a json reply with a thread short", self.full("json", [10] * 10, threads=128701), 10),
            ("a json reply that is not the same", self.full("json", [10] * 10, same=0), 10),
            ("a binary reply with a tile short", self.full("binary", [10] * 10, tiles=59999), 10),
            ("a binary reply that is not the same", self.full("binary", [10] * 10, same=0), 10),
        ]
        for why, change, count in cases:
            with self.subTest(why=why):
                self.assertEqual(count, self.form(self.reckon(session(**change)), "s005", "fails")["mismatches"])
        one = replies("full", "json", [30] * 10, [1] * 10, [1] * 10, 60000, 128702)
        one[3] = one[3].replace("same=1", "same=0")
        self.assertEqual(1, self.form(self.reckon(session(full_json=one)), "s005", "fails")["mismatches"])
        elsewhere = replies("mid", "json", [3] * 10, [1] * 10, [1] * 10, 1, 1, same=0)
        self.assertEqual(0, self.form(self.reckon(session(mid_json=elsewhere)), "s005", "holds")["mismatches"])

    def test_s006_s005_the_mid_replies_are_given_and_in_no_rule(self) -> None:
        # Wrong if: mid's lines are mixed with full's, or a missing set of mid's lines costs the result.
        out = self.reckon(session(mid_json=replies("mid", "json", [900] * 10, [5] * 10, [7] * 10, 13000, 28134)))
        self.numbers_are(self.form(out, "s005", "holds"), reply_longest_ms=200, mid_reply_longest_ms=900, mid_reply_rust_ms=7)
        out = self.reckon(session(mid_json=None, mid_binary=None))
        names = NAMES["s005"] - {n for n in NAMES["s005"] if n.startswith("mid_")}
        self.form(out, "s005", "holds", names)


class Lacking(Reckoned):
    """A session that lacks a part gives no result for the statement that needs it, names the part, and leaves the rest."""

    def test_s006_a_statement_whose_part_is_missing_has_no_result_and_the_rest_have(self) -> None:
        cases = [
            ("s001", "far-60k", dict(far_60k=None)),
            ("s001", "pinch-60k", dict(pinch_60k=None)),
            ("s001", "owner-far", dict(owner_far=None)),
            ("s001", "stutter_far", dict(stutter_far=None)),
            ("s001", "far-60k", dict(far_60k=leg("far-60k", [], sheet="full", plates=60000))),
            ("s002", "most-13k", dict(most_13k=None)),
            ("s002", "most-60k", dict(most_60k=None)),
            ("s002", "most-wide", dict(most_wide=None)),
            ("s002", "owner-most", dict(owner_most=None)),
            ("s002", "stutter_most", dict(stutter_most=None)),
            ("s003", "face", dict(face=None)),
            ("s003", "atlas", dict(atlas=None)),
            ("s003", "trial", dict(trial=None)),
            ("s003", "trial", dict(trial=["trial what=r8 ok=1 how=none ms=0 frames=0"])),
            ("s004", "context", dict(context=None)),
            ("s004", "wake", dict(wake=None)),
            ("s004", "sheet_back", dict(sheet_back=None)),
            ("s005", "sheet", dict(sheets=[line for line in session()["sheets"] if "name=full" not in line])),
            ("s005", "reply-json", dict(full_json=None)),
            ("s005", "reply-json", dict(full_json=replies("full", "json", [30] * 9, [1] * 9, [1] * 9, 60000, 128702))),
            ("s005", "reply-binary", dict(full_binary=None)),
            ("s005", "reply-binary", dict(full_binary=replies("full", "binary", [3] * 9, [1] * 9, [1] * 9, 60000, 128702))),
        ]
        for name, part, change in cases:
            with self.subTest(statement=name, part=part, change=list(change)):
                out = self.both(session(**change)) if name in ("s001", "s002") else self.reckon(session(**change))
                self.lacks(out, name, part)
                for other in out.expected_files():
                    if other not in (name, "s003" if "face" in change else name, "s012" if "face" in change else name):
                        self.form(out, other, "holds")

    def test_s006_a_statement_that_lacks_two_parts_prints_one_line_naming_the_first_in_its_order(self) -> None:
        # Wrong if: a line is printed for each part missing, or the last is named, or the first by the file's order.
        sheets_without_full = [line for line in session()["sheets"] if "name=full" not in line]
        cases = [
            ("s002", "most-13k", dict(stutter_most=None, most_13k=None)),
            ("s002", "most-60k", dict(stutter_most=None, owner_most=None, most_60k=None)),
            ("s005", "sheet", dict(full_binary=None, sheets=sheets_without_full)),
            ("s005", "sheet", dict(full_binary=None, full_json=None, sheets=sheets_without_full)),
            ("s005", "reply-json", dict(full_binary=None, full_json=None)),
            ("s009", "pinch-steps", dict(steady=None, pinch_steps=None)),
            ("s009", "slide-near", dict(steady=None, pinch_steps=None, slide_near=None)),
            ("s004", "context", dict(sheet_back=None, wake=None, context=None)),
        ]
        for name, part, change in cases:
            with self.subTest(statement=name, part=part, dropped=sorted(change)):
                out = self.both(session(**change)) if name in ("s002", "s009") else self.reckon(session(**change))
                self.lacks(out, name, part)
                self.assertEqual(1, len([x for x in out.stdout.splitlines() if x.startswith(f"{name} no result ")]), out.stdout)

    def test_s006_a_log_without_the_session_line_has_no_result_at_all(self) -> None:
        # Wrong if: a log that is no session's is reckoned all the same.
        parts = session()
        parts["head"] = parts["head"][1:]
        out = self.reckon(parts)
        self.assertEqual([], out.files)
        self.assertEqual({name: ["session"] for name in ALL_FILES}, out.missing, out.stdout)


class Power(Reckoned):
    def test_s006_a_session_by_hand_off_mains_power_has_no_result_for_the_speed_and_the_rest_have(self) -> None:
        # Wrong if: power is not read, or low_power 1 or unknown passes, or the other statements follow it.
        lines = [
            "power source=battery low_power=0 low_power_by=foundation",
            "power source=ac low_power=1 low_power_by=foundation",
            "power source=ac low_power=unknown low_power_by=none",
            "power source=unknown low_power=unknown low_power_by=none",
            None,
        ]
        for line in lines:
            with self.subTest(power=line):
                parts = session()
                parts["head"] = [x for x in parts["head"] if not x.startswith("power ")]
                if line:
                    parts["head"].insert(1, line)
                out = self.both(parts)
                self.assertEqual(["power"], out.missing.get("s001"), out.stdout)
                self.assertEqual(["power"], out.missing.get("s002"), out.stdout)
                self.assertEqual([f"{n}.json" for n in RESULT_FILES if n not in ("s001", "s002")], out.files)
                for name in ("s003", "s004", "s005", "s009", "s011", "s012", "s014", "s016"):
                    self.form(out, name, "holds")

    def test_s006_power_is_told_before_a_part_that_is_missing(self) -> None:
        # Wrong if: a session off mains power and short of a part names the part.
        parts = session(far_60k=None)
        parts["head"] = [x.replace("source=ac", "source=battery") for x in parts["head"]]
        out = self.both(parts)
        self.assertEqual(["power"], out.missing.get("s001"), out.stdout)


class Scripted(Reckoned):
    def test_s006_a_scripted_session_gives_no_result_file_and_prints_its_numbers(self) -> None:
        # Wrong if: a result file is written, a number of a present line is not printed because another part is
        # missing, a leg of 5b is left out of 1, 2 or 9, or a missing part is not named.
        out = self.reckon(scripted())
        self.assertEqual([], out.files)
        self.assertEqual([], [line for line in out.stdout.splitlines() if " holds " in line or " fails " in line], out.stdout)
        s1 = out.printed["s001"]
        legs = ("far_60k", "pinch_60k", "events_60k", "pad_far")
        near = {"pinch_60k_far_frames", "pinch_60k_far_plates_min", "events_60k_far_frames", "events_60k_far_plates_min"}
        self.assertEqual(leg_names(*legs) | near, set(s1))
        self.numbers_are(s1, far_60k_median_ms=16, pinch_60k_p95_ms=18, pinch_60k_far_frames=50, pinch_60k_plates_min=8000,
                         events_60k_far_frames=50, events_60k_far_plates_min=60000, pad_far_p95_ms=19, pad_far_frames=50)  # fmt: skip
        s2 = out.printed["s002"]
        legs = ("most_13k", "most_60k", "most_wide", "pad_most")
        want = leg_names(*legs, "slide_read") | {f"{leg}_{k}_need_max" for leg in legs for k in ("tiles", "chars")}
        self.assertEqual(want | {"most_wide_need", "most_wide_chars_need", "cover_missing"}, set(s2))
        self.numbers_are(s2, most_wide_need=3700, most_13k_chars_max=9100, pad_most_chars_max=8300, pad_most_tiles_need_max=4100, cover_missing=0)
        self.assertEqual(S3, set(out.printed["s003"]))
        self.numbers_are(out.printed["s003"], max_texture=16384, bytes_per_page=22369621)
        self.assertNotIn("s004", out.printed)
        self.assertEqual(NAMES["s005"], set(out.printed["s005"]))
        self.numbers_are(out.printed["s005"], reply_longest_ms=200, binary_rust_ms=1)
        # Statements 9 and 11 (plan section 8, step 8): their numbers are printed on a scripted session too, the
        # 50 `seen_*` zeros among them (the 25 legs of both rounds), and `steady`, which is an answer, is not.
        s9 = out.printed["s009"]
        self.assertEqual(S9 - {"steady"}, set(s9))
        self.numbers_are(s9, slide_changed_frames=0, slid_lines=30, slid_not_ok=0, slid_diff_max=3, cover_missing=0,
                         upload_frames=0, pinch_steps_change_max=0.06, pinch_steps_mkd_max=0.055)  # fmt: skip
        self.assertEqual(50, len([n for n in s9 if n.startswith("seen_")]))
        self.assertEqual([], [n for n, v in s9.items() if n.startswith("seen_") and v != 0])
        s11 = out.printed["s011"]
        self.assertEqual(S11, set(s11))
        self.numbers_are(s11, corner_diff=0, inside_diff=1, s40_diff=3, corner_ok=1, s40_ok=1, shader_ok_count=6, uploads_max=0)
        # Statement 12 has no answer in a scripted session, but its `open` line gives four numbers.
        self.numbers_are(out.printed["s012"], open_day_p=7.67, open_day_whole_p=6.84, open_day_read_high=7.67, open_day_middle=1)
        # Statement 14 prints what the hand's leg gives, worked out by hand from the made-up lines of `f6_sessions_b`; 13,
        # 15, 18 and 19 draw on round 5c, which a scripted run of both rounds has none of (the plan's section 8).
        self.assertNotIn("s013", out.printed)
        self.assertNotIn("s015", out.printed)
        self.assertNotIn("s018", out.printed)
        self.assertNotIn("s019", out.printed)
        self.assertNotIn("s021", out.printed)
        self.numbers_are(out.printed["s014"], rest_kept=180, rest_presses=2, select_moves=4, finger_selects=5,
                         touch_families=2, touch_share=0.4)  # fmt: skip
        self.assertEqual({"rest_kept", "rest_presses", "select_moves", "finger_selects", "touch_families", "touch_share"}, set(out.printed["s014"]))
        self.assertEqual(
            {"s001": sorted(["owner-far", "stutter_far", "stutter_pad_far"]),
             "s002": sorted(["owner-most", "stutter_most", "stutter_pad_most"]),
             "s004": sorted(["context", "sheet_back", "wake"]), "s009": ["steady"],
             "s012": sorted(["pale_readable", "read_px_high", "read_px_low", "readable", "char_height", "unmet_ink"]),
             "s013": ["round-5c"], "s014": sorted(["rest_not_late", "slide_lit_nothing"]), "s015": ["round-5c"],
             "s016": sorted(["marks_clear", "owner-marks"]), "s018": ["round-5c"], "s019": ["round-5d"], "s021": ["round-5d"]},
            {k: sorted(v) for k, v in out.missing.items()},
            out.stdout,
        )  # fmt: skip

    def test_s006_a_scripted_session_prints_its_numbers_whatever_its_power_line_says(self) -> None:
        # Wrong if: a scripted run on the battery is told as having no result for power.
        parts = scripted()
        parts["head"] = [x.replace("source=ac", "source=battery") for x in parts["head"]]
        out = self.reckon(parts)
        self.assertEqual([], out.files)
        self.numbers_are(out.printed["s001"], far_60k_median_ms=16)
        self.numbers_are(out.printed["s002"], most_wide_need=3700)
        self.assertNotIn("power", out.missing.get("s001", []) + out.missing.get("s002", []))

    def test_s006_a_scripted_session_prints_what_a_missing_line_leaves(self) -> None:
        # Wrong if: a missing atlas line costs the other numbers of statement 3, or is not named.
        out = self.reckon(scripted(session(atlas=None)))
        self.assertEqual(["atlas"], out.missing["s003"], out.stdout)
        self.assertEqual({"face_loaded", "face_stand_in", "face_missing", "trial_r8_ok", "trial_mipmaps_ok"}, set(out.printed["s003"]))
        out = self.reckon(scripted(session(face=None, trial=None)))
        self.assertEqual(["face", "trial"], sorted(out.missing["s003"]), out.stdout)
        self.assertEqual(S3 - {"face_loaded", "face_stand_in", "face_missing", "trial_r8_ok", "trial_mipmaps_ok"}, set(out.printed["s003"]))


class Told(Reckoned):
    def test_s006_both_folders_are_given_and_nothing_is_assumed(self) -> None:
        self.assertEqual([f"{n}.json" for n in ROUND_A_ONLY], self.reckon(session()).files)
        from f6_sessions import text

        session_dir = self.folder("f6-session-")
        results = self.folder("f6-results-")
        elsewhere = self.folder("f6-cwd-")
        (session_dir / "session.log").write_text(text(session()))
        before = self.snapshot()
        for words in ([], ["--session", str(session_dir)], ["--results", str(results)]):
            with self.subTest(words=words):
                done = run([sys.executable, str(RECKON), *words], cwd=elsewhere, timeout=120)
                self.assertNotEqual(0, done.returncode, said(done))
                self.assertEqual(before, self.snapshot(), "something under harness/F.6/ changed")
                self.assertEqual([], list(elsewhere.iterdir()))
                self.assertEqual([], list(results.iterdir()))
                self.assertEqual(["session.log"], [p.name for p in session_dir.iterdir()])


if __name__ == "__main__":
    unittest.main()
