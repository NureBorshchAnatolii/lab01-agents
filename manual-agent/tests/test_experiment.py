import json

from experiment.queries import QUERIES
from experiment.run_experiment import run_all, write_outputs


def fake_decide_factory():
    state = {"n": 0}

    def decide(goal, observations, step, max_steps):
        state["n"] += 1
        if step == 1:
            return {"action": "lookup_question_type", "arguments": {"name": "situational"}}
        return {"action": "finish", "arguments": {"answer": "ok"}}

    return decide


def test_queries_cover_types_a_to_e_and_both_actions():
    types = [q["type"][0] for q in QUERIES]
    assert types[:5] == ["A", "B", "C", "D", "E"]
    assert len(QUERIES) == 7
    assert all(q["reference"] for q in QUERIES)


def test_run_all_with_stubs_and_outputs(tmp_path):
    rows = run_all(["oneshot", "agent"], repeats=2, query_ids=[1],
                   decide=fake_decide_factory(), oneshot=lambda goal: "відповідь")
    assert len(rows) == 4
    oneshot_row = next(r for r in rows if r["system"] == "oneshot")
    agent_row = next(r for r in rows if r["system"] == "agent")
    assert oneshot_row["llm_calls"] == 1 and oneshot_row["actions"] == 0
    assert agent_row["llm_calls"] == 2 and agent_row["actions"] == 1
    assert agent_row["trajectory"] == ["lookup_question_type(situational)", "finish()"]

    raw, table = write_outputs(rows, tmp_path)
    assert json.loads(raw.read_text(encoding="utf-8"))[0]["id"] == 1
    text = table.read_text(encoding="utf-8")
    assert text.startswith("| № | Тип |") and "Власний агент" in text
