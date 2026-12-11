"""Aliases that name a different aircraft type, by the record's own model.

`data/_research/aircraft_name_table.tsv` gives each *family* a list of names,
and a family is keyed on the base designation with the mission prefix stripped.
That merges types that share a number but are different aeroplanes: UH-1 and
AH-1 both become H-1, so every utility Huey picked up "Cobra", "SuperCobra" and
"King Cobra", and every AH-1 picked up "Huey" and "Iroquois". Search is a plain
LIKE across aliases, so a search for "Cobra" returned 668 Hueys.

`data/_research/alias_exclusions.tsv` lists, per model string, the names that
do not belong on it. Each row:

    models           semicolon list of model strings, compared case-insensitively
    keep_if_variant  optional regex on the variant; when it matches, the names
                     are legitimate for that record and are kept (the Twin Huey
                     stays on a UH-1N, Kurnass stays on an F-4E)
    names            semicolon list; matched after folding case, accents,
                     spaces and punctuation, so "SeaCobra" and "Sea Cobra" are
                     one entry
    reason           why, in one line

The bar is the one `type_alias_map.py` sets for designations: a name stays when
it names this airframe (its type, its variant, a licence or foreign-service
name, or a sibling built on the same airframe). It goes when it names a
separate derived type, a different variant the record is not, or an unrelated
aircraft that collided in the family key.

Used by `plan_alias_cleanup.py` to strip existing aliases and by
`plan_names.py` so the name pass never adds them back.
"""
from __future__ import annotations

import csv
import os
import re
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLE = os.path.join(ROOT, "data", "_research", "alias_exclusions.tsv")


def fold(name: str) -> str:
    s = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())


def load(path: str = TABLE) -> list[dict]:
    rules = []
    with open(path, encoding="utf-8", newline="") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            models = {m.strip().upper() for m in row["models"].split(";") if m.strip()}
            names = {fold(n) for n in row["names"].split(";") if n.strip()}
            keep = row.get("keep_if_variant") or ""
            rules.append({
                "models": models,
                "keep": re.compile(keep) if keep else None,
                "names": names,
                "reason": row["reason"].strip(),
            })
    return rules


_RULES: list[dict] | None = None


def rules() -> list[dict]:
    global _RULES
    if _RULES is None:
        _RULES = load()
    return _RULES


def excluded(model: str | None, variant: str | None, name: str,
             table: list[dict] | None = None) -> str | None:
    """Return the reason `name` does not belong on this model/variant, else None."""
    m = (model or "").strip().upper()
    v = (variant or "").strip()
    k = fold(name)
    if not m or not k:
        return None
    for r in (table if table is not None else rules()):
        if m in r["models"] and k in r["names"]:
            if r["keep"] is not None and r["keep"].search(v):
                return None
            return r["reason"]
    return None


def clean(model: str | None, variant: str | None, aliases: list[str],
          table: list[dict] | None = None) -> tuple[list[str], list[tuple[str, str]]]:
    """Split aliases into (kept, [(dropped, reason), ...]), order preserved."""
    kept, dropped = [], []
    for a in aliases or []:
        why = excluded(model, variant, a, table)
        if why:
            dropped.append((a, why))
        else:
            kept.append(a)
    return kept, dropped
