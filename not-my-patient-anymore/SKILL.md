---
name: not-my-patient-anymore
description: "Not My Patient Anymore (handoff): A handoff is complete when someone accepts it. Synthetic-data, read-only/internal-draft neurosymbolic clinical workflow skill."
metadata:
  version: 0.1.0
  alias: /handoff
---

# Not My Patient Anymore (`/handoff`)

> *A handoff is complete when someone accepts it.*

Stopping clinical hot-potato before 'I thought the night team had it' becomes a safety incident.

## Intended Use and Safety Boundary

- **v1 scope:** Synthetic fixtures, read-only projection, or unsigned internal review drafts only.
- **Never:** No autonomous clinical triage, diagnosis, prescription, EHR writeback, patient messaging, or legal disclosure.
- **Abstention:** Missing, stale, or conflicting records remain explicitly `unknown` or `conflicting` via `draft_gate()`.
- **Untrusted input:** All clinical narratives and external documents are sanitized as untrusted data.

## Subcommands

- `handoff map --fixture fixtures/<file>.json`
- `handoff inspect --fixture fixtures/<file>.json`
- `handoff propose --fixture fixtures/<file>.json`
- `handoff review --fixture fixtures/<file>.json`
- `handoff export --fixture fixtures/<file>.json`

## Supported CLI Options

`--help`, `--version`, `--config <path>`, `--output <path>`, `--format <table|json|jsonld|markdown>`, `--verbose`, `--dry-run`.

## Reusable Bundled Artifacts

- `scripts/evidence_store.py` — SHA-256 provenance, tenant/subject isolation, effective/recorded/ingested timestamps.
- `scripts/neurosymbolic.py` — Typed KG, role-labelled HG, acyclic `WorkflowDAG`, tri-state checks, `draft_gate()`.
- `scripts/ontology_io.py` — Fixed-context JSON-LD 1.1 serializer and SHACL shape validator.
- `scripts/domain_engine.py` — Domain-specific workflow engine for Not My Patient Anymore.
- `references/worked-examples.md` — Worked input/output pairs and expected gate outputs.
