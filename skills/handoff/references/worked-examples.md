# Worked Examples — Not My Patient Anymore (`/handoff`)

## Example 1: Primary synthetic workflow (`shift_change.json`)

```bash
python skills/handoff/scripts/handoff.py map --fixture fixtures/shift_change.json --verbose
```

- Verifies tenant isolation and SHA-256 source record provenance.
- Builds typed KG nodes and role-labelled `QualifiedRelation` hyperedges.
- Returns explicit gate status (`draft` or `review`) with owner accountability.

## Example 2: JSON-LD dry-run export

```bash
python skills/handoff/scripts/handoff.py export --fixture fixtures/unaccepted_transfer.json --format jsonld --dry-run
```

- Emits local-context JSON-LD 1.1 (`@context` + `@graph`) validated against `ontology/shapes.ttl`.
