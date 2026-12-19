from agent.errors import DecisionError
from agent.loop import run_agent

GOAL = "Розкажи про поведінкове питання на співбесіді."
LOOKUP = {"action": "lookup_question_type", "arguments": {"name": "behavioral"},
          "decision_summary": "Потрібні перевірені дані."}
FINISH = {"action": "finish", "arguments": {"answer": "Поведінкове питання - про реальний минулий досвід."},
          "decision_summary": "Даних достатньо."}


def scripted(items):
    queue = iter(items)

    def decide(goal, observations, step, max_steps):
        item = next(queue)
        if isinstance(item, Exception):
            raise item
        return item

    return decide


def banner(title: str) -> None:
    print(f"\n{'=' * 70}\n{title}\n{'=' * 70}")


banner("Відмова 1: вигадана дія (модель просить rm_rf) -> ERROR як спостереження -> відновлення")
run_agent(GOAL, decide=scripted([{"action": "rm_rf", "arguments": {"path": "/"}}, LOOKUP, FINISH]))

banner("Відмова 2: хибний тип аргументу (name = 42) -> ERROR -> відновлення")
run_agent(GOAL, decide=scripted([{"action": "lookup_question_type", "arguments": {"name": 42}}, LOOKUP, FINISH]))

banner("Відмова 3: невалідний JSON від моделі -> ERROR -> відновлення")
run_agent(GOAL, decide=scripted([DecisionError("invalid JSON from model: Expecting value"), LOOKUP, FINISH]))

banner("Відмова 4: модель ніколи не обирає finish -> зупинка за MAX_STEPS")
state = run_agent(GOAL, decide=lambda *a: LOOKUP, max_steps=4, max_actions=99)
print(f"\nstop_reason={state.stop_reason}, steps={state.step}, llm_calls={state.llm_calls}")
