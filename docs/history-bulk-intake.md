# Source-backed individual airframe history intake

Use this curator workflow for a pilot or subsequent batches. No schema change is
needed beyond the existing airframe-history feature. Do not treat model histories,
catalog descriptions, batch-level provenance, a painted registration, or service
of a similar serial as evidence for a specific aircraft. Research the exact
individual airframe. Cite a consulted record-level source (URL or publication
and page) for every milestone. Preserve partial dates and uncertainty instead
of inventing a full date; leave unsupported events out. Operator/owner, historical
serial and location describe that point in time, not necessarily today's exhibit.

## Batch JSON

Use a JSON file with one object per milestone, at most 500 rows per request.
Identify the exact current catalog record by stable numeric ID and expected full
designation plus at least one current serial or construction number. Include
both identifiers when available; also include operator_country and is_replica
when known. Every supplied non-null identifier must match exactly (including
punctuation and leading zeros). An alias alone is not sufficient. Reconcile
identity changes or ambiguous records before retrying. This synthetic example
is **not** an actual catalog row or verified history:

```json
{
  "rows": [
    {
      "aircraft_id": 1,
      "expected_identity": {
        "full_designation": "Example 100",
        "tail_number": "00123",
        "construction_number": "000456",
        "is_replica": false
      },
      "event_type": "delivered",
      "title": "Delivered to first operator",
      "event_year": 1954,
      "event_month": null,
      "event_day": null,
      "operator": "Example operator",
      "registration": "123",
      "description": "Researcher's concise paraphrase of the specific source evidence.",
      "source_name": "Example archive, page 12",
      "is_approximate": false,
      "is_published": false
    }
  ]
}
```

Allowed event types are built, delivered, service, registration, transfer,
restoration, retirement, display, other. The remaining optional fields match
the individual history editor. Do not include prose outside the defined fields
in the import file. Keep separate research notes, including contradictions,
sources considered but rejected, and proposed records requiring human review.

## Preview and apply

Use a readwrite API key for the **intended** environment, starting on a test
instance with a seeded fixture. Treat the key as a secret; do not embed it in a
research file, commit it or share it. Preview is the default and does not write.

```sh
# Set AF_BASE and AF_KEY securely in your operator shell.
curl -sS -H "Authorization: Bearer $AF_KEY" -H 'Content-Type: application/json' \
  --data-binary @history-batch.json "$AF_BASE/api/v1/history/bulk" > preview.json
jq '{blocked, created, rows: [.rows[] | {index, aircraft_id, status, error}]}' preview.json
```

Rows report draft (proposed), duplicate, invalid, or conflict. Zero-based
index points into the submitted list. Any invalid or conflict row blocks the
entire apply (HTTP 400). Identical content, including its citation, matches
an existing draft or published milestone regardless of publication status.
Same airframe, type, case-insensitive title and exact date parts with changed
content is a conflict rather than an overwrite. This is **not** semantic
deduplication: similar titles, changed date precision and separate descriptions
may still refer to the same event. The curator should check the individual
history page for related entries and the underlying sources.

Once the preview has been inspected and the operator approves draft intake:

```sh
jq '.apply = true' history-batch.json > approved-drafts.json
curl -sS -H "Authorization: Bearer $AF_KEY" -H 'Content-Type: application/json' \
  --data-binary @approved-drafts.json "$AF_BASE/api/v1/history/bulk" > applied.json
jq '{applied, blocked, created, rows}' applied.json
```

Apply revalidates the exact identities, date precision and collisions inside
the transaction; bulk requests lock affected airframes in sorted order. New
rows have status created and an event ID. Repeated identical rows in one batch
are duplicate proposals and may have no event ID until they are committed; a
rerun after a successful import returns the existing event ID. A refused
batch creates nothing. Neither retry nor apply publishes or changes current
aircraft or exhibit data. Avoid simultaneous manual edits/creation for target
airframes during intake: this feature does not impose a uniqueness constraint on
all historical events.

## Curator review and explicit publication

Check the cited evidence and identity again, especially contested service,
serial transfers, restoration vs replica, and exhibit/ownership distinctions.
List the per-airframe curator page paths from the successful apply receipt:

```sh
jq -r '.rows[] | select(.status == "created") | .aircraft_id' applied.json \\
  | sort -nu | sed 's|^|/admin/aircraft/|; s|$|/history|'
```

Open those paths on the same intended environment. Use the returned event IDs
when reconciling each event against the management API; duplicates on a retry
may refer to an already reviewed event, so keep the first successful receipt.
Review each draft at `/admin/aircraft/{id}/history`, edit inaccuracies, and
explicitly check **Publish this milestone** only when approved, then save.
Managers/data admins can do this using the existing editor. The protected GET
`/api/v1/aircraft/{id}/history/manage` includes drafts; the public history route
does not. There is no batch publication at import; PATCH
`/api/v1/history/{event_id}` with `{"is_published": true}` remains explicitly
authorized through the existing readwrite route. For unfamiliar or conflicted
evidence leave a draft unpublished or return it to research. Only data admins
can delete milestones. Keep the batch input, preview, apply receipt, and
curator decisions as a reproducible record; compare public history and museum
assignment before and after. Do not infer current visit eligibility from a
historical display event.
