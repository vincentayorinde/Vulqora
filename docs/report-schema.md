# Vulqora report format v1

JSON object: `schema_version: 1`, `name` (1–160 characters), `scope` (1–300), `coverage` (1–150), `complete` (boolean), optional `timestamp` (string), `findings` (array, maximum 10,000). Workspace limits file size to 8 MiB.

Each finding requires `id` (1–150), `title` (1–200), `severity` (critical, high, medium, low, info), `asset` (1–300), `location` (1–300), and `source` (1–150). Optional strings: `evidence`, `remediation` (up to 2,000 each), `confidence` (up to 120). Optional strings exceeding limits are truncated and unknown fields discarded on import.

Stable identity is the tuple (asset, location, source, id). Duplicate identities are rejected. Matching scope and coverage enable comparison; neither is independently verified. Current observations matching baseline identities are persisting; unmatched current observations are new. Unmatched baseline identities are not observed only when both reports declare completeness. Missing does not mean fixed. With incomplete baseline coverage, new means not present in that baseline, not proven first occurrence.

The CLI supplies its own coverage identifier and scope. For other sources, declare stable scope and comparable coverage honestly. Do not insert secrets or raw sensitive payloads.
