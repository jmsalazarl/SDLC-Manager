from __future__ import annotations

import logging
from pathlib import Path
from uuid import uuid4

import pytest

from sdlc_manager.domain.enums import KnowledgeScope, ReviewStatus, SdlcEventType
from sdlc_manager.domain.events import normalize_event_name
from sdlc_manager.domain.models import EngineeringPractice
from sdlc_manager.engines.policy_engine import PolicyEngine
from sdlc_manager.engines.practice_engine import PracticeEngine
from sdlc_manager.infrastructure.policy_loader.loader import PolicyLoader

ROOT = Path(__file__).parents[2]
CONTEXT = {"stage": "implementation", "changed_files": ["artifacts/sample.artifact"]}


def test_canonical_name_is_the_enum_value() -> None:
    assert normalize_event_name("file_changed") == SdlcEventType.FILE_CHANGED.value


def test_alias_is_normalized_and_logged(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING, logger="sdlc_manager.domain.events"):
        assert normalize_event_name("file_change") == "file_changed"
    assert "obsoleto" in caplog.text


def test_alias_warning_can_be_silenced(caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.WARNING):
        assert normalize_event_name("file_change", warn=False) == "file_changed"
    assert caplog.text == ""


@pytest.mark.parametrize(
    "name", ["file_chang", "file_changed_x", "FILE_CHANGE", "", "task_completed"]
)
def test_unknown_names_are_not_matched_partially(name: str) -> None:
    assert normalize_event_name(name) == name


@pytest.mark.parametrize("event", ["file_changed", "file_change"])
def test_rules_for_canonical_and_alias_are_identical(event: str) -> None:
    policies = PolicyLoader([ROOT / "knowledge" / "rules"]).load()
    rules = PolicyEngine(policies).applicable_rules({"event": event, **CONTEXT})
    assert [item.rule.id for item in rules] == ["DEMO-001"]


def test_unknown_event_returns_no_rules() -> None:
    policies = PolicyLoader([ROOT / "knowledge" / "rules"]).load()
    assert PolicyEngine(policies).applicable_rules({"event": "file_chang", **CONTEXT}) == []


def test_shipped_rules_use_the_canonical_name() -> None:
    policies = PolicyLoader([ROOT / "knowledge" / "rules"]).load()
    events = {item.trigger.get("event") for item in policies}
    assert "file_change" not in events
    assert "file_changed" in events


@pytest.mark.parametrize("trigger_event", ["file_changed", "file_change"])
def test_user_rule_with_deprecated_alias_still_applies(
    tmp_path: Path, trigger_event: str, caplog: pytest.LogCaptureFixture
) -> None:
    policy = tmp_path / "legacy.yaml"
    policy.write_text(
        "id: USER-001\nname: Regla propia\ndescription: Regla de usuario\n"
        'version: "1.0.0"\nseverity: LOW\n'
        f"trigger:\n  event: {trigger_event}\n"
        "target_gate: task_completion\naction: recommend\napproval_status: approved\n",
        encoding="utf-8",
    )
    with caplog.at_level(logging.WARNING):
        policies = PolicyLoader([policy]).load()
    assert policies[0].trigger["event"] == "file_changed"
    assert ("obsoleto" in caplog.text) is (trigger_event == "file_change")
    for event in ("file_changed", "file_change"):
        assert PolicyEngine(policies).applicable_rules({"event": event, "stage": "x"})


@pytest.mark.parametrize("trigger_event", ["file_changed", "file_change"])
@pytest.mark.parametrize("context_event", ["file_changed", "file_change"])
def test_practices_match_regardless_of_the_name_used(
    trigger_event: str, context_event: str
) -> None:
    practice = EngineeringPractice(
        id=uuid4(),
        title="Practica",
        context="ctx",
        triggers={"event": trigger_event},
        intervention_message="mensaje",
        severity="LOW",
        scope=KnowledgeScope.PERSONAL,
        source_experience_id=None,
        approval_status=ReviewStatus.APPROVED,
        owner_id="owner",
    )
    engine = PracticeEngine([practice])
    assert engine.applicable({"event": context_event, "actor_id": "owner"}) == [practice]
    assert engine.applicable({"event": "task_completed", "actor_id": "owner"}) == []


def test_with_canonical_event_copies_and_warns_once(caplog: pytest.LogCaptureFixture) -> None:
    from sdlc_manager.domain.events import with_canonical_event

    original = {"event": "file_change", "stage": "x"}
    with caplog.at_level(logging.WARNING):
        copied = with_canonical_event(original)
    assert copied == {"event": "file_changed", "stage": "x"}
    assert original["event"] == "file_change"
    assert caplog.text.count("obsoleto") == 1
    assert with_canonical_event({"stage": "x"}) == {"stage": "x"}
    assert with_canonical_event({"event": 5}) == {"event": 5}


@pytest.mark.parametrize(
    ("trigger_event", "context_event", "expected"),
    [
        ("file_change", "file_changed", True),
        ("file_changed", "file_change", True),
        ("file_change", "file_change", True),
        ("file_changed", "task_completed", False),
        ("file_chang", "file_changed", False),
        (["file_changed"], "file_changed", False),
    ],
)
def test_event_names_match_covers_triggers_outside_the_loader(
    trigger_event: object, context_event: object, expected: bool
) -> None:
    from sdlc_manager.domain.events import event_names_match

    assert event_names_match(trigger_event, context_event) is expected


def test_policy_built_outside_the_loader_with_alias_trigger_still_applies() -> None:
    from sdlc_manager.domain.enums import PolicyApprovalStatus
    from sdlc_manager.domain.models import PolicyRule

    rule = PolicyRule(
        id="DIRECT-001",
        name="Regla directa",
        description="Construida sin el cargador",
        version="1.0.0",
        severity="LOW",
        trigger={"event": "file_change"},
        scope={},
        conditions={},
        required_evidence=[],
        target_gate="task_completion",
        action="recommend",
        approval_status=PolicyApprovalStatus.APPROVED,
    )
    engine = PolicyEngine([rule])
    assert [item.rule.id for item in engine.applicable_rules({"event": "file_changed"})] == [
        "DIRECT-001"
    ]


@pytest.mark.parametrize("event_type", ["file_changed", "file_change"])
def test_process_event_schema_accepts_alias_and_returns_canonical(event_type: str) -> None:
    from sdlc_manager.application.event_schemas import SdlcEvent

    event = SdlcEvent.model_validate(
        {
            "event_id": str(uuid4()),
            "event_type": event_type,
            "source_client": "test",
            "project_id": str(uuid4()),
            "timestamp": "2026-11-15T00:00:00Z",
        }
    )
    assert event.event_type == SdlcEventType.FILE_CHANGED


def test_process_event_schema_still_rejects_unknown_event_type() -> None:
    from pydantic import ValidationError

    from sdlc_manager.application.event_schemas import SdlcEvent

    with pytest.raises(ValidationError, match="no esta soportado"):
        SdlcEvent.model_validate(
            {
                "event_id": str(uuid4()),
                "event_type": "file_chang",
                "source_client": "test",
                "timestamp": "2026-11-15T00:00:00Z",
            }
        )
