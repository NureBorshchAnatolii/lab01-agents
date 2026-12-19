"""Тести детермінованих частин компонента рішень (без звернень до API)."""

import pytest

from agent.errors import DecisionError
from agent.reasoning import build_observation, parse_decision


def test_observation_contains_goal_step_and_verified_facts():
    text = build_observation("Що таке STAR?", ["behavioral: ..."], step=2, max_steps=8)
    assert "GOAL:\nЩо таке STAR?" in text
    assert "CURRENT STEP: 2 of 8" in text
    assert "VERIFIED OBSERVATIONS:\n- behavioral: ..." in text
    assert "get_answer_framework" in text


def test_observation_without_facts():
    assert "None yet." in build_observation("Мета", [], step=1, max_steps=8)


def test_parse_valid_json():
    assert parse_decision('{"action": "finish"}') == {"action": "finish"}


@pytest.mark.parametrize("text", ["не JSON", None, "", '["список"]', "42"])
def test_parse_invalid_json_raises(text):
    with pytest.raises(DecisionError):
        parse_decision(text)
