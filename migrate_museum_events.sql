-- Museum events: airshows, fly-ins and flying days tied to museums.
--
-- Why three tables and not columns on museums:
--   * one event can belong to several museums. Wings Over Houston is put on
--     by the CAF Houston Wing and held next to the Lone Star Flight Museum;
--     Thunder Over the Heartland belongs to both Topeka museums. A column
--     on museums would store it twice and let the two copies drift.
--   * an event recurs. The page needs "next" and "last" dates, and a
--     biennial show has a year with no date at all, so each year is a row.
--   * most future dates are not announced yet. date_text keeps the honest
--     "TBA (September 2027)" until a real start_date replaces it.
--
-- museum_events.status describes the SERIES (active / limited / paused /
-- discontinued); museum_event_dates.cancelled describes one YEAR (Hill AFB
-- postponed 2026 but the series is active).
--
-- Safe to re-run: every CREATE is IF NOT EXISTS. Mirrored in schema.sql.

CREATE TABLE IF NOT EXISTS museum_events (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    slug         VARCHAR(80)  NOT NULL,
    name         VARCHAR(200) NOT NULL,
    category     VARCHAR(20)  NOT NULL DEFAULT 'airshow',
    type_label   VARCHAR(80)  DEFAULT NULL,
    status       VARCHAR(20)  NOT NULL DEFAULT 'active',
    frequency    VARCHAR(120) DEFAULT NULL,
    website      VARCHAR(500) DEFAULT NULL,
    description  TEXT,
    created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_museum_event_slug (slug)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS museum_event_hosts (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    event_id   INT         NOT NULL,
    museum_id  INT         NOT NULL,
    role       VARCHAR(10) NOT NULL DEFAULT 'host',
    FOREIGN KEY (event_id)  REFERENCES museum_events(id) ON DELETE CASCADE,
    FOREIGN KEY (museum_id) REFERENCES museums(id)       ON DELETE CASCADE,
    UNIQUE KEY uq_event_host (event_id, museum_id),
    INDEX idx_event_host_museum (museum_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS museum_event_dates (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    event_id    INT          NOT NULL,
    year        SMALLINT     NOT NULL,
    start_date  DATE         DEFAULT NULL,
    end_date    DATE         DEFAULT NULL,
    date_text   VARCHAR(160) DEFAULT NULL,
    note        VARCHAR(160) DEFAULT NULL,
    tentative   TINYINT(1)   NOT NULL DEFAULT 0,
    cancelled   TINYINT(1)   NOT NULL DEFAULT 0,
    FOREIGN KEY (event_id) REFERENCES museum_events(id) ON DELETE CASCADE,
    UNIQUE KEY uq_event_year (event_id, year),
    INDEX idx_event_date_start (start_date)
) ENGINE=InnoDB;

SELECT (SELECT COUNT(*) FROM museum_events)      AS events,
       (SELECT COUNT(*) FROM museum_event_hosts) AS host_links,
       (SELECT COUNT(*) FROM museum_event_dates) AS dated_years;
