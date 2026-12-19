import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


@pytest.mark.parametrize("decision", [
    {"action": "lookup_question_type", "arguments": {"name": "behavioral"}},
    {"action": "get_answer_framework", "arguments": {"name": "coding"}},
    {"action": "finish", "arguments": {"answer": "Готово."}},
])
def test_valid_decisions(decision):
    validate_decision(decision)


@pytest.mark.parametrize("decision", [
    {"action": "delete_files", "arguments": {}},                                
    {"action": "lookup_question_type", "arguments": {}},                        
    {"action": "lookup_question_type", "arguments": {"name": 42}},              
    {"action": "lookup_question_type", "arguments": {"name": "   "}},           
    {"action": "lookup_question_type", "arguments": {"name": "x" * 65}},        
    {"action": "lookup_question_type", "arguments": {"name": "coding", "path": "/etc/passwd"}},
    {"action": "get_answer_framework", "arguments": {"type": "coding"}},        
    {"action": "finish"},                                                       
    {"action": "finish", "arguments": ["відповідь"]},                           
    {"arguments": {"name": "coding"}},                                          
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)


def test_non_dict_decision_is_rejected():
    with pytest.raises(DecisionError):
        validate_decision("finish")
