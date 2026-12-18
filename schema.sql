-- schema.sql — Həftə 3, ulduz sxemi (DuckDB). Domen generatordan gəlir (README).
-- Fakt dənəvərliyi: bir sətir = bir hadisə (event_id): bir şəxs, bir element,
-- bir filial, bir gün, quantity ədəd.

DROP TABLE IF EXISTS fact_event;
DROP TABLE IF EXISTS dim_person;
DROP TABLE IF EXISTS dim_item;
DROP TABLE IF EXISTS dim_branch;
DROP TABLE IF EXISTS dim_date;
DROP SEQUENCE IF EXISTS seq_person_key;

CREATE TABLE dim_date (
    date_key    INTEGER PRIMARY KEY,            -- YYYYMMDD
    full_date   DATE     NOT NULL UNIQUE,
    year        SMALLINT NOT NULL,
    quarter     TINYINT  NOT NULL CHECK (quarter BETWEEN 1 AND 4),
    month       TINYINT  NOT NULL CHECK (month BETWEEN 1 AND 12),
    month_name  VARCHAR  NOT NULL,
    day         TINYINT  NOT NULL,
    iso_weekday TINYINT  NOT NULL CHECK (iso_weekday BETWEEN 1 AND 7),
    is_weekend  BOOLEAN  NOT NULL
);

CREATE TABLE dim_branch (
    branch_key  INTEGER PRIMARY KEY,
    branch_name VARCHAR NOT NULL UNIQUE
);

CREATE TABLE dim_item (
    item_key    INTEGER PRIMARY KEY,
    item_id     INTEGER NOT NULL UNIQUE,         -- təbii açar (items.item_id)
    title       VARCHAR NOT NULL,
    category    VARCHAR NOT NULL CHECK (category IN ('A', 'B', 'C', 'D')),
    price       DECIMAL(8, 2) NOT NULL CHECK (price > 0)
);

-- SCD tip 2: hər şəxsin hər versiyası ayrıca sətirdir.
-- Aralıq yarımaçıqdır: [valid_from, valid_to)
CREATE SEQUENCE seq_person_key START 1;
CREATE TABLE dim_person (
    person_key  INTEGER PRIMARY KEY DEFAULT nextval('seq_person_key'),  -- surroqat açar
    person_id   INTEGER NOT NULL,                -- təbii açar (people.person_id)
    name        VARCHAR NOT NULL,
    home_branch VARCHAR NOT NULL,
    plan        VARCHAR NOT NULL CHECK (plan IN ('standart', 'premium')),
    valid_from  DATE    NOT NULL,
    valid_to    DATE    NOT NULL DEFAULT DATE '9999-12-31',
    is_current  BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (valid_from < valid_to),
    UNIQUE (person_id, valid_from)
);

CREATE TABLE fact_event (
    event_id    INTEGER PRIMARY KEY,             -- degenerate ölçü
    date_key    INTEGER NOT NULL REFERENCES dim_date (date_key),
    person_key  INTEGER NOT NULL REFERENCES dim_person (person_key),
    item_key    INTEGER NOT NULL REFERENCES dim_item (item_key),
    branch_key  INTEGER NOT NULL REFERENCES dim_branch (branch_key),
    quantity    TINYINT NOT NULL CHECK (quantity BETWEEN 1 AND 10),
    unit_price  DECIMAL(8, 2) NOT NULL CHECK (unit_price > 0),
    revenue     DECIMAL(10, 2) NOT NULL CHECK (revenue = quantity * unit_price)
);
