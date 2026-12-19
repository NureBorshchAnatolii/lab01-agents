from pathlib import Path

from app.environment import (
    NOT_FOUND,
    get_answer_framework,
    lookup_question_type,
)

MANUAL_ENV = (
    Path(__file__).resolve().parents[3] / "manual-agent" / "agent" / "environment.py"
)


def test_existing_type() -> None:
    assert lookup_question_type("behavioral").startswith("behavioral:")


def test_name_is_normalized() -> None:
    assert lookup_question_type(" System Design ").startswith("system-design:")


def test_unknown_type_returns_marker_not_exception() -> None:
    assert lookup_question_type("brainteaser").startswith(NOT_FOUND)


def test_framework_present_and_absent() -> None:
    assert "STAR" in get_answer_framework("behavioral")
    assert get_answer_framework("situational").startswith(NOT_FOUND)


def test_environment_copy_matches_manual_agent() -> None:
    if not MANUAL_ENV.exists():
        return
    adk_env = Path(__file__).resolve().parents[2] / "app" / "environment.py"
    assert adk_env.read_text(encoding="utf-8") == MANUAL_ENV.read_text(encoding="utf-8")
