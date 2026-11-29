-- Let a fact point at a TYPE, not just one airframe.
--
-- Every live fact was type-level trivia ("the SR-71 leaked fuel on the
-- ground") with aircraft_id NULL, because aircraft_id can only name one
-- airframe. So none of them linked anywhere in the catalogue.
--
-- designations holds one or more designations, comma separated ("SR-71",
-- "Harrier, AV-8, Sea Harrier"). The app matches them with the same
-- normalised key the aircraft_types library uses, so a fact reaches every
-- SR-71A/B/C however the model was written, appears on each of those
-- airframes' pages, and on /facts links to the type write-up (or to
-- /aircraft?designation=... when there is no write-up yet).
--
-- No index: the facts table is small and matched in Python.
-- Safe to re-run on MariaDB (ADD COLUMN IF NOT EXISTS).

USE airplane_museum_tracker;

ALTER TABLE aircraft_facts
    ADD COLUMN IF NOT EXISTS designations VARCHAR(255) DEFAULT NULL AFTER aircraft_id;
