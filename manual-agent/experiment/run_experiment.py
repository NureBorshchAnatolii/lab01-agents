import argparse
import contextlib
import io
import json
import sys
import time
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from agent.loop import run_agent
from experiment.queries import QUERIES

SYSTEM_NAMES = {"oneshot": "One-shot", "agent": "Власний агент"}


def run_all(
    systems: list[str],
    repeats: int = 1,
    query_ids: list[int] | None = None,
    decide: Callable | None = None,
    oneshot: Callable[[str], str] | None = None,
    pause: float = 0.0,
) -> list[dict]:
    if oneshot is None:
        from baseline import one_shot_answer as oneshot
    rows: list[dict] = []
    for query in QUERIES:
        if query_ids and query["id"] not in query_ids:
            continue
        for system in systems:
            for attempt in range(1, repeats + 1):
                started = time.perf_counter()
                row = {"id": query["id"], "type": query["type"], "system": system,
                       "attempt": attempt, "query": query["text"]}
                if system == "oneshot":
                    row.update(answer=oneshot(query["text"]), llm_calls=1, actions=0,
                               stop_reason="one-shot", steps=1, trajectory=[])
                else:
                    kwargs = {"decide": decide} if decide else {}
                    with contextlib.redirect_stdout(io.StringIO()):  # без шуму кроків
                        state = run_agent(query["text"], **kwargs)
                    row.update(answer=state.final_answer, llm_calls=state.llm_calls,
                               actions=state.actions, stop_reason=state.stop_reason,
                               steps=state.step, trace=state.trace,
                               trajectory=[f"{r['action']}({(r['arguments'] or {}).get('name', '')})"
                                           for r in state.trace])
                row["seconds"] = round(time.perf_counter() - started, 2)
                rows.append(row)
                print(f"#{query['id']} {query['type']:<18} {system:<8} try {attempt}: "
                      f"{row['llm_calls']} LLM, {row['actions']} actions, {row['seconds']} s, {row['stop_reason']}")
                if pause:
                    time.sleep(pause)
    return rows


def write_outputs(rows: list[dict], out_dir: Path) -> tuple[Path, Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d_%H%M%S")
    raw = out_dir / f"raw_{stamp}.json"
    raw.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "| № | Тип | Система | Спроба | Правильність (0-2) | Обґрунт. | Галюц. | Виклики LLM | Дії | Час, с | Траєкторія |",
        "|---|-----|---------|--------|--------------------|----------|--------|-------------|-----|--------|------------|",
    ]
    for r in rows:
        lines.append(
            f"| {r['id']} | {r['type']} | {SYSTEM_NAMES.get(r['system'], r['system'])} | {r['attempt']} "
            f"|  |  |  | {r['llm_calls']} | {r['actions']} | {r['seconds']} | {' → '.join(r['trajectory']) or '-'} |")
    table = out_dir / f"table_{stamp}.md"
    table.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return raw, table


def main() -> None:
    parser = argparse.ArgumentParser(description="Експеримент ЛР 1: one-shot проти власного агента")
    parser.add_argument("--systems", nargs="+", choices=list(SYSTEM_NAMES), default=list(SYSTEM_NAMES))
    parser.add_argument("--repeats", type=int, default=1, help="кількість повторів кожного запиту")
    parser.add_argument("--queries", nargs="+", type=int, help="номери запитів (за замовчуванням усі)")
    parser.add_argument("--pause", type=float, default=5.0, help="пауза між запусками, с (ліміти безкоштовного рівня)")
    args = parser.parse_args()

    rows = run_all(args.systems, args.repeats, args.queries, pause=args.pause)
    raw, table = write_outputs(rows, Path(__file__).parent / "results")
    print(f"\nraw data: {raw}\ntable skeleton: {table}")


if __name__ == "__main__":
    main()
