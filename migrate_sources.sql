-- Sources and citations. Run once on an existing database before deploying
-- the sources feature. No existing table is altered; records with no
-- citations simply show no Sources section. See citations.py / models.py.
--
-- Rollback: DROP TABLE museum_citations; DROP TABLE aircraft_citations;
--           DROP TABLE sources;

CREATE TABLE IF NOT EXISTS sources (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    slug          VARCHAR(80)  NOT NULL,
    name          VARCHAR(200) NOT NULL,
    publisher     VARCHAR(200) DEFAULT NULL,
    homepage_url  VARCHAR(500) DEFAULT NULL,
    -- registry, database, museum, official, reference, imagery, photo,
    -- news, survey, other -- SOURCE_KINDS in models.py is authoritative.
    kind          VARCHAR(20)  NOT NULL DEFAULT 'other',
    notes         TEXT         DEFAULT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uq_source_slug (slug)
) ENGINE=InnoDB;

-- basis: 'record' = consulted for this record; 'batch' = the record came
-- from a research batch that used this source. source_date is ISO-8601
-- truncated to known precision (YYYY / YYYY-MM / YYYY-MM-DD).
-- citation_key = sha1(source_id|url|lower(title)|basis), so re-sending a
-- citation updates it in place instead of duplicating it.
CREATE TABLE IF NOT EXISTS aircraft_citations (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    aircraft_id   INT           NOT NULL,
    source_id     INT           NOT NULL,
    url           VARCHAR(1000) DEFAULT NULL,
    title         VARCHAR(300)  DEFAULT NULL,
    source_date   VARCHAR(10)   DEFAULT NULL,
    basis         VARCHAR(10)   NOT NULL DEFAULT 'record',
    position      INT           NOT NULL DEFAULT 0,
    citation_key  CHAR(40)      NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (aircraft_id) REFERENCES aircraft(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id)   REFERENCES sources(id)  ON DELETE RESTRICT,
    UNIQUE KEY uq_aircraft_citation (aircraft_id, citation_key),
    INDEX idx_aircraft_citation_source (source_id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS museum_citations (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    museum_id     INT           NOT NULL,
    source_id     INT           NOT NULL,
    url           VARCHAR(1000) DEFAULT NULL,
    title         VARCHAR(300)  DEFAULT NULL,
    source_date   VARCHAR(10)   DEFAULT NULL,
    basis         VARCHAR(10)   NOT NULL DEFAULT 'record',
    position      INT           NOT NULL DEFAULT 0,
    citation_key  CHAR(40)      NOT NULL,
    created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (museum_id) REFERENCES museums(id) ON DELETE CASCADE,
    FOREIGN KEY (source_id) REFERENCES sources(id) ON DELETE RESTRICT,
    UNIQUE KEY uq_museum_citation (museum_id, citation_key),
    INDEX idx_museum_citation_source (source_id)
) ENGINE=InnoDB;
