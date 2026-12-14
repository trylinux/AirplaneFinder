# Replica-alias migration — December 2026

Batches 9–14 marked replicas with a `replica` alias because `is_replica` did not exist yet (PR #32 added it). This pass moves the mark into the field.

## Method

- Source: a fresh `/api/v1/exhibits` dump, 2026-12-08 (31,581 records).
- Candidates: every record with an alias containing *replica*, *reproduction* or *mock*. That is 101 records, of which 100 had `is_replica` false.
- Every record changed has its own description saying it is a replica, reproduction, reconstruction, mock-up or modern build. No outside source was used.
- Only the bare marker aliases are dropped: `replica`, `mockup`, `mock-up` and `reproduction`. Descriptive aliases such as "Wright Flyer replica" stay, because they help search.
- 32114 (the Spitfire cockpit replica) also gets `completeness: cockpit`.

## File

`replica_alias_migration_dec2026.json` has 89 guarded patches. All 89 set `is_replica`, and 53 also drop a marker alias. Each patch is guarded by model, tail and museum link. The dry run against the live site showed 89 PATCH lines and no skips.

## Not changed: flagged for review (11)

In these records the alias says replica, but the description shows a genuine or partly original airframe, or the evidence is mixed. Both the alias and `is_replica` are left untouched.

| ID | Museum | Model | Tail | Why |
|---|---|---|---|---|
| 13419 | 1447 | HS 748 | H1178 | HS 748 with a dummy rotodome ('AWACS mock-up'): a genuine airframe. |
| 20123 | 2675 | Air Camper |  | Pietenpol Air Camper homebuilt: nothing in the record supports 'replica'. |
| 20624 | 2697 | F.VIIb | NX4204 | Fokker F.VIIb/3m NX4204: nothing in the record supports 'replica'. |
| 17561 | 2121 | Do 335 |  | Do 335 reconstruction incorporating many original parts. |
| 17574 | 2121 | F 13 |  | Junkers F 13: sources differ on original vs reconstruction. |
| 24059 | 3169 | BT-13 | N56867 | Genuine BT-13B N56867 rebuilt to look like a Val for a film. |
| 19249 | 2263 | A6M |  | A6M (Salis): the record does not say whether it is a replica. |
| 24569 | 3226 | 7 | N3033E | Genuine Aeronca 7AC N3033E, c/n 7AC-6619; the alias looks wrong. |
| 17713 | 2138 | Normalsegelapparat |  | Lilienthal Normalsegelapparat built by Hans Richter under licence: a period copy, not a modern replica. |
| 12228 | 1318 | Hurricane | 11 | Hurricane IIA reconstruction around a genuine fuselage truss, centre section and undercarriage. |
| 12240 | 1318 | Ki-43 |  | Ki-43 reconstruction around a recovered wing, propeller and engine. |

Already correct: 25942 (P-51 replica, `is_replica` already true; descriptive alias kept).
