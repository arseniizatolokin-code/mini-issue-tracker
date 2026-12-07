"""LR4 evaluator: rule-based classifier + card retrieval on the 20 control issues (no network).

Usage: .venv\\Scripts\\python.exe scripts\\evaluate_triage.py --run-id rules-v1
Writes reports/lr4/run-<run_id>.jsonl (one row per issue) and reports/lr4/metrics-<run_id>.json.
The classifier receives only title and description; expected labels are used only here.
"""
import argparse
import json
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.triage import CATEGORY_ORDER, PROMPT_VERSION, TriageService  # noqa: E402

CARD_OF = {"account": "C-ACCOUNT", "backend": "C-BACKEND", "frontend": "C-FRONTEND", "other": "C-OTHER"}


def macro_f1(rows: list[dict]) -> float:
    """F1 = 2TP / (2TP + FP + FN) per category; a category with zero denominator gets F1 = 0."""
    scores = []
    for cat in CATEGORY_ORDER:
        tp = sum(r["category"] == cat and r["expected_category"] == cat for r in rows)
        fp = sum(r["category"] == cat and r["expected_category"] != cat for r in rows)
        fn = sum(r["category"] != cat and r["expected_category"] == cat for r in rows)
        scores.append(2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else 0.0)
    return sum(scores) / len(scores)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-id", required=True)
    ap.add_argument("--data", default=str(ROOT / "data" / "triage-test.jsonl"))
    args = ap.parse_args()

    service = TriageService(None, "disabled", "basic")
    records = [json.loads(line) for line in Path(args.data).read_text(encoding="utf-8").splitlines() if line.strip()]
    rows = []
    for rec in records:
        run = service.triage({"id": rec["id"], "title": rec["title"], "description": rec["description"]})
        rows.append({
            "id": rec["id"], "run_id": args.run_id, "mode": "provider=disabled, algorithm=basic",
            "model": "N/A (rules)", "prompt_version": PROMPT_VERSION, "source": run.source,
            "expected_category": rec["expected_category"], "expected_priority": rec["expected_priority"],
            "category": run.suggestion.category, "priority": run.suggestion.priority,
            "summary": run.suggestion.summary, "raw_valid": "N/A", "fallback_used": run.fallback_used,
            "error_code": run.error_code, "provider_calls": run.provider_calls, "latency_ms": run.latency_ms,
            "selected_card_ids": run.selected_card_ids, "retrieved_card_ids": run.retrieved_card_ids,
        })

    n = len(rows)
    cat_ok = sum(r["category"] == r["expected_category"] for r in rows)
    pri_ok = sum(r["priority"] == r["expected_priority"] for r in rows)
    both_ok = sum(r["category"] == r["expected_category"] and r["priority"] == r["expected_priority"] for r in rows)
    hit2 = sum(CARD_OF[r["expected_category"]] in r["selected_card_ids"] for r in rows)
    lat = [r["latency_ms"] for r in rows]
    calls = sum(r["provider_calls"] for r in rows)
    metrics = {
        "run_id": args.run_id, "n": n,
        "category_accuracy": f"{cat_ok}/{n} = {cat_ok / n:.2f}",
        "priority_accuracy": f"{pri_ok}/{n} = {pri_ok / n:.2f}",
        "both_accuracy": f"{both_ok}/{n} = {both_ok / n:.2f}",
        "hit_at_2": f"{hit2}/{n} = {hit2 / n:.2f}",
        "macro_f1_category": round(macro_f1(rows), 3),
        "schema_valid_share": "N/A (0 provider calls)",
        "fallback_share": f"{sum(r['fallback_used'] for r in rows)}/{n} (error_code=disabled: rules by configuration)",
        "latency_ms": {"median": statistics.median(lat), "max": max(lat), "count": len(lat)},
        "provider_calls": calls,
        "errors": [f"{r['id']}: {r['category']}/{r['priority']} vs {r['expected_category']}/{r['expected_priority']}"
                   for r in rows if (r["category"], r["priority"]) != (r["expected_category"], r["expected_priority"])],
    }
    out = ROOT / "reports" / "lr4"
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"run-{args.run_id}.jsonl", "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    (out / f"metrics-{args.run_id}.json").write_text(json.dumps(metrics, ensure_ascii=False, indent=2) + "\n",
                                                    encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
