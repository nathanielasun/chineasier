# `01.1` Lock and fetch

1. **Every source has a checksum**: the repository's lock file has one entry for each
   source and model the unit pins, each with all eight fields. The lock's reader refuses
   each fault of a lock, naming the entry and the field, among them a name that is not
   plain and two names that differ by capitals alone, and `fetch` then writes nothing. A
   new entry, without its checksum and date, is reported by `fetch` with its size and
   pinned by hand. A download whose checksum is not the lock's stops `fetch` and leaves
   nothing under the file's name, and a redirect to an address the lock could not name is
   not followed.
   - test
2. **a second `fetch` with the network off succeeds**: the first brings each source and
   model into its place byte for byte, and the second asks nothing of the network. A kept
   file that was changed or removed, or a file left by a run cut short, is not taken for
   the download. `fetch` removes the temporary name that it makes for the entry it is at
   and deletes nothing else: no other file or folder, whether in its place, under a name
   the lock had before or behind a link. One `fetch` works on an archive at a time, and a
   run that has ended or was killed holds up no other. The command `pipeline fetch` runs
   the same on the places of `places.py`.
   - test
