import time
from collections.abc import Callable

from .environment import get_answer_framework, lookup_question_type
from .errors import DecisionError
from .reasoning import get_decision
from .state import AgentState
from .validator import validate_decision

MAX_STEPS = 8
MAX_ACTIONS = 6
MAX_LLM_CALLS = 8


DecideFn = Callable[[str, list[str], int, int], dict]


def execute_action(decision: dict, state: AgentState) -> str | None:
    action = decision["action"]
    args = decision["arguments"]
    if action == "lookup_question_type":
        state.actions += 1
        return lookup_question_type(args["name"])
    if action == "get_answer_framework":
        state.actions += 1
        return get_answer_framework(args["name"])
    if action == "finish":
        state.final_answer = args["answer"]
        state.finished = True
        state.stop_reason = "finish"
        return None
    raise DecisionError(f"no handler for action {action!r}")


def print_step(record: dict) -> None:
    print(f"\nSTEP {record['step']}")
    print(f"  ACTION:      {record['action']} {record['arguments'] or ''}")
    if record.get("decision_summary"):
        print(f"  DECISION:    {record['decision_summary']}")
    if record["observation"] is not None:
        print(f"  OBSERVATION: {record['observation']}")


def _stop(state: AgentState, reason: str, message: str) -> None:
    state.finished = True
    state.stop_reason = reason
    state.final_answer = message


def run_agent(
    goal: str,
    decide: DecideFn = get_decision,
    max_steps: int = MAX_STEPS,
    max_actions: int = MAX_ACTIONS,
    max_llm_calls: int = MAX_LLM_CALLS,
) -> AgentState:
    state = AgentState(goal=goal)

    while not state.finished:
        if state.step >= max_steps:
            _stop(state, "max_steps",
                  f"Агент зупинився: вичерпано ліміт кроків ({max_steps}) "
                  "без фінальної відповіді.")
            break
        if state.llm_calls >= max_llm_calls:
            _stop(state, "max_llm_calls",
                  f"Агент зупинився: вичерпано ліміт викликів моделі ({max_llm_calls}) "
                  "без фінальної відповіді.")
            break

        state.step += 1
        record: dict = {"step": state.step}
        decision: dict | None = None
        started = time.perf_counter()
        try:
            state.llm_calls += 1
            decision = decide(state.goal, state.observations, state.step, max_steps)
            validate_decision(decision)
            if decision["action"] != "finish" and state.actions >= max_actions:
                _stop(state, "max_actions",
                      f"Агент зупинився: вичерпано ліміт дій над середовищем ({max_actions}) "
                      "без фінальної відповіді.")
                record.update(action="blocked", arguments=decision["arguments"],
                              decision_summary=decision.get("decision_summary", ""))
                observation = None
            else:
                observation = execute_action(decision, state)   # ACT
                record.update(action=decision["action"],
                              arguments=decision["arguments"],
                              decision_summary=decision.get("decision_summary", ""))
        except DecisionError as exc:
            observation = f"ERROR: {exc}"
            record.update(action="rejected", arguments=None,
                          decision_summary="", rejected=decision)
        except Exception as exc:
            observation = f"CRITICAL: {type(exc).__name__}: {exc}"
            record.update(action="critical_error", arguments=None, decision_summary="")
            _stop(state, "critical_error",
                  "Агент зупинився через критичну помилку виклику моделі "
                  f"({type(exc).__name__}). Перевірте ключ, мережу і квоту API.")

        record["observation"] = observation
        record["seconds"] = round(time.perf_counter() - started, 2)
        state.trace.append(record)
        if observation is not None:
            state.observations.append(observation)
        print_step(record)

    return state
