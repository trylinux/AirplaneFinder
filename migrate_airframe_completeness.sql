-- Add aircraft.completeness and aircraft.is_replica: how much of the airframe
-- is actually there, and whether it is an original at all.
--
-- WHY
-- The register holds nose sections, fuselage sections, recovered wrecks and
-- replicas alongside whole original aircraft, and until now the only record
-- of the difference was a sentence in the description. Every count treated
-- them alike, so the Concorde page read 19 survivors of a type with 18:
-- 17 real airframes, the wooden full-scale replica at Hermeskeil and a test
-- fuselage section at Lyon-Corbas.
--
-- WHAT CHANGES
--   completeness ENUM('complete','cockpit','fuselage','section','wreckage')
--                NOT NULL DEFAULT 'complete'
--
--     complete  a whole airframe (or nothing recorded to the contrary)
--     cockpit   nose, cockpit or forward-fuselage section
--     fuselage  fuselage without wings and/or tail
--     section   any other part: a fuselage barrel, a wing, a fin
--     wreckage  recovered wreck or remains
--
--   is_replica   BOOLEAN NOT NULL DEFAULT FALSE
--
--     A replica, reproduction or mock-up. A separate column because it is a
--     separate question: the Hermeskeil Concorde is a COMPLETE replica, and
--     a replica nose is is_replica + completeness 'cockpit'.
--
-- Only an original, complete airframe is counted as a surviving aircraft.
-- Every existing row becomes complete and original, which is what every
-- count already assumed, so nothing changes on the site until records are
-- annotated.
--
-- ORDER OF OPERATIONS
-- Run this BEFORE deploying the code that reads the column: the model
-- selects it on every aircraft query. Then annotate records (PATCH
-- /api/v1/aircraft/<id> {"completeness": ..., "is_replica": ...}, the admin
-- edit form, or `completeness` / `is_replica` columns in an import CSV).
--
-- Safe to re-run: the DDL is guarded.

USE airplane_museum_tracker;

SET @ddl = (
    SELECT IF(
        COUNT(*) = 0,
        "ALTER TABLE aircraft
             ADD COLUMN completeness
                 ENUM('complete','cockpit','fuselage','section','wreckage')
                 NOT NULL DEFAULT 'complete' AFTER year_built,
             ADD COLUMN is_replica BOOLEAN NOT NULL DEFAULT FALSE AFTER completeness,
             ADD INDEX idx_completeness (completeness, is_replica)",
        "SELECT 'aircraft.completeness already present' AS note"
    )
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME   = 'aircraft'
      AND COLUMN_NAME  = 'completeness'
);
PREPARE stmt FROM @ddl;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT completeness, is_replica, COUNT(*) AS airframes
  FROM aircraft GROUP BY completeness, is_replica ORDER BY completeness, is_replica;

-- Review counts, read-only: rows still marked complete and original whose
-- own description says otherwise. Nothing here is updated automatically --
-- "displayed next to the nose section of ..." and "flown alongside a replica"
-- match too, so each row needs a human decision.
-- scripts/plan_completeness.py writes the same lists out for review.
SELECT COUNT(*) AS complete_rows_whose_description_suggests_a_part
  FROM aircraft
 WHERE completeness = 'complete'
   AND description REGEXP
       'nose section|cockpit section|forward fuselage|fuselage section|fuselage only|section only|cockpit only|nose only|not a complete|wreckage|remains of';

SELECT COUNT(*) AS original_rows_whose_description_suggests_a_replica
  FROM aircraft
 WHERE is_replica = FALSE
   AND description REGEXP 'replica|reproduction|mock-up|mockup|facsimile';
