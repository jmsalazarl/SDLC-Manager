from __future__ import annotations

from dataclasses import replace
from uuid import uuid4

import pytest
from mcp.shared.exceptions import MCPError

from sdlc_manager.application.services.sdlc_service import ApplicationError
from sdlc_manager.domain.errors import ErrorCode, SdlcError
from sdlc_manager.domain.models import Project
from sdlc_manager.engines.evidence_engine import (
    EvidenceValidationError,
    validate_evidence_reference,
)
from sdlc_manager.infrastructure.policy_loader.loader import PolicyLoadError
from sdlc_manager.mcp.errors import tool_errors


def test_sdlc_error_keeps_value_error_compatibility() -> None:
    error = SdlcError(ErrorCode.PROJECT_NOT_FOUND, "Proyecto no encontrado")
    assert isinstance(error, ValueError)
    assert (error.code, error.message, error.retryable, str(error)) == (
        ErrorCode.PROJECT_NOT_FOUND,
        "Proyecto no encontrado",
        False,
        "Proyecto no encontrado",
    )


def test_existing_errors_extend_sdlc_error_with_stable_codes() -> None:
    assert ApplicationError("x").code == ErrorCode.INVALID_ARGUMENT
    assert PolicyLoadError("x").code == ErrorCode.POLICY_LOAD_ERROR
    assert isinstance(ApplicationError("x"), ValueError)
    for reference in ("", "/etc/passwd", "../secreto"):
        with pytest.raises(EvidenceValidationError) as raised:
            validate_evidence_reference(reference)
        assert raised.value.code == ErrorCode.INVALID_ARGUMENT


@pytest.mark.asyncio
async def test_tool_errors_lets_protocol_errors_through() -> None:
    @tool_errors
    async def protocol_failure() -> dict[str, object]:
        raise MCPError(-32602, "protocolo")

    with pytest.raises(MCPError):
        await protocol_failure()


def test_workflow_errors_have_codes(container, monkeypatch: pytest.MonkeyPatch) -> None:
    workflows = container.workflow_service
    with pytest.raises(SdlcError) as missing_project:
        workflows.get_for_project(uuid4())
    assert missing_project.value.code == ErrorCode.PROJECT_NOT_FOUND

    without_workflow = container.service.projects.save(Project(id=uuid4(), name="Sin workflow"))
    with pytest.raises(SdlcError) as no_workflow:
        workflows.get_for_project(without_workflow.id)
    assert no_workflow.value.code == ErrorCode.WORKFLOW_NOT_FOUND
    with pytest.raises(SdlcError) as no_source:
        workflows.customize(without_workflow.id, "n", "1", [])
    assert no_source.value.code == ErrorCode.WORKFLOW_NOT_FOUND

    # La clave foranea impide un workflow inexistente; se simula un repositorio sin datos.
    monkeypatch.setattr(workflows.workflows, "get", lambda _id: None)
    dangling = replace(without_workflow, workflow_id=uuid4())
    monkeypatch.setattr(workflows.projects, "get", lambda _id: dangling)
    for call in (
        lambda: workflows.get_for_project(dangling.id),
        lambda: workflows.customize(dangling.id, "n", "1", []),
        lambda: workflows.describe(uuid4()),
    ):
        with pytest.raises(SdlcError) as dangling_error:
            call()
        assert dangling_error.value.code == ErrorCode.WORKFLOW_NOT_FOUND
    monkeypatch.setattr(workflows.projects, "get", lambda _id: None)
    with pytest.raises(SdlcError) as unknown_project:
        workflows.customize(uuid4(), "n", "1", [])
    assert unknown_project.value.code == ErrorCode.PROJECT_NOT_FOUND


def test_workflow_customization_rejects_invalid_shapes_with_invalid_argument(container) -> None:
    project = container.service.create_project("Personalizado")
    stage = {"code": "s", "name": "S"}
    invalid_calls = (
        lambda: container.workflow_service.customize(
            project.id, "n", "1", [{**stage, "gates": ["no-objeto"]}]
        ),
        lambda: container.workflow_service.customize(project.id, "n", "1", [stage], ["no-objeto"]),
        lambda: container.workflow_service.customize(
            project.id, "n", "1", [stage], [{"valid_from": 123}]
        ),
        lambda: container.workflow_service.customize(
            project.id, "n", "1", [stage], [{"valid_from": "no-es-fecha"}]
        ),
    )
    for call in invalid_calls:
        with pytest.raises(SdlcError) as raised:
            call()
        assert raised.value.code == ErrorCode.INVALID_ARGUMENT


def test_evaluate_gate_errors_do_not_echo_the_rejected_gate(
    container, monkeypatch: pytest.MonkeyPatch
) -> None:
    service = container.service
    project = service.create_project("Gate inexistente")
    story = service.create_story(project.id, "HU", "Descripcion", ["WHEN ok"])
    with pytest.raises(ApplicationError) as unknown_gate:
        service.evaluate_gate(project.id, story.id, "gate-secreto", {})
    assert "gate-secreto" not in str(unknown_gate.value)
    assert unknown_gate.value.code == ErrorCode.INVALID_ARGUMENT

    without_workflow = service.projects.save(replace(project, workflow_id=None))
    with pytest.raises(ApplicationError) as no_workflow:
        service.evaluate_gate(without_workflow.id, story.id, "task_completion", {})
    assert no_workflow.value.code == ErrorCode.WORKFLOW_NOT_FOUND

    monkeypatch.setattr(service.workflows, "get", lambda _id: None)
    with pytest.raises(ApplicationError) as dangling_workflow:
        service.evaluate_gate(project.id, story.id, "task_completion", {})
    assert dangling_workflow.value.code == ErrorCode.WORKFLOW_NOT_FOUND


def test_policy_evaluation_error_has_stable_code() -> None:
    from sdlc_manager.engines.policy_engine import PolicyEngine, PolicyEvaluationError

    engine = PolicyEngine([])
    with pytest.raises(PolicyEvaluationError) as raised:
        engine.evaluate_conditions({"field": "value", "operator": "execute", "value": "x"}, {})
    error = raised.value
    assert isinstance(error, SdlcError)
    assert isinstance(error, ValueError)
    assert error.code == ErrorCode.POLICY_EVALUATION_ERROR
