Verify one museum's records on the user's aviation catalog airplane.museum against the museum's OWN website. Read-only research: do not call any airplane.museum write endpoint; touch only files in /home/claude/v/b35/.

INPUT: /home/claude/v/b35/db_{MID}.json — `museum` (name, website) and `aircraft` (id, manufacturer, model, variant, model_name, aircraft_name, tail_number, construction_number, display_status, description, aliases).

OUTPUT 1: /home/claude/v/b35/facts_{MID}.json — object keyed by DB aircraft id (string), re-saved after every record:
{"url": museum page for this airframe or null, "serial": serial/registration per museum or null, "variant_site": type+variant per museum, "status": "on_display|in_storage|under_restoration|not_on_site|elsewhere" (if the museum site cannot be read: keep the DB status, confidence low, issues "unverified: site unreachable"), "f": "1-3 sentence airframe-specific description IN YOUR OWN WORDS (no copied sentences; no meta like 'the page says'; null if the page is type-generic)", "issues": ["mismatch vs DB: serial, variant, status, replica not noted, possible duplicate, not listed by museum"], "confidence": "high|medium|low"}
OUTPUT 2: /home/claude/v/b35/missing_{MID}.json — list of aircraft the museum lists that match NO DB record: {"manufacturer","model","variant","name","serial","status","url","note"}.

METHOD
1. Find the museum's collection index (aircraft list / collection pages). Try plain `curl -sL` first (works for some sites; never set a fake User-Agent or try to bypass blocks). If curl is blocked (403/000), use WebFetch on index pages, and WebSearch with allowed_domains set to the museum's domain to locate individual pages.
2. Match site items to DB records: serial/registration first, then designation. Re-verify model AND variant before accepting a match — short serials collide and designation-only matching swaps variants. One site item ↔ at most one DB record.
3. DB records the museum doesn't list: status "not_on_site", say so in issues (could be loaned, stored, or a bad seed record).
4. Prefer the museum's own pages. Secondary sources only to settle a serial, and say which in issues.

PACING / BUDGET: WebSearch is shared by 20 agents (~200 per turn total) — use at most 5; rely on plain curl of the museum site first. WebFetch one at a time, `sleep 15` between fetches to the same domain. On error wait 60 s, retry once, then move on. Don't stop early: every DB record gets an entry.

FINISH: reply under 350 words: counts (matched / not_on_site / missing-from-DB), and a bullet list of every identity, serial or status mismatch and every likely duplicate (DB id, model, finding). The website domain in db_{MID}.json and pages of the museum's owner or operator (e.g. the base, air force, university, city or parent museum that runs it) count as first-party; say which in issues (keep url a bare URL).
STORED COPIES: if WebFetch says a page is a "stored copy" (retrieved_at unknown), write the words "stored copy" in the issues of every record that relies on it and set its confidence no higher than medium. Serials read only from photos: confidence no higher than medium.

HARD RULE (added after batch 8): never use the Wayback Machine, archive.org, archive.today, Arquivo.pt or any other archive/cache to reach a site that blocks or refuses you, and never call a site's internal API endpoints that need a session token. If the museum's own pages cannot be read with plain curl or WebFetch, record every DB record as unverified (keep DB status, confidence low) and stop.

NOT-ON-SITE RULE (added after batch 9): use "not_on_site" only when the museum publishes what looks like a complete aircraft list and the record is absent from it. If the site has no list, or only highlights/types, keep the DB status with confidence low and issue "unverified: not listed (site has no complete list)".

TLS RULE (added after batch 10): never modify, extend or build a CA/trust file, and never disable certificate checks. If a site fails TLS, try WebFetch once; if that fails too, mark all records unverified and stop.

SCRATCH RULE (added during batch 13): never write to /tmp. Put every downloaded page or temp file in your own folder /home/claude/v/b35/w{MID}/ (create it). Other agents run at the same time and share /tmp.
