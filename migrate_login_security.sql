-- Login hardening from the November 2026 security review.
--
-- APPLY THIS TO LIVE BEFORE DEPLOYING THE CODE THAT NEEDS IT. The User model
-- selects users.session_token on every authenticated request and the login
-- form reads login_throttle, so the new code fails on a database without
-- them. The old code ignores both, so applying early is safe.
--
-- 1. users.session_token
--    A per-user secret that is part of the Flask-Login identity
--    ("<id>:<session_token>"). Before it, the remember-me cookie was just the
--    signed user id: it never expired server-side and could not be revoked,
--    so a copied cookie kept working after logout and after a password
--    change. Rotating this value (logout, password change, role change,
--    deactivation) now invalidates every cookie issued before the rotation.
--    Left NULL here on purpose: the app fills it at the user's next login,
--    and a NULL token cannot authenticate. Everyone is signed out once when
--    the new code goes live.
--
-- 2. login_throttle
--    Failed-login counter per (username, client address). The five-strike
--    lock used to be on the account, which let anyone lock a named user out
--    with five bad guesses. The fast lock is now scoped to the address doing
--    the guessing; the account-wide lock remains as a slower backstop
--    ([auth] lockout_global_max_attempts, default 50). Rows are pruned by
--    the app after a day.
--
-- Safe to re-run: both steps are guarded.

SET @ddl = (
    SELECT IF(
        COUNT(*) = 0,
        "ALTER TABLE users
             ADD COLUMN session_token VARCHAR(64) NULL DEFAULT NULL AFTER locked_until",
        "SELECT 'users.session_token already present' AS note"
    )
    FROM information_schema.COLUMNS
    WHERE TABLE_SCHEMA = DATABASE()
      AND TABLE_NAME   = 'users'
      AND COLUMN_NAME  = 'session_token'
);
PREPARE stmt FROM @ddl;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

CREATE TABLE IF NOT EXISTS login_throttle (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    username      VARCHAR(80) NOT NULL,
    ip            VARCHAR(45) NOT NULL,
    failed_count  INT         NOT NULL DEFAULT 0,
    locked_until  DATETIME    NULL DEFAULT NULL,
    updated_at    DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_login_throttle (username, ip),
    INDEX idx_login_throttle_updated (updated_at)
) ENGINE=InnoDB;
