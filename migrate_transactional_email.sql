-- Sign-up verification and password-reset email (Brevo).
--
-- Apply BEFORE deploying the code that uses it: the ORM reads these columns
-- on every user load, so the app errors until they exist. Safe to re-run:
-- every change is guarded.
--
-- Session invalidation on a password change already exists (session_token,
-- migrate_login_security.sql), so unlike the September draft of this
-- feature there is no auth_version column.
--
-- STEP 1 must return no rows before the unique index in STEP 3 can be
-- added. MySQL's default utf8mb4 collation compares case-insensitively, so
-- Pilot@x.com and pilot@x.com are duplicates here; the app now stores
-- addresses lower-cased.

USE airplane_museum_tracker;

UPDATE users SET email = NULL WHERE email IS NOT NULL AND TRIM(email) = '';
UPDATE users SET email = LOWER(TRIM(email)) WHERE email IS NOT NULL;

-- STEP 1: duplicates to resolve by hand (expect an empty result).
SELECT email AS duplicate_email, COUNT(*) AS accounts, GROUP_CONCAT(username) AS usernames
  FROM users
 WHERE email IS NOT NULL
 GROUP BY email
HAVING COUNT(*) > 1;

-- STEP 2: columns.
SET @has_verified := (SELECT COUNT(*) FROM information_schema.COLUMNS
                        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
                          AND COLUMN_NAME = 'email_verified_at');
SET @sql := IF(@has_verified = 0,
    'ALTER TABLE users ADD COLUMN email_verified_at TIMESTAMP NULL DEFAULT NULL AFTER email',
    'SELECT ''email_verified_at already present''');
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

SET @has_required := (SELECT COUNT(*) FROM information_schema.COLUMNS
                        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
                          AND COLUMN_NAME = 'email_verification_required');
SET @sql := IF(@has_required = 0,
    'ALTER TABLE users ADD COLUMN email_verification_required BOOLEAN NOT NULL DEFAULT FALSE AFTER email_verified_at',
    'SELECT ''email_verification_required already present''');
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

-- STEP 3: one account per address.
SET @has_email_uq := (SELECT COUNT(*) FROM information_schema.STATISTICS
                        WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
                          AND INDEX_NAME = 'uq_users_email');
SET @sql := IF(@has_email_uq = 0,
    'ALTER TABLE users ADD UNIQUE KEY uq_users_email (email)',
    'SELECT ''uq_users_email already present''');
PREPARE s FROM @sql; EXECUTE s; DEALLOCATE PREPARE s;

SELECT COLUMN_NAME, IS_NULLABLE, COLUMN_DEFAULT
  FROM information_schema.COLUMNS
 WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME = 'users'
   AND COLUMN_NAME IN ('email_verified_at', 'email_verification_required');
