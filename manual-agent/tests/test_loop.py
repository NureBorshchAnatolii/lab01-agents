from agent.loop import run_agent


def scripted(decisions):
    queue = iter(decisions)

    def decide(goal, observations, step, max_steps):
        return next(queue)

    return decide


def lookup(name):
    return {"action": "lookup_question_type", "arguments": {"name": name},
            "decision_summary": f"Потрібні дані про {name}."}


def framework(name):
    return {"action": "get_answer_framework", "arguments": {"name": name},
            "decision_summary": f"Потрібен каркас відповіді для {name}."}


def finish(answer="Готово."):
    return {"action": "finish", "arguments": {"answer": answer},
            "decision_summary": "Даних достатньо."}


def test_lookup_then_finish():
    state = run_agent("Що таке поведінкове питання?",
                      decide=scripted([lookup("behavioral"), finish("Це питання про минулий досвід.")]))
    assert state.stop_reason == "finish"
    assert state.llm_calls == 2
    assert state.actions == 1
    assert state.observations[0].startswith("behavioral:")
    assert state.final_answer == "Це питання про минулий досвід."


def test_both_actions_in_one_run():
    state = run_agent("Що перевіряє system design і як відповідати?",
                      decide=scripted([lookup("system-design"), framework("system-design"), finish()]))
    assert state.stop_reason == "finish"
    assert state.actions == 2
    assert state.observations[0].startswith("system-design:")
    assert state.observations[1].startswith("system-design framework:")


def test_state_after_second_step():
    seen = []

    def decide(goal, observations, step, max_steps):
        seen.append((step, list(observations)))
        return [lookup("behavioral"), lookup("situational"), finish()][step - 1]

    run_agent("Порівняй behavioral і situational", decide=decide)
    assert seen[1][0] == 2
    assert len(seen[1][1]) == 1 and seen[1][1][0].startswith("behavioral:")
    assert len(seen[2][1]) == 2


def test_not_found_is_an_observation_not_an_exception():
    state = run_agent("Опиши brainteaser",
                      decide=scripted([lookup("brainteaser"), finish("Перевірених даних немає.")]))
    assert state.observations[0].startswith("NOT_FOUND")
    assert state.stop_reason == "finish"


def test_stops_at_max_steps():
    def endless(goal, observations, step, max_steps):
        return lookup("behavioral")

    state = run_agent("Зациклитися", decide=endless, max_steps=3, max_actions=99)
    assert state.stop_reason == "max_steps"
    assert state.step == 3
    assert state.llm_calls == 3


def test_stops_at_max_llm_calls():
    def endless(goal, observations, step, max_steps):
        return {"action": "rm_rf", "arguments": {}}          
    
    state = run_agent("Зациклитися", decide=endless, max_steps=10, max_llm_calls=3)
    assert state.stop_reason == "max_llm_calls"
    assert state.llm_calls == 3
    assert state.actions == 0                                


def test_stops_at_max_actions():
    def endless(goal, observations, step, max_steps):
        return lookup("coding")

    state = run_agent("Зациклитися", decide=endless, max_steps=10, max_actions=2, max_llm_calls=10)
    assert state.stop_reason == "max_actions"
    assert state.actions == 2                               
    assert state.trace[-1]["action"] == "blocked"


def test_invalid_action_becomes_observation():
    state = run_agent("Тест", decide=scripted([{"action": "rm_rf", "arguments": {}}, finish("ok")]))
    assert state.observations[0].startswith("ERROR: unknown action")
    assert state.trace[0]["action"] == "rejected"
    assert state.stop_reason == "finish"


def test_invalid_argument_becomes_observation():
    bad = {"action": "lookup_question_type", "arguments": {"name": 42}}
    state = run_agent("Тест", decide=scripted([bad, lookup("coding"), finish()]))
    assert state.observations[0].startswith("ERROR: argument 'name'")
    assert state.actions == 1


def test_critical_error_stops_agent_and_keeps_trace():
    def broken(goal, observations, step, max_steps):
        raise RuntimeError("429 RESOURCE_EXHAUSTED")

    state = run_agent("Тест", decide=broken)
    assert state.stop_reason == "critical_error"
    assert state.step == 1
    assert state.trace[0]["action"] == "critical_error"
    assert "RuntimeError" in state.final_answer
