-- No row of a lasting table is ever changed or removed (file 02 section 2.1, "Append-only").
-- The database holds this against any code that is given a connection to it. Each table
-- refuses an UPDATE, a DELETE, and an INSERT that would take the place of a row that is
-- there. The last is needed because under INSERT OR REPLACE SQLite removes the old row
-- without firing a trigger on DELETE. A row is in the way of another where it has its key,
-- its number `seq` or its rowid.

CREATE TRIGGER session_never_updated BEFORE UPDATE ON session
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER session_never_deleted BEFORE DELETE ON session
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER session_never_replaced BEFORE INSERT ON session
WHEN EXISTS (
    SELECT 1 FROM session
    WHERE session_id = NEW.session_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER loop_never_updated BEFORE UPDATE ON loop
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER loop_never_deleted BEFORE DELETE ON loop
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER loop_never_replaced BEFORE INSERT ON loop
WHEN EXISTS (
    SELECT 1 FROM loop
    WHERE loop_id = NEW.loop_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER attempt_never_updated BEFORE UPDATE ON attempt
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER attempt_never_deleted BEFORE DELETE ON attempt
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER attempt_never_replaced BEFORE INSERT ON attempt
WHEN EXISTS (
    SELECT 1 FROM attempt
    WHERE attempt_id = NEW.attempt_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER attempt_part_never_updated BEFORE UPDATE ON attempt_part
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER attempt_part_never_deleted BEFORE DELETE ON attempt_part
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER attempt_part_never_replaced BEFORE INSERT ON attempt_part
WHEN EXISTS (
    SELECT 1 FROM attempt_part
    WHERE (attempt_id = NEW.attempt_id AND ord = NEW.ord) OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER rescore_never_updated BEFORE UPDATE ON rescore
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER rescore_never_deleted BEFORE DELETE ON rescore
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER rescore_never_replaced BEFORE INSERT ON rescore
WHEN EXISTS (
    SELECT 1 FROM rescore
    WHERE rescore_id = NEW.rescore_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER rescore_part_never_updated BEFORE UPDATE ON rescore_part
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER rescore_part_never_deleted BEFORE DELETE ON rescore_part
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER rescore_part_never_replaced BEFORE INSERT ON rescore_part
WHEN EXISTS (
    SELECT 1 FROM rescore_part
    WHERE (rescore_id = NEW.rescore_id AND ord = NEW.ord) OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER calibration_never_updated BEFORE UPDATE ON calibration
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER calibration_never_deleted BEFORE DELETE ON calibration
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER calibration_never_replaced BEFORE INSERT ON calibration
WHEN EXISTS (
    SELECT 1 FROM calibration
    WHERE calibration_id = NEW.calibration_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER event_never_updated BEFORE UPDATE ON event
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER event_never_deleted BEFORE DELETE ON event
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER event_never_replaced BEFORE INSERT ON event
WHEN EXISTS (
    SELECT 1 FROM event
    WHERE event_id = NEW.event_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;

CREATE TRIGGER params_never_updated BEFORE UPDATE ON params
BEGIN SELECT RAISE(ABORT, 'a lasting row is never updated'); END;

CREATE TRIGGER params_never_deleted BEFORE DELETE ON params
BEGIN SELECT RAISE(ABORT, 'a lasting row is never deleted'); END;

CREATE TRIGGER params_never_replaced BEFORE INSERT ON params
WHEN EXISTS (
    SELECT 1 FROM params
    WHERE params_id = NEW.params_id OR seq = NEW.seq OR rowid = NEW.rowid
)
BEGIN SELECT RAISE(ABORT, 'a lasting row is never replaced'); END;
