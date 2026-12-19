import argparse
import json
import time
from pathlib import Path

from agent.loop import MAX_ACTIONS, MAX_LLM_CALLS, MAX_STEPS, run_agent
from baseline import one_shot_answer


def save_trace(state, limits: dict | None = None) -> Path:
    Path("traces").mkdir(exist_ok=True)
    path = Path("traces") / f"trace_{time.strftime('%Y%m%d_%H%M%S')}.json"
    payload = {
        "goal": state.goal,
        "stop_reason": state.stop_reason,
        "steps": state.step,
        "llm_calls": state.llm_calls,
        "actions": state.actions,
        "limits": limits,
        "final_answer": state.final_answer,
        "trace": state.trace,
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> None:
    parser = argparse.ArgumentParser(description="Агент Menterview: типи питань співбесіди (ЛР 1)")
    parser.add_argument("goal", help="мета агента в лапках")
    parser.add_argument("--mode", choices=["agent", "oneshot"], default="agent")
    parser.add_argument("--max-steps", type=int, default=MAX_STEPS,
                        help=f"ліміт кроків циклу (за замовчуванням {MAX_STEPS})")
    parser.add_argument("--max-actions", type=int, default=MAX_ACTIONS,
                        help=f"ліміт дій над середовищем (за замовчуванням {MAX_ACTIONS})")
    parser.add_argument("--max-llm-calls", type=int, default=MAX_LLM_CALLS,
                        help=f"ліміт викликів моделі (за замовчуванням {MAX_LLM_CALLS})")
    args = parser.parse_args()

    started = time.perf_counter()
    if args.mode == "oneshot":
        print(one_shot_answer(args.goal))
        print(f"\n[one-shot] LLM calls: 1, time: {time.perf_counter() - started:.2f} s")
        return

    limits = {"max_steps": args.max_steps, "max_actions": args.max_actions,
              "max_llm_calls": args.max_llm_calls}
    state = run_agent(args.goal, **limits)
    print("\nFINAL ANSWER:\n" + (state.final_answer or ""))
    print(f"\n[agent] steps: {state.step}, LLM calls: {state.llm_calls}, "
          f"actions: {state.actions}, stop: {state.stop_reason}, "
          f"time: {time.perf_counter() - started:.2f} s")
    print(f"trace saved: {save_trace(state, limits)}")


if __name__ == "__main__":
    main()
