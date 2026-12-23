# Airframe history pilot (December 23, 2026)

Review-only; no production writes. This contains 100 research IDs (55 Dayton, 45 Seattle), not 100 verified histories.

- `drafts_full_page.json`: 11 proposed draft events, four airframes; each official collection page retrieved and catalog identity checked through public API. Museum pages provide construction numbers, but catalog construction numbers are blank; only actual observed identity fields are used as import preconditions. These are drafts, not automatically publishable.
- `indexed_candidates_not_for_import.json`: seven candidate events for five airframes. Indexed first-party fact sheet excerpts support the date and event, but direct Dayton fact sheet retrieval returned access denied. Separate historical museum inventory corroborates B-36J (52-2220), Caproni (2378) and Memphis Belle (41-24485). The F-22 source explicitly identifies 91-4003. Do not bulk import this file until complete source retrieval/curator check.
- `research_queue.json`: 100 unique IDs, including the above nine, 91 still requiring milestone-level verification. This is a queue, not an assertion of source accuracy or current display status. It uses the two repository source worksheets as pointers, not event evidence. Identity metadata is the observed public API value where collected; missing fields are not inferred.

Validate exact identity against current live record before any writes; do not cross-assign dates associated with represented aircraft or model-level history. Inspect role-gated editor drafts, source dates and provenance before publication; no exhibit/status/registration edits from milestones.
