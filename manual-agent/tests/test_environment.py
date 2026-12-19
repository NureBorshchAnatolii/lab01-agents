import re

import pytest

from agent.environment import (
    ALIASES,
    ANSWER_FRAMEWORKS,
    NOT_FOUND,
    QUESTION_TYPES,
    get_answer_framework,
    list_question_types,
    lookup_question_type,
    normalize_name,
)


def test_existing_type():
    assert lookup_question_type("behavioral").startswith("behavioral:")


def test_name_is_normalized():
    assert lookup_question_type("  System Design ").startswith("system-design:")
    assert lookup_question_type("SYSTEM_DESIGN").startswith("system-design:")


def test_alias_is_resolved():
    assert normalize_name("Behavioural") == "behavioral"
    assert lookup_question_type("live coding").startswith("coding:")


def test_unknown_type():
    result = lookup_question_type("brainteaser")
    assert result.startswith(NOT_FOUND)
    assert "brainteaser" in result


def test_framework_for_type_that_has_one():
    assert "STAR" in get_answer_framework("behavioral")
    assert get_answer_framework("coding").startswith("coding framework:")


def test_framework_missing_for_known_type_is_not_found():
    assert "situational" in QUESTION_TYPES
    assert get_answer_framework("situational").startswith(NOT_FOUND)


def test_framework_for_unknown_type_is_not_found():
    assert get_answer_framework("brainteaser").startswith(NOT_FOUND)


def test_environment_data_quality():
    """Вимоги завдання: 5-10 об'єктів, id малими латинськими, опис 1-3 речення."""
    assert 5 <= len(QUESTION_TYPES) <= 10
    for key, text in QUESTION_TYPES.items():
        assert re.fullmatch(r"[a-z]+(-[a-z]+)*", key), key
        assert 1 <= len(re.findall(r"[.!?](?:\s|$)", text)) <= 3, key
    assert set(ANSWER_FRAMEWORKS) <= set(QUESTION_TYPES)
    assert set(ALIASES.values()) <= set(QUESTION_TYPES)


def test_list_question_types():
    assert list_question_types() == "behavioral, coding, knowledge, situational, system-design"
