-- Learn tab: long-form histories of aircraft types.
--
-- One type_histories row per aircraft_types row (UNIQUE), with ordered
-- sections and numbered citations. The citation table has the same shape
-- as aircraft_citations / museum_citations and points at the shared
-- sources registry, so a history is sourced exactly like a record.
--
-- Text is plain (blank-line paragraphs, "[n]" citation markers), rendered
-- with autoescaping: no HTML is ever stored or emitted from these columns.
--
-- CASCADE from aircraft_types: deleting a type deletes its history, since
-- the history describes nothing else. sources is RESTRICT, as elsewhere.
--
-- Requires migrate_aircraft_types.sql and migrate_sources.sql.
-- Safe to re-run: CREATE TABLE IF NOT EXISTS.

USE airplane_museum_tracker;

CREATE TABLE IF NOT EXISTS type_histories (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    aircraft_type_id INT          NOT NULL,
    summary          TEXT         NOT NULL,
    status           VARCHAR(10)  NOT NULL DEFAULT 'draft',
    created_by       INT          DEFAULT NULL,
    updated_by       INT          DEFAULT NULL,
    created_at       TIMESTAMP    DEFAULT CURRENT_TIMESTAMP,
    updated_at       TIMESTAMP    DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_type_history_type (aircraft_type_id),
    INDEX idx_type_history_status (status),
    FOREIGN KEY (aircraft_type_id) REFERENCES aircraft_types(id) ON DELETE CASCADE,
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (updated_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS type_history_sections (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    history_id  INT          NOT NULL,
    position    INT          NOT NULL DEFAULT 0,
    heading     VARCHAR(120) NOT NULL,
    body        TEXT         NOT NULL,
    INDEX idx_ths_history (history_id, position),
    FOREIGN KEY (history_id) REFERENCES type_histories(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS type_history_citations (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    history_id     INT           NOT NULL,
    source_id      INT           NOT NULL,
    url            VARCHAR(1000) DEFAULT NULL,
    title          VARCHAR(300)  DEFAULT NULL,
    source_date    VARCHAR(10)   DEFAULT NULL,
    basis          VARCHAR(10)   NOT NULL DEFAULT 'record',
    position       INT           NOT NULL DEFAULT 0,
    citation_key   CHAR(40)      NOT NULL,
    created_at     TIMESTAMP     DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_type_history_citation (history_id, citation_key),
    INDEX idx_thc_source (source_id),
    FOREIGN KEY (history_id) REFERENCES type_histories(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id)  REFERENCES sources(id)        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
