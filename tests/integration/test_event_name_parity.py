"""Paridad del nombre de evento entre caminos de entrada."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from uuid import uuid4

import pytest
from mcp import Client

from sdlc_manager.config import Settings
from sdlc_manager.domain.enums import KnowledgeScope, ReviewStatus
from sdlc_manager.mcp.server import get_server_for_tests

ROOT = Path(__file__).parents[2]
EVENTS = ["file_changed", "file_change"]
FILES = ["artifacts/sample.artifact"]


def _database(tmp_path: Path) -> str:
    return f"sqlite:///{tmp_path / 'parity.db'}"


def _settings(tmp_path: Path) -> Settings:
    return Settings(
        database_url=_database(tmp_path),
        policy_paths=[str(ROOT / "knowledge" / "rules")],
        project_root=ROOT,
    )


def _cli_process_event(tmp_path: Path, payload: dict) -> dict:
    env = os.environ.copy()
    env.update(
        {
            "PYTHONPATH": str(ROOT / "src"),
            "SDLC_MANAGER_DATABASE_URL": _database(tmp_path),
            "SDLC_MANAGER_POLICY_PATHS": json.dumps([str(ROOT / "knowledge" / "rules")]),
            "SDLC_MANAGER_PROJECT_ROOT": str(ROOT),
            "SDLC_MANAGER_AUTO_MIGRATE": "false",
        }
    )
    completed = subprocess.run(
        [sys.executable, "-m", "sdlc_manager", "event", "process", "--stdin"],
        input=json.dumps(payload).encode(),
        capture_output=True,
        cwd=ROOT,
        env=env,
        check=False,
    )
    assert completed.returncode in {0, 10, 20}, completed.stderr.decode()
    return json.loads(completed.stdout)


def _event(event_type: str, project_id: object) -> dict:
    return {
        "event_id": str(uuid4()),
        "event_type": event_type,
        "source_client": "parity-test",
        "project_id": str(project_id),
        "timestamp": "2026-11-15T00:00:00Z",
        "affected_files": FILES,
        "stage": "implementation",
        "context": {},
    }


@pytest.mark.asyncio
@pytest.mark.parametrize("event", EVENTS)
async def test_all_entry_points_return_the_same_rules_for_both_names(
    tmp_path: Path, event: str
) -> None:
    settings = _settings(tmp_path)
    server, container = get_server_for_tests(settings)
    project = container.service.create_project("Paridad")
    practice = container.service.register_practice(
        title="Revisar artefactos",
        context="Cambios de artefactos",
        triggers={"event": "file_change", "file_extensions": [".artifact"]},
        intervention_message="Comparar con la referencia",
        severity="LOW",
        scope=KnowledgeScope.PROJECT,
        project_id=project.id,
    )
    container.service.review_practice(practice.id, ReviewStatus.APPROVED, "reviewer")

    async with Client(server) as client:
        rules = await client.call_tool(
            "get_applicable_rules",
            {
                "input": {
                    "project_id": str(project.id),
                    "event": event,
                    "stage": "implementation",
                    "changed_files": FILES,
                    "context": {},
                }
            },
        )
        practices = await client.call_tool(
            "get_applicable_practices",
            {
                "input": {
                    "event": event,
                    "stage": "implementation",
                    "changed_files": FILES,
                    "project_id": str(project.id),
                }
            },
        )
        processed = await client.call_tool(
            "process_sdlc_event", {"input": _event(event, project.id)}
        )

    assert rules.is_error is False
    assert practices.is_error is False
    assert processed.is_error is False
    expected_rules = ["DEMO-001"]
    expected_practices = [str(practice.id)]
    assert [rule["id"] for rule in rules.structured_content["rules"]] == expected_rules
    assert [item["id"] for item in practices.structured_content["practices"]] == expected_practices
    assert processed.structured_content["status"] == "PROCESSED"
    assert processed.structured_content["triggered_rules"] == expected_rules
    assert processed.structured_content["applicable_practices"] == expected_practices

    cli = _cli_process_event(tmp_path, _event(event, project.id))
    assert cli["status"] == "PROCESSED"
    assert cli["triggered_rules"] == expected_rules
    assert cli["applicable_practices"] == expected_practices
