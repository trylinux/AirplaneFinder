# Automatic deploys (GitHub Actions)

Push to `main` -> tests + `pip-audit` -> SSH to production -> `scripts/deploy_remote.sh`
fast-forwards `/storage/AirplaneFinder`, reinstalls requirements if they changed,
restarts `airplanefinder`, and polls `/api/v1/stats`. Any failure after the checkout
moves rolls back to the previous commit and restarts it. Pull requests run tests and
the audit only; nothing deploys from a PR.

Workflow: `.github/workflows/deploy.yml`. Server script: `scripts/deploy_remote.sh`.

## Migrations are NOT automatic

`schema.sql` / `migrate_*.sql` are applied by hand. **Apply a migration to live
before merging the code that needs it.** The deploy prints `MIGRATION-WARNING` (also
a GitHub annotation and job summary) when a push touches those files, as a reminder.
The migrations are additive and re-runnable, so applying early is safe.

## One-time server setup

**Bootstrap order matters.** The deploy key's forced command runs
`scripts/deploy_remote.sh`, which only exists on the server once the commit that
adds it is there. So the first deploy of that commit is manual
(`git pull --ff-only && .venv/bin/pip install -r requirements-prod.txt && sudo systemctl restart airplanefinder`),
and only then are the GitHub secrets added. The Actions deploy job of that first
push fails for lack of secrets, which is expected.

Run as root/sudo on the production host. `debian` below is the user that owns
`/storage/AirplaneFinder`; substitute if different.

1. **Deploy key** (on your laptop, not the server):

   ```bash
   ssh-keygen -t ed25519 -N '' -C airplanefinder-deploy -f ./airplane_deploy
   ```

2. **Lock the key to the deploy script** in `~debian/.ssh/authorized_keys`, one line:

   ```
   restrict,command="/bin/bash /storage/AirplaneFinder/scripts/deploy_remote.sh" ssh-ed25519 AAAA... airplanefinder-deploy
   ```

   `restrict` disables shell, forwarding and pty. The only thing the key can do is
   run the script, and the script accepts only a 40-hex sha that is on `origin/main`.

3. **Passwordless restart, and nothing else** — `/etc/sudoers.d/airplanefinder-deploy`
   (edit with `visudo -f`):

   ```
   debian ALL=(root) NOPASSWD: /usr/bin/systemctl restart airplanefinder
   ```

4. **The checkout must be able to `git fetch` on its own** (read-only deploy key or
   HTTPS token on the server). Test: `cd /storage/AirplaneFinder && git fetch origin main`.
   The tracked tree must be clean (`git status --short -uno` prints nothing);
   untracked/ignored files (`web.config`, `.venv`, `logs/`) are untouched.

5. **Pin the host key** so the runner never trusts-on-first-use:

   ```bash
   ssh-keyscan -t ed25519 <host-or-ip>      # paste the output into DEPLOY_KNOWN_HOSTS
   ```

   Compare the fingerprint to `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` on the server.

6. Dry run by hand: `sudo -u debian bash /storage/AirplaneFinder/scripts/deploy_remote.sh`
   (already at origin/main, so it only restarts and health-checks).

## GitHub setup (repo trylinux/AirplaneFinder)

Settings -> Environments -> New environment **production**. Add a required reviewer
if you want a manual approval gate before each deploy. Then add to that environment:

| Secret | Value |
|---|---|
| `DEPLOY_HOST` | server hostname or IP |
| `DEPLOY_USER` | `debian` (owner of the checkout) |
| `DEPLOY_PORT` | optional, default 22 |
| `DEPLOY_SSH_KEY` | contents of `airplane_deploy` (private key) |
| `DEPLOY_KNOWN_HOSTS` | output of `ssh-keyscan` from step 5 |

Optional variable `PUBLIC_URL` (default `https://airplane.museum`) is what the runner
curls after the deploy.

Also worth enabling: branch protection on `main` requiring the `test` check.

## Operating it

- **Manual deploy / redeploy:** Actions -> "CI and deploy" -> Run workflow (on `main`).
  Tick *skip_audit* to bypass the `pip-audit` gate (an unrelated CVE should not block a hotfix).
- **Roll back a bad release:** `git revert` on `main` and push. The script refuses to
  move the checkout backwards, which keeps rollbacks in git history.
- **Exit codes from the script:** 0 deployed; 1 failed (rolled back and healthy, or
  refused before changing anything); 2 failed and the rollback is also unhealthy.
- **Python:** CI runs 3.13. If the server's `.venv` is on a different minor version,
  align them (the README covers rebuilding an orphaned venv).
