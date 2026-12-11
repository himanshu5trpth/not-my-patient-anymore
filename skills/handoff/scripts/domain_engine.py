"""Domain engine for Not My Patient Anymore (handoff)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from evidence_store import EvidenceStore, SourceRecord, TenantIsolationError
from neurosymbolic import (
    GateDecision,
    GateInput,
    KGNode,
    KnowledgeHyperGraph,
    QualifiedRelation,
    WorkflowDAG,
    check_required_event,
    draft_gate,
    sanitize_untrusted_text,
)
from ontology_io import export_jsonld, validate_graph_shapes

SKILL_NAME = 'Not My Patient Anymore'
SKILL_SLUG = 'not-my-patient-anymore'
ALIAS = 'handoff'
VERSION = "0.1.0"
QUIP = "Stopping clinical hot-potato before 'I thought the night team had it' becomes a safety incident."


def run_workflow(
    data: Dict[str, Any],
    subcommand: str = 'map',
    dry_run: bool = False,
    config: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    tenant_id = str(data.get("tenant_id") or (config or {}).get("tenant_id") or "")
    subject_id = str(data.get("subject_id") or "")
    policy_version = data.get("policy_version")
    feed_current = bool(data.get("feed_current", False))
    scope_complete = bool(data.get("scope_complete", False))

    if not tenant_id:
        raise TenantIsolationError("Missing tenant_id; cross-tenant guard blocked execution.")

    store = EvidenceStore(tenant_id=tenant_id)
    graph = KnowledgeHyperGraph(tenant_id=tenant_id)
    dag = WorkflowDAG()

    transfers = data.get("transfers", [])
    findings = []
    unaccepted = False
    for t in transfers:
        tid = t["id"]
        sender = t.get("sender") or "unassigned"
        recv = t.get("receiver") or "unassigned"
        acc = bool(t.get("accepted"))
        rec = SourceRecord(tenant_id=tenant_id, subject_id=subject_id, record_id=tid, record_type="TransferObligation", version="1", effective_at="2026-12-10T19:00:00Z", recorded_at="2026-12-10T19:00:00Z", payload=t)
        store.add_record(rec)
        graph.add_node(KGNode(tid, "Obligation", t["task"], {"sender": sender, "receiver": recv, "accepted": acc}))
        if recv == "unassigned":
            unaccepted = True
            findings.append({"kind": "no_owner_zone", "status": "unknown", "item": tid, "detail": f"{t['task']}: no receiving role assigned; sender ({sender}) retains responsibility.", "owner": sender})
        elif not acc:
            unaccepted = True
            findings.append({"kind": "unaccepted_transfer", "status": "not_observed", "item": tid, "detail": f"{t['task']}: sent to {recv}, acceptance not observed; sender ({sender}) remains owner.", "owner": sender})
        else:
            findings.append({"kind": "accepted_transfer", "status": "observed", "item": tid, "detail": f"{t['task']}: accepted by {recv} at {t.get('accepted_at')}.", "owner": recv})
        graph.add_hyperedge(QualifiedRelation(f"xfer-{tid}", "ResponsibilityTransfer", {"obligation": tid, "sender": sender, "receiver": recv}, (tid,), "handoff", str(policy_version or "v1"), "observed" if acc else "not_observed"))

    decision = draft_gate(GateInput(
        tenant_matches=True,
        subject_verified=bool(subject_id),
        authorized=True,
        source_current=feed_current,
        evidence_complete=scope_complete and not unaccepted,
        conflict_present=unaccepted,
        policy_version_known=bool(policy_version),
    ))

    repo_root = Path(__file__).resolve().parents[3]
    ctx_path = repo_root / "ontology" / "context.jsonld"
    if not ctx_path.exists():
        ctx_path = Path(__file__).resolve().parents[1] / "assets" / "context.jsonld"
    jsonld = export_jsonld(graph, ctx_path)
    shape_errors = validate_graph_shapes(jsonld)
    if shape_errors:
        decision = GateDecision.REVIEW

    return {
        "skill": SKILL_NAME,
        "slug": SKILL_SLUG,
        "alias": ALIAS,
        "version": VERSION,
        "subcommand": subcommand,
        "dry_run": dry_run,
        "tenant_id": tenant_id,
        "subject_id": subject_id,
        "decision": decision.value,
        "feed_current": feed_current,
        "scope_complete": scope_complete,
        "findings": findings,
        "shape_errors": shape_errors,
        "record_count": len(store.all_records()),
        "node_count": len(graph.nodes),
        "hyperedge_count": len(graph.hyperedges),
        "jsonld": jsonld,
    }
