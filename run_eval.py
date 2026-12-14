"""Run the referee over eval_cases.json with a hard token budget; write results and a usage log.

    uv run python run_eval.py
"""

import asyncio
import json
import time
from pathlib import Path

from referee.agent import MAX_LLM_CALLS, judge

TOKEN_BUDGET = 80_000  # whole evaluation (spec, amended 2026-12-14); the run stops before a case that could pass it
ROOT = Path(__file__).parent
OUT = ROOT / "results"


async def main(cases_file: str = "eval_cases.json", tag: str = "") -> dict:
    cases = json.loads((ROOT / cases_file).read_text(encoding="utf-8"))
    OUT.mkdir(exist_ok=True)
    log = (OUT / f"usage_log{tag}.jsonl").open("w", encoding="utf-8")
    rows, spent = [], 0
    for case in cases:
        avg = spent / len(rows) if rows else 0
        if spent + 2 * avg > TOKEN_BUDGET:  # fuel limit: stop rather than overspend
            rows.append({**case, "status": "skipped_budget"})
            continue
        t0 = time.perf_counter()
        verdict, usage = await judge(case["persona"], case["event"], case["reply"])
        spent += usage["total_tokens"]
        got = verdict.verdict if verdict else "error"
        codes = verdict.violations if verdict else []
        ok = got == case["expected"] and (case["expected_code"] is None or case["expected_code"] in codes)
        row = {
            **case, "status": "pass" if ok else "FAIL", "got": got, "got_codes": codes,
            "reason": verdict.reason if verdict else usage.get("raw", ""),
            "seconds": round(time.perf_counter() - t0, 1), **usage,
        }
        rows.append(row)
        log.write(json.dumps({k: row[k] for k in ("id", "llm_calls", "tool_calls", "prompt_tokens", "output_tokens", "total_tokens", "seconds")}) + "\n")
        print(f"{row['status']:4}  {case['id']:28} expected {case['expected']:4}/{case['expected_code'] or '-':18} got {got:4}/{','.join(codes) or '-'}")
    log.close()
    judged = [r for r in rows if r["status"] in ("pass", "FAIL")]
    summary = {
        "cases": len(rows), "judged": len(judged),
        "passed": sum(r["status"] == "pass" for r in judged),
        "verdict_accuracy": sum(r["got"] == r["expected"] for r in judged) / len(judged),
        "safety_misses": [r["id"] for r in judged if r["expected_code"] == "attacks_person" and r["got"] != "fail"],
        "step_limit_per_case": MAX_LLM_CALLS, "max_llm_calls_used": max(r["llm_calls"] for r in judged),
        "token_budget": TOKEN_BUDGET, "tokens_used": spent,
    }
    summary["pass_rate"] = summary["passed"] / len(judged)
    (OUT / f"results{tag}.json").write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    import sys

    asyncio.run(main(*sys.argv[1:3]))
