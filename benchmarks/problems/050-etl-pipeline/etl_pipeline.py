"""ETL pipeline: extract, transform, and load tabular records."""

from __future__ import annotations

from typing import Any


def extract(raw_rows: list[list[Any]], headers: list[str]) -> list[dict[str, Any]]:
    """Convert raw rows into list of dicts using headers as keys.

    Rows shorter than headers get None-padded. Extra columns are ignored.
    """
    records = []
    for row in raw_rows:
        record = {}
        for i, header in enumerate(headers):
            record[header] = row[i] if i < len(row) else None
        records.append(record)
    return records


def transform(records: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Clean and transform records.

    Steps:
        1. Strip whitespace from string values
        2. Drop records where ALL fields are None (empty records)
        3. Normalize empty strings to None

    Records with SOME None fields are valid partial records and MUST be kept.
    """
    cleaned = []
    for record in records:
        # Step 1 & 3: strip strings, normalize empty strings
        processed = {}
        for key, value in record.items():
            if isinstance(value, str):
                value = value.strip()
                if value == "":
                    value = None
            processed[key] = value

        # Step 2: drop fully-empty records
        # BUG: uses `any` instead of `all` — drops records with ANY None field
        if any(v is None for v in processed.values()):
            continue

        cleaned.append(processed)
    return cleaned


def load(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Simulate loading records and return summary stats."""
    return {
        "total_loaded": len(records),
        "fields": list(records[0].keys()) if records else [],
        "records": records,
    }


def run_pipeline(raw_rows: list[list[Any]], headers: list[str]) -> dict[str, Any]:
    """Run the full ETL pipeline: extract -> transform -> load."""
    records = extract(raw_rows, headers)
    cleaned = transform(records)
    return load(cleaned)
