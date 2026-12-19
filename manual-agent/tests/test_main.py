import json

from agent.state import AgentState
from main import save_trace


def test_save_trace_writes_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    state = AgentState(goal="Мета", step=2, llm_calls=2, actions=1, stop_reason="finish",
                       final_answer="Відповідь", trace=[{"step": 1, "action": "finish"}])
    path = save_trace(state, {"max_steps": 8})
    data = json.loads(path.read_text(encoding="utf-8"))
    assert data["goal"] == "Мета"
    assert data["actions"] == 1
    assert data["limits"] == {"max_steps": 8}
    assert data["trace"][0]["action"] == "finish"
