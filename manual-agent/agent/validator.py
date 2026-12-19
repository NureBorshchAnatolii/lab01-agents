from .errors import DecisionError

ALLOWED_ACTIONS: dict[str, set[str]] = {
    "lookup_question_type": {"name"},
    "get_answer_framework": {"name"},
    "finish": {"answer"},
}

MAX_NAME_LENGTH = 64


def validate_decision(decision: dict) -> None:
    if not isinstance(decision, dict):
        raise DecisionError("decision must be a JSON object")

    action = decision.get("action")
    if action not in ALLOWED_ACTIONS:
        raise DecisionError(f"unknown action: {action!r}")

    arguments = decision.get("arguments")
    if not isinstance(arguments, dict):
        raise DecisionError("arguments must be a JSON object")

    required = ALLOWED_ACTIONS[action]
    missing = required - arguments.keys()
    if missing:
        raise DecisionError(f"missing arguments for {action}: {sorted(missing)}")

    unexpected = arguments.keys() - required
    if unexpected:
        raise DecisionError(f"unexpected arguments for {action}: {sorted(unexpected)}")

    for key in required:
        value = arguments[key]
        if not isinstance(value, str) or not value.strip():
            raise DecisionError(f"argument {key!r} must be a non-empty string")

    if action != "finish" and len(arguments["name"]) > MAX_NAME_LENGTH:
        raise DecisionError(f"argument 'name' is longer than {MAX_NAME_LENGTH} characters")
