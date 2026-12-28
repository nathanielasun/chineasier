-- The lasting record of one profile's user.db (file 02 section 2.1, file 00 section 6,
-- and file 06 section 2.2 for the calibration rows). The record is append-only, which the
-- code that writes it holds to: nothing here updates or deletes a row. Every row of every
-- table takes the next number of the one counter `seq`. A column is nullable where the text
-- gives it a null. The derived tables (file 02 section 2.2) come with the units that fill
-- them.

-- The one counter `seq`: a single row that holds the last number given out.
CREATE TABLE counter (
    last_seq INTEGER NOT NULL
);
INSERT INTO counter (last_seq) VALUES (0);

CREATE TABLE session (
    session_id      TEXT    NOT NULL PRIMARY KEY,
    started_at      INTEGER NOT NULL,
    content_version TEXT    NOT NULL,
    app_version     TEXT    NOT NULL,
    seq             INTEGER NOT NULL UNIQUE
);

-- The column `loop` holds the loop exactly as `learner_request_loop` returned it, as JSON.
CREATE TABLE loop (
    loop_id    TEXT    NOT NULL PRIMARY KEY,
    session_id TEXT    NOT NULL,
    kind       TEXT    NOT NULL,
    started_at INTEGER NOT NULL,
    asked_by   TEXT    NOT NULL,
    loop       TEXT    NOT NULL,
    seq        INTEGER NOT NULL UNIQUE
);

CREATE TABLE attempt (
    attempt_id      TEXT    NOT NULL PRIMARY KEY,
    question_id     TEXT    NOT NULL,
    "try"           INTEGER NOT NULL,
    session_id      TEXT    NOT NULL,
    loop_id         TEXT,
    context         TEXT    NOT NULL,
    started_at      INTEGER NOT NULL,
    answered_at     INTEGER NOT NULL,
    node_id         TEXT    NOT NULL,
    skill           TEXT    NOT NULL,
    exercise        TEXT    NOT NULL,
    guess_chance    REAL    NOT NULL,
    prompt          TEXT    NOT NULL,
    response        TEXT,
    capture_kind    TEXT,
    capture_path    TEXT,
    signals         TEXT    NOT NULL,
    score           REAL,
    correct         INTEGER,
    scorer          TEXT,
    scorer_version  TEXT,
    detail          TEXT,
    content_version TEXT    NOT NULL,
    calibration_id  TEXT,
    seq             INTEGER NOT NULL UNIQUE
);

CREATE TABLE attempt_part (
    attempt_id TEXT    NOT NULL,
    ord        INTEGER NOT NULL,
    node_id    TEXT    NOT NULL,
    skill      TEXT    NOT NULL,
    score      REAL,
    correct    INTEGER,
    whole      INTEGER NOT NULL,
    signals    TEXT,
    seq        INTEGER NOT NULL UNIQUE,
    PRIMARY KEY (attempt_id, ord)
);

CREATE TABLE rescore (
    rescore_id      TEXT    NOT NULL PRIMARY KEY,
    attempt_id      TEXT    NOT NULL,
    scorer          TEXT    NOT NULL,
    scorer_version  TEXT    NOT NULL,
    score           REAL,
    correct         INTEGER,
    detail          TEXT,
    content_version TEXT    NOT NULL,
    scored_at       INTEGER NOT NULL,
    seq             INTEGER NOT NULL UNIQUE
);

CREATE TABLE rescore_part (
    rescore_id TEXT    NOT NULL,
    ord        INTEGER NOT NULL,
    node_id    TEXT    NOT NULL,
    skill      TEXT    NOT NULL,
    score      REAL,
    correct    INTEGER,
    whole      INTEGER NOT NULL,
    signals    TEXT,
    seq        INTEGER NOT NULL UNIQUE,
    PRIMARY KEY (rescore_id, ord)
);

CREATE TABLE calibration (
    calibration_id TEXT    NOT NULL PRIMARY KEY,
    measured_at    INTEGER NOT NULL,
    device         TEXT    NOT NULL,
    basis          TEXT    NOT NULL,
    middle_hz      REAL,
    low_hz         REAL,
    high_hz        REAL,
    scale_below    REAL    NOT NULL,
    scale_above    REAL    NOT NULL,
    voiced_ms      INTEGER NOT NULL,
    syllables      INTEGER NOT NULL,
    hist           TEXT    NOT NULL,
    params_version TEXT    NOT NULL,
    seq            INTEGER NOT NULL UNIQUE
);

CREATE TABLE event (
    event_id TEXT    NOT NULL PRIMARY KEY,
    at       INTEGER NOT NULL,
    kind     TEXT    NOT NULL,
    node_id  TEXT,
    data     TEXT,
    seq      INTEGER NOT NULL UNIQUE
);

-- `values` is a word of SQL, so it is written in quotes wherever it is named.
CREATE TABLE params (
    params_id TEXT    NOT NULL PRIMARY KEY,
    family    TEXT    NOT NULL,
    engine    TEXT    NOT NULL,
    "values"  TEXT    NOT NULL,
    fitted_at INTEGER NOT NULL,
    basis     INTEGER NOT NULL,
    seq       INTEGER NOT NULL UNIQUE
);
