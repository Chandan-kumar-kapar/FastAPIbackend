"""Validate the Phase 0 design artifacts and installed dependency baseline."""

import json
import platform
import re
import subprocess
import tomllib
from graphlib import TopologicalSorter
from importlib.metadata import version
from pathlib import Path

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient
from packaging.requirements import Requirement
from pydantic import BaseModel, ConfigDict

from scripts.verify_phase0 import audit_counts
from scripts.verify_phase0 import test_counts as read_test_counts

ROOT = Path(__file__).resolve().parents[2]


def test_capability_graph() -> None:
    rows = json.loads((ROOT / "capabilities.json").read_text())
    index = {row["id"]: row for row in rows}
    assert len(index) == len(rows) >= 100
    assert {row["tier"] for row in rows} == {"T1", "T2", "T3"}
    assert {row["phase"] for row in rows} == set(range(11))
    graph = {key: row["dependencies"] for key, row in index.items()}
    for key, row in index.items():
        assert re.fullmatch(r"[A-Z]+-\d{2}", key)
        assert row["acceptance"] and row["sections"]
        assert row["enabled"] is False
        assert row["deployment"] == "NOT_ELIGIBLE"
        assert set(graph[key]) <= index.keys()
        assert all(index[dependency]["phase"] <= row["phase"] for dependency in graph[key])
        if row["tier"] == "T1":
            assert all(index[dependency]["tier"] == "T1" for dependency in graph[key])
        else:
            assert row["implementation"] == "DEFERRED"
    assert len(tuple(TopologicalSorter(graph).static_order())) == len(rows)


def test_traceability_matches_registry() -> None:
    subprocess.run(["python", "scripts/render_traceability.py", "--check"], cwd=ROOT, check=True)


def test_interpreter_and_reference_pins() -> None:
    pins = json.loads((ROOT / "reference-pins.json").read_text())
    assert (
        platform.python_version()
        == pins["python"]
        == (ROOT / ".python-version").read_text().strip()
    )
    assert subprocess.check_output(["uv", "--version"], text=True).split()[1] == pins["uv"]
    assert len(pins["images"]) >= 15
    for digest in pins["images"].values():
        assert re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
    for action in pins["actions"].values():
        assert re.fullmatch(r"[0-9a-f]{40}", action["commit"])
    assert re.fullmatch(r"[0-9a-f]{40}", pins["minio_source"]["commit"])


def test_installed_direct_dependencies_match_lock() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text())
    lock = tomllib.loads((ROOT / "uv.lock").read_text())
    locked = {(package["name"], package["version"]) for package in lock["package"]}
    entries = project["project"]["dependencies"] + [
        item for group in project["dependency-groups"].values() for item in group
    ]
    for entry in entries:
        requirement = Requirement(entry)
        installed = version(requirement.name)
        assert str(requirement.specifier) == f"=={installed}"
        assert (requirement.name, installed) in locked


@pytest.mark.asyncio
async def test_fastapi_starlette_pydantic_httpx_compatibility() -> None:
    class Probe(BaseModel):
        model_config = ConfigDict(extra="forbid", strict=True)
        value: int

    app = FastAPI()

    @app.post("/", response_model=Probe)
    async def probe(data: Probe) -> Probe:
        return data

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        assert (await client.post("/", json={"value": 7})).json() == {"value": 7}
        assert (await client.post("/", json={"value": "7"})).status_code == 422
        assert (await client.post("/", json={"value": 7, "extra": "field"})).status_code == 422
        assert (await client.get("/openapi.json")).status_code == 200


def test_phase0_scope_contains_required_deliverables() -> None:
    scope = json.loads((ROOT / "verification/phase_0.json").read_text())["scope"]
    required = {
        "ARCHITECTURE.md",
        "IMPLEMENTATION_PLAN.md",
        "MASTER_CHECKLIST.md",
        "THREAT_MODEL.md",
        "DATABASE_DESIGN.md",
        "TECHNOLOGY_STACK.md",
        "REQUIREMENTS_TRACEABILITY.md",
        "CAPABILITY_MATRIX.md",
        "PHASE_HANDOFF.md",
        "AGENTS.md",
    }
    assert set(scope["expected_deliverables"]) == required
    assert all((ROOT / path).read_text().strip() for path in required)
    rows = json.loads((ROOT / "capabilities.json").read_text())
    assert set(scope["requirements"]) == {row["id"] for row in rows if row["phase"] == 0}


def test_inconsistent_junit_totals_fail(tmp_path: Path) -> None:
    report = tmp_path / "junit.xml"
    xml = (
        '<testsuites><testsuite tests="1" errors="0" failures="0" skipped="{skipped}">'
        '<testcase name="test_required"/></testsuite></testsuites>'
    )
    report.write_text(xml.format(skipped=0))
    assert read_test_counts(report, {"test_required"})[1]
    report.write_text(xml.format(skipped=1))
    assert not read_test_counts(report, {"test_required"})[1]


def test_incomplete_dependency_audit_fails(tmp_path: Path) -> None:
    a = {"name": "example_package", "version": "1.0"}
    b = {"name": "example-other", "version": "2.0"}
    report = tmp_path / "audit.json"
    inventory = tmp_path / "inventory.json"
    inventory.write_text(json.dumps([a, b]))
    audit = [dict(a, name="example-package", vulns=[]), dict(b, vulns=[])]
    report.write_text(json.dumps({"dependencies": audit}))
    assert audit_counts(report, inventory)[1]
    for incomplete in (audit[:1], [audit[0], audit[0]], [audit[0], dict(audit[1], version="1.0")]):
        report.write_text(json.dumps({"dependencies": incomplete}))
        assert not audit_counts(report, inventory)[1]
