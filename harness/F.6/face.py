#!/usr/bin/env python3
"""Prepares the bundled Chinese face for the harness of unit F.6 (the plan of round five, section 7).

    python3 harness/F.6/face.py --from <ukai.ttc> --licence <licence file> --to <folder>

File 07 section 4.20 sets AR PL UKai for the Chinese text, with the mainland forms. Its release
of 2008 is a collection of four faces, `ukai.ttc`. This command reads the collection, finds the
face whose name table calls it AR PL UKai CN, and writes into `<folder>`:

- `ukai-cn.ttf`: that face whole, every table and every glyph as the collection holds them. Only
  the container changes, from a collection to one face: the table directory is written again
  with the offsets of the new file, and the head table's `checkSumAdjustment`, a checksum of the
  whole file that the container decides, is worked out for the new file. So nothing turns on
  whether the web view loads a collection.
- the licence file, copied beside it under its own name.
- `covered.txt`: the code points from U+3400 to U+9FFF that the face's table of characters maps
  to a glyph, one to a line, in order, as `U+4E00`.
- `face.txt`: four lines, `name=`, `glyphs=`, `sha256=` (of `ukai-cn.ttf`) and `covered_sha256=`
  (of `covered.txt`), so that neither the harness's Rust nor its page needs a digest of its own.

It prints what `face.txt` holds, and the digest of the collection it read. It reads the
collection and the licence and writes nothing beside them. `<folder>` is outside git, and is made
if it is not there; `F6_FACE_DIR` names it from then on.

The licence, the Arphic Public License, lets exact copies be passed on and counts a change of
format as a modification; the face cut out here stays on this machine and is passed to no one, so
nothing follows from that.

Python's standard library alone. It ends with status 0 where the face was written, 1 where the
collection holds no face of that name or cannot be read, and 2 where the command is not understood.
"""

from __future__ import annotations

import argparse
import hashlib
import shutil
import struct
import sys
from pathlib import Path

WANTED = "AR PL UKai CN"
FIRST, LAST = 0x3400, 0x9FFF
FACE_FILE = "ukai-cn.ttf"
# The name IDs that name a face: its family, its full name, and the typographic family.
NAME_IDS = (1, 4, 16)
# What a face's checksums add up to, with `checkSumAdjustment` set (the OpenType `head` table).
CHECKSUM_MAGIC = 0xB1B0AFBA


class Unreadable(Exception):
    """The collection is not what this command reads."""


def u16(data: bytes, at: int) -> int:
    return struct.unpack_from(">H", data, at)[0]


def u32(data: bytes, at: int) -> int:
    return struct.unpack_from(">I", data, at)[0]


def faces(data: bytes) -> list[int]:
    """The offsets of the faces' tables of contents in a collection (`ttcf`), or of the one face."""
    if data[:4] != b"ttcf":
        return [0]
    count = u32(data, 8)
    return [u32(data, 12 + 4 * k) for k in range(count)]


def tables(data: bytes, at: int) -> dict[bytes, tuple[int, int, int]]:
    """A face's tables, by tag: their checksum, offset and length as the directory gives them."""
    count = u16(data, at + 4)
    found = {}
    for k in range(count):
        record = at + 12 + 16 * k
        tag = data[record : record + 4]
        found[tag] = (u32(data, record + 4), u32(data, record + 8), u32(data, record + 12))
    return found


def names(data: bytes, table: tuple[int, int, int]) -> set[str]:
    """The texts of the face's name table that name it (`NAME_IDS`), in every language it gives."""
    _, start, _ = table
    count, strings = u16(data, start + 2), start + u16(data, start + 4)
    found = set()
    for k in range(count):
        record = start + 6 + 12 * k
        platform, encoding, _, name_id, length, offset = struct.unpack_from(">6H", data, record)
        if name_id not in NAME_IDS:
            continue
        raw = data[strings + offset : strings + offset + length]
        if platform in (0, 3):
            text = raw.decode("utf-16-be", errors="replace")
        elif platform == 1 and encoding == 0:
            text = raw.decode("mac_roman", errors="replace")
        else:
            continue
        found.add(text.strip())
    return found


def covered(data: bytes, table: tuple[int, int, int]) -> list[int]:
    """The code points from U+3400 to U+9FFF that the face's table of characters maps to a glyph other
    than the first (.notdef). Read from a subtable of format 12 where the face has one, and otherwise
    from one of format 4, for Unicode."""
    _, start, _ = table
    count = u16(data, start + 2)
    subtables: dict[int, int] = {}
    for k in range(count):
        platform, encoding, offset = struct.unpack_from(">HHI", data, start + 4 + 8 * k)
        if (platform, encoding) in ((3, 10), (0, 4), (0, 6), (3, 1), (0, 3), (0, 1), (0, 0)):
            sub = start + offset
            subtables.setdefault(u16(data, sub), sub)
    found: set[int] = set()
    if 12 in subtables:
        sub = subtables[12]
        for k in range(u32(data, sub + 12)):
            first, last, glyph = struct.unpack_from(">III", data, sub + 16 + 12 * k)
            for code in range(max(first, FIRST), min(last, LAST) + 1):
                if glyph + (code - first) != 0:
                    found.add(code)
    elif 4 in subtables:
        sub = subtables[4]
        segments = u16(data, sub + 6) // 2
        ends = sub + 14
        starts = ends + 2 * segments + 2
        deltas = starts + 2 * segments
        ranges = deltas + 2 * segments
        for k in range(segments):
            end, first = u16(data, ends + 2 * k), u16(data, starts + 2 * k)
            delta, range_offset = u16(data, deltas + 2 * k), u16(data, ranges + 2 * k)
            for code in range(max(first, FIRST), min(end, LAST) + 1):
                if range_offset == 0:
                    glyph = (code + delta) & 0xFFFF
                else:
                    glyph = u16(data, ranges + 2 * k + range_offset + 2 * (code - first))
                    if glyph:
                        glyph = (glyph + delta) & 0xFFFF
                if glyph:
                    found.add(code)
    else:
        raise Unreadable("the face has no Unicode table of characters of format 4 or 12")
    return sorted(found)


def checksum(data: bytes) -> int:
    padded = data + b"\0" * (-len(data) % 4)
    return sum(struct.unpack(f">{len(padded) // 4}I", padded)) & 0xFFFFFFFF


def one_face(data: bytes, at: int) -> bytes:
    """The face at `at` written as a file of its own: its tables' bytes unchanged but for the head
    table's `checkSumAdjustment`, in the order of its directory, each on a boundary of four bytes."""
    version = data[at : at + 4]
    found = tables(data, at)
    tags = sorted(found)
    count = len(tags)
    power = 1 << (count.bit_length() - 1)
    header = version + struct.pack(">HHHH", count, power * 16, power.bit_length() - 1, count * 16 - power * 16)
    bodies = []
    for tag in tags:
        _, offset, length = found[tag]
        body = bytearray(data[offset : offset + length])
        if tag == b"head":
            struct.pack_into(">I", body, 8, 0)
        bodies.append(bytes(body))
    place = len(header) + 16 * count
    directory = b""
    for tag, body in zip(tags, bodies, strict=True):
        directory += tag + struct.pack(">III", checksum(body), place, len(body))
        place += len(body) + (-len(body) % 4)
    out = bytearray(header + directory)
    starts = {}
    for tag, body in zip(tags, bodies, strict=True):
        starts[tag] = len(out)
        out += body + b"\0" * (-len(body) % 4)
    if b"head" in starts:
        struct.pack_into(">I", out, starts[b"head"] + 8, (CHECKSUM_MAGIC - checksum(bytes(out))) & 0xFFFFFFFF)
    return bytes(out)


def glyph_count(data: bytes, table: tuple[int, int, int]) -> int:
    return u16(data, table[1] + 4)


def prepare(source: Path, licence: Path, folder: Path) -> list[str]:
    data = source.read_bytes()
    seen: list[str] = []
    for at in faces(data):
        found = tables(data, at)
        if b"name" not in found:
            continue
        own = names(data, found[b"name"])
        seen.append(" / ".join(sorted(own)))
        if WANTED not in own:
            continue
        for needed in (b"cmap", b"maxp", b"head"):
            if needed not in found:
                raise Unreadable(f"the face {WANTED} has no {needed.decode()} table")
        face = one_face(data, at)
        codes = covered(data, found[b"cmap"])
        text = "".join(f"U+{code:04X}\n" for code in codes)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / FACE_FILE).write_bytes(face)
        shutil.copyfile(licence, folder / licence.name)
        (folder / "covered.txt").write_text(text, encoding="ascii")
        lines = [
            f"name={WANTED}",
            f"glyphs={glyph_count(data, found[b'maxp'])}",
            f"sha256={hashlib.sha256(face).hexdigest()}",
            f"covered_sha256={hashlib.sha256(text.encode('ascii')).hexdigest()}",
        ]
        (folder / "face.txt").write_text("".join(line + "\n" for line in lines), encoding="utf-8")
        return [
            *lines,
            f"covered={len(codes)}",
            f"bytes={len(face)}",
            f"collection_sha256={hashlib.sha256(data).hexdigest()}",
            f"licence={licence.name}",
            f"folder={folder}",
        ]
    raise Unreadable(f"no face of the collection is named {WANTED}; its faces are named: {'; '.join(seen)}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Prepares the bundled Chinese face for the harness of F.6.")
    parser.add_argument("--from", dest="source", required=True, type=Path, help="the collection, ukai.ttc")
    parser.add_argument("--licence", required=True, type=Path, help="the licence file of the release")
    parser.add_argument("--to", required=True, type=Path, help="the folder to write the prepared face into")
    try:
        words = parser.parse_args(argv)
    except SystemExit as stop:
        return 0 if stop.code == 0 else 2
    try:
        printed = prepare(words.source, words.licence, words.to)
    except (OSError, Unreadable, struct.error) as error:
        print(f"face.py: {error}", file=sys.stderr)
        return 1
    for line in printed:
        print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
