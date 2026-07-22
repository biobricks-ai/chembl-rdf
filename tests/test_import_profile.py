import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_dvc_pipeline_declares_materialized_outputs():
    pipeline=(ROOT/"dvc.yaml").read_text()
    assert "outs:" in pipeline
    assert any(token in pipeline for token in ("download","brick"))

def test_reference_profile_does_not_claim_tabular_coverage():
    coverage=json.loads((ROOT/"health/source-coverage.json").read_text())
    policy=json.loads((ROOT/"health/ontology-policy.json").read_text())
    status=json.loads((ROOT/"health/build-status.json").read_text())
    assert coverage["profile"]=="reference-rdf-import"
    assert coverage["tabular_conversion_coverage"]=="not-applicable"
    assert "source_checksum" in coverage["integrity_metrics"]
    assert policy["schema_ownership"]=="upstream"
    assert status["profile"]=="reference-rdf-import"

def test_inventory_evidence_is_not_misrepresented_as_graph_validation():
    report=json.loads((ROOT/"reports/reference-integrity.json").read_text())
    status=json.loads((ROOT/"health/build-status.json").read_text())
    assert report["status"]=="upstream-inventory-validated"
    assert report["available_evidence"]["files"]==21
    assert report["available_evidence"]["compressed_bytes"]>2_800_000_000
    assert status["status"]=="blocked-source-not-materialized"
    assert "statement cardinality" in report["missing"]
    assert "RDF content integrity" in report["evidence_limit"]

def test_committed_inventory_is_complete_and_self_consistent():
    inventory=json.loads((ROOT/"reports/upstream-inventory.json").read_text())
    assert inventory["file_count"]==len(inventory["files"])==21
    assert inventory["compressed_bytes"]==sum(item["bytes"] for item in inventory["files"])
    assert all(item["name"].endswith(".ttl.gz") and item["bytes"]>0 for item in inventory["files"])
