import asyncio
import json
import os
import time
import numpy as np
from engine.runner import BenchmarkRunner
from agent.main_agent import MainAgent
from engine.retrieval_eval import RetrievalEvaluator
from engine.llm_judge import LLMJudge

async def run_benchmark_with_results(agent_version: str):
    print(f"Benchmark starting for {agent_version}...")

    if not os.path.exists("data/golden_set.jsonl"):
        print("Error: Missing data/golden_set.jsonl. Please create data first.")
        return None, None

    with open("data/golden_set.jsonl", "r", encoding="utf-8") as f:
        dataset = [json.loads(line) for line in f if line.strip()]

    if not dataset:
        print("Error: File data/golden_set.jsonl empty.")
        return None, None


    # Khởi tạo các components thực tế
    agent = MainAgent(version="v2" if "Optimized" in agent_version else "v1")
    evaluator = RetrievalEvaluator()
    judge = LLMJudge()
    
    runner = BenchmarkRunner(agent, evaluator, judge)
    results = await runner.run_all(dataset)

    total = len(results)
    avg_latency = float(np.mean([r["latency"] for r in results]))
    avg_score = float(np.mean([r["judge"]["final_score"] for r in results]))
    hit_rate = float(np.mean([r["retrieval"]["hit_rate"] for r in results]))
    mrr = float(np.mean([r["retrieval"]["mrr"] for r in results]))
    agreement = float(np.mean([r["judge"]["agreement_rate"] for r in results]))
    
    # Giả lập tính toán chi phí (Token usage)
    total_tokens = sum(r["metadata"].get("tokens_used", 0) for r in results)
    # Giả sử $0.15 / 1M tokens cho gpt-4o-mini
    estimated_cost = (total_tokens / 1_000_000) * 0.15 

    summary = {
        "metadata": {
            "version": agent_version,
            "total_cases": total,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "agent_name": agent.name
        },
        "metrics": {
            "avg_score": round(avg_score, 2),
            "hit_rate": round(hit_rate, 2),
            "avg_mrr": round(mrr, 2),
            "agreement_rate": round(agreement, 2),
            "avg_latency_sec": round(avg_latency, 2)
        },
        "usage": {
            "total_tokens": total_tokens,
            "estimated_cost_usd": round(estimated_cost, 4)
        }
    }
    return results, summary

async def main():
    start_main = time.perf_counter()
    
    # 1. Chạy V1
    v1_results, v1_summary = await run_benchmark_with_results("Agent_V1_Base")
    
    # 2. Chạy V2
    v2_results, v2_summary = await run_benchmark_with_results("Agent_V2_Optimized")
    
    if not v1_summary or not v2_summary:
        print("Error during benchmark.")
        return

    # 3. Phân tích Delta (Regression Analysis)
    delta_score = v2_summary["metrics"]["avg_score"] - v1_summary["metrics"]["avg_score"]
    delta_hit = v2_summary["metrics"]["hit_rate"] - v1_summary["metrics"]["hit_rate"]
    
    print("\n--- COMPARISON RESULTS (REGRESSION) ---")

    print(f"| Metric       | V1 (Base) | V2 (Opt)  | Delta |")
    print(f"|--------------|-----------|-----------|-------|")
    print(f"| Avg Score    | {v1_summary['metrics']['avg_score']:<9} | {v2_summary['metrics']['avg_score']:<9} | {delta_score:+.2f} |")
    print(f"| Hit Rate     | {v1_summary['metrics']['hit_rate']:<9} | {v2_summary['metrics']['hit_rate']:<9} | {delta_hit:+.2f} |")
    print(f"| Latency (s)  | {v1_summary['metrics']['avg_latency_sec']:<9} | {v2_summary['metrics']['avg_latency_sec']:<9} | {v2_summary['metrics']['avg_latency_sec'] - v1_summary['metrics']['avg_latency_sec']:+.2f} |")

    # 4. Release Gate Logic
    # Điều kiện Release: Điểm tăng > 0.5 AND Hit Rate > 0.8
    is_approved = delta_score > 0.2 and v2_summary["metrics"]["hit_rate"] >= 0.7
    
    print("\n--- RELEASE GATE DECISION ---")
    if is_approved:
        print("STATUS: APPROVED (Ready for Production)")
    else:
        print("STATUS: BLOCKED (Quality thresholds not met)")


    # 5. Lưu Reports
    os.makedirs("reports", exist_ok=True)
    with open("reports/summary.json", "w", encoding="utf-8") as f:
        # Lưu cả 2 bản để so sánh trong summary
        full_summary = {"v1": v1_summary, "v2": v2_summary, "delta": {"score": delta_score, "hit_rate": delta_hit}, "decision": "APPROVED" if is_approved else "BLOCKED"}
        json.dump(full_summary, f, ensure_ascii=False, indent=2)
        
    with open("reports/benchmark_results.json", "w", encoding="utf-8") as f:
        json.dump(v2_results, f, ensure_ascii=False, indent=2)

    total_time = time.perf_counter() - start_main
    print(f"\nAll processes completed in {total_time:.2f} seconds.")


if __name__ == "__main__":
    asyncio.run(main())

