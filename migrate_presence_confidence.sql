-- Add aircraft_museum.presence_confidence, verified_at and verified_url: how
-- sure the register is that an aircraft is actually at a museum.
--
-- WHY
-- display_status answers "can I see it here?" but nothing recorded how well
-- that is known. 91% of links say on_display, and a link backed by the
-- museum's own page naming the airframe looked exactly like one seeded from
-- a 2015 forum post. The website-verification batches (Sep-Dec 2026) have
-- the evidence for ~20,000 links; it had nowhere to go.
--
-- WHAT CHANGES (on aircraft_museum, i.e. per link, not per airframe)
--   presence_confidence ENUM('confirmed','listed','reported','unverified')
--                       NOT NULL DEFAULT 'unverified'
--     confirmed   the museum's (or its operator's) own page names this airframe
--     listed      the museum's page lists the type, but not this airframe
--     reported    only registries, imagery or secondary sources place it here
--     unverified  no current evidence, or the museum's own list omits it
--   verified_at  DATE NULL          when that evidence was checked
--   verified_url VARCHAR(500) NULL  the page that was checked
--
-- A 'confirmed' older than two years is SHOWN as 'listed' until re-checked
-- (AircraftMuseum.presence_effective); the stored value is not rewritten.
--
-- Every existing link becomes 'unverified', which is the honest default.
-- data/cleanup_dec2026/presence_confidence_backfill_dec2026.json then sets
-- the levels from the verification evidence (scripts/apply_presence_confidence.py).
--
-- ORDER OF OPERATIONS
-- Run this BEFORE deploying the code that reads the columns: the model
-- selects them on every exhibit query.
--
-- Safe to re-run: the DDL is guarded.

USE airplane_museum_tracker;

SET @ddl = (
    SELECT IF(
        COUNT(*) = 0,
        "ALTER TABLE aircraft_museum
             ADD COLUMN presence_confidence
                 ENUM('confirmed','listed','reported','unverified')
                 NOT NULL DEFAULT 'unverified' AFTER display_status,
             ADD COLUMN verified_at DATE NULL DEFAULT NULL AFTER presence_confidence,
             ADD COLUMN verified_url VARCHAR(500) NULL DEFAULT NULL AFTER verified_at,
             ADD INDEX idx_presence (presence_confidence, verified_at)",
        "SELECT 'aircraft_museum.presence_confidence already present' AS note"
    )
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME   = 'aircraft_museum'
      AND COLUMN_NAME  = 'presence_confidence'
);
PREPARE stmt FROM @ddl;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT presence_confidence, COUNT(*) AS links
  FROM aircraft_museum GROUP BY presence_confidence ORDER BY presence_confidence;
