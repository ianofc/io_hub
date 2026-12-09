from __future__ import annotations

import sys
from pathlib import Path

from fastapi.testclient import TestClient

HUB_ROOT = Path(__file__).resolve().parent.parent
if str(HUB_ROOT) not in sys.path:
    sys.path.insert(0, str(HUB_ROOT))

import spec_scanner as core
from server import create_hub_app, load_catalog_92


def test_catalog_contains_all_92_unique_projects_with_levels():
    items = load_catalog_92()
    ids = sorted(i["id"] for i in items)
    assert ids == list(range(1, 93))
    assert all(i["level"] in {1, 2, 3, 4} for i in items)
    assert all(len(i["description"]) >= 80 for i in items)


def test_io_hub_api_endpoints_and_static_audit():
    app = create_hub_app()
    client = TestClient(app)

    home = client.get("/")
    assert home.status_code == 200
    assert "IO HUB" in home.text

    health = client.get("/api/hub/health")
    assert health.status_code == 200
    assert health.json()["catalog_count"] == 92

    proj_resp = client.get("/api/hub/projects")
    assert proj_resp.status_code == 200
    body = proj_resp.json()
    assert len(body["catalog_92"]) == 92
    assert len(body["github_repos"]) >= 1
    assert len(body["local_projects"]) >= 1

    # 1-clique Heimdall Audit sobre o próprio IO Hub (deve passar 100% em Light Mode!)
    audit_resp = client.post("/api/hub/audit", json={"project": str(HUB_ROOT)})
    assert audit_resp.status_code == 200
    audit_data = audit_resp.json()
    assert audit_data["passed"] is True
    assert audit_data["violations_count"] == 0

    # Dogfooding direto nos arquivos do Hub
    violations = core.run_static_checks(
        HUB_ROOT, ["index.html", "css/hub.css", "js/hub.js", "server.py"]
    )
    assert violations == []

    # Separação oficial dos 4 pilares + novos agentes Control Plane (Doctor, QA, Memory)
    arch = client.get("/api/hub/architecture")
    assert arch.status_code == 200
    arch_data = arch.json()
    keys = [p["key"] for p in arch_data["pillars"]]
    assert keys == ["pentaia", "hemera", "penta-spec-cli", "io_hub"]
    assert all(p["has_architecture_doc"] is True for p in arch_data["pillars"])

    doctor_resp = client.post("/api/hub/doctor", json={"project": str(HUB_ROOT)})
    assert doctor_resp.status_code == 200
    assert doctor_resp.json()["critical_count"] == 0

    qa_resp = client.post("/api/hub/qa", json={"project": str(HUB_ROOT)})
    assert qa_resp.status_code == 200
    assert qa_resp.json()["source_files_count"] >= 1

    mem_resp = client.get("/api/hub/memory", params={"project": str(HUB_ROOT)})
    assert mem_resp.status_code == 200
    assert "notes" in mem_resp.json()
