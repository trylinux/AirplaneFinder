# Aircraft name normalisation

`data/_research/aircraft_name_table.tsv` is a curated table of 1,228 aircraft
families: for each one, the popular name that belongs in `model_name` and every
other name the family is known by, which belong in `aliases`.

It exists because search (`_build_aircraft_filter` in app.py) is a plain
`LIKE %q%` across manufacturer, model, variant, full_designation, model_name,
aircraft_name and aliases. That means a family is only findable by a name if
**every** member of it carries that name somewhere. Before this pass, 43% of
aircraft had no `model_name` at all, some B-29s carried `Enola Gay` where
`Superfortress` belonged, and `super fortress` matched nothing because the
stored form was solid.

## The table

| column | meaning |
|---|---|
| `family` | base designation with the mission-modifier prefix stripped (`WB-50` → `B-50`), or the type name where the model is not a designation |
| `mfr_key` | normalised manufacturer, so Republic F-84 and Avro CF-105 never merge |
| `canonical` | the name to write into `model_name` when a record has none; `NONE` where the type genuinely has no popular name |
| `also_known_as` | every other legitimate name for any member of the family — sibling names, export and licence-built names, NATO reporting names, foreign-service names, RAF/Commonwealth names, and the name of a closely related family of the same lineage (a B-50 is a modernised B-29, so both carry Superfortress) |
| `variant_rules` | `MODEL=Name` pairs where members of one family carry genuinely different primary names |
| `confidence` | `high` or `low`; 1,170 of 1,228 are high |
| `note` | anything that needed saying — a merged designation, a misfiled name, a spelling to watch |

## Running it

    python3 scripts/snapshot.py            # pull the live database to a local cache
    python3 scripts/plan_names.py          # diff the cache against the table
    AIRPLANE_KEY=amt_... python3 scripts/apply_names.py --plan /path/to/name_plan.json --base-url https://airplane.museum --apply

`plan_names.py` writes `name_plan.json` and changes nothing. `apply_names.py`
PATCHes only the allowed name fields in the plan and skips values already equal
on the server. The planner includes existing aliases plus additions because
`PATCH /api/v1/aircraft/<id>` **replaces** aliases wholesale. Refresh stale plans
to avoid overwriting aliases added since the snapshot.

`overrides.py` holds the hand-adjudicated records: `MOVE` for genuine individual
airframe names that belong in `aircraft_name` (Enola Gay, Bockscar, Shoo Shoo
Baby, Mei-Ling), `REPLACE` for model_name values that were really a designation
or a description.

Re-run the whole thing after any large import; it is idempotent.

## Things to know

- The applier writes sequentially and stops on a failed request. Resolve a
  conflict and review the remaining plan before rerunning it.
- `variants()` in `plan_names.py` generates the spelling forms a substring search
  would otherwise miss: accent-stripped (`Delfín` → `Delfin`), camel-split
  (`SeaCobra` → `Sea Cobra`), solid (`Sea Cobra` → `SeaCobra`), and a hand list
  for solid compounds that are not camel-cased (`Superfortress` →
  `Super Fortress`). It deliberately does not de-space names with digits or
  three words, which only produced unreadable noise.

The apply runner previews by default. `--apply` enables writes; current values
are checked on each rerun, replacing the old workspace-specific applied-ID log.
Plans are data: unexpected fields are rejected, and failures return a nonzero
exit status. Rebuild/review stale plans before applying them.

## Names that belong to another type (Dec 2026)

The family key strips the mission prefix, so types that share a number merged:
UH-1 and AH-1 both became `H-1`, and `plan_names.py` gave every member the
union of the family's names *and every variant rule's value*. Every Huey
carried Cobra, SuperCobra and King Cobra; every Cobra carried Huey and
Iroquois. A catalogue scan found about 14,000 such aliases on 3,500 aircraft.

- `data/_research/alias_exclusions.tsv` lists, per model string, the names that
  do not belong on it, with an optional variant regex that keeps them where
  they do (Twin Huey on a UH-1N, Kurnass on an F-4E). The bar is the one
  `type_alias_map.py` uses: a name stays when it names this airframe, its
  variant, or a licence / foreign-service / same-airframe sibling name; it goes
  when it names a separate derived type, a variant the record is not, or an
  unrelated aircraft that collided in the family key.
- `plan_names.py` now takes only the record's own variant rule and never adds
  an excluded name.
- `plan_alias_cleanup.py` writes an `apply_corrections.py` file that strips
  them. Generate it from the live site immediately before applying: PATCH
  replaces the alias set, so a stale plan would drop aliases added since.
- `data/_research/alias_review_dec2026.tsv` is the remaining long tail: aliases
  whose name is mostly another model's `model_name`. Most are legitimate
  (Xavante on an MB-326, Mescalero on a 172, Tzukit on a CM.170); the ones that
  are not go into the exclusions table.
