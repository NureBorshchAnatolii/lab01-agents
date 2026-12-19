import re

from app.agent import INSTRUCTION, app, root_agent
from app.environment import get_answer_framework, lookup_question_type


def test_instruction_has_required_sections() -> None:
    for section in (
        "ROLE:",
        "PURPOSE:",
        "LANGUAGE:",
        "BEHAVIOR RULES:",
        "LIMITATIONS:",
    ):
        assert section in INSTRUCTION


def test_instruction_has_at_least_five_rules() -> None:
    rules_block = INSTRUCTION.split("BEHAVIOR RULES:")[1].split("LIMITATIONS:")[0]
    rules = re.findall(r"^\d+\.", rules_block, flags=re.MULTILINE)
    assert len(rules) >= 5


def test_instruction_is_not_the_default_one() -> None:
    assert "helpful AI assistant" not in INSTRUCTION


def test_both_tools_are_registered() -> None:
    assert lookup_question_type in root_agent.tools
    assert get_answer_framework in root_agent.tools


def test_tool_docstrings_describe_when_to_use_them() -> None:
    for tool in (lookup_question_type, get_answer_framework):
        assert tool.__doc__ and "Use it when" in tool.__doc__


def test_agent_name_matches_manifest_and_app_name_matches_directory() -> None:
    assert root_agent.name == "adk_agent"
    assert app.name == "app"
