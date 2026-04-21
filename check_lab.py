import json
import os

def validate_lab():
    print("[CHECK] Checking submission format...")



    required_files = [
        "reports/summary.json",
        "reports/benchmark_results.json",
        "analysis/failure_analysis.md"
    ]

    # 1. Kiểm tra sự tồn tại của tất cả file
    missing = []
    for f in required_files:
        if os.path.exists(f):
            print(f"[OK] Found: {f}")
        else:
            print(f"[MISSING] Missing file: {f}")

            missing.append(f)


    if missing:
        print(f"\n[FAIL] Missing {len(missing)} files. Please add them before submitting.")
        return



    # 2. Kiểm tra nội dung summary.json
    try:
        with open("reports/summary.json", "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[ERROR] reports/summary.json is not a valid JSON: {e}")
        return


    # Hỗ trợ cả định dạng phẳng và định dạng V1/V2
    if "v2" in data:
        summary_to_check = data["v2"]
    elif "metrics" in data:
        summary_to_check = data
    else:
        print("[ERROR] summary.json is missing 'metrics' or 'v2' field.")
        return


    metrics = summary_to_check.get("metrics", {})
    metadata = summary_to_check.get("metadata", {})

    print(f"\n--- Quick Statistics ---")
    total = metadata.get('total_cases', metadata.get('total', 'N/A'))
    print(f"Total cases: {total}")
    print(f"Average Score (V2): {metrics.get('avg_score', 0):.2f}")


    # EXPERT CHECKS
    has_retrieval = "hit_rate" in metrics
    if has_retrieval:
        v = metrics['hit_rate']
        print(f"[OK] Retrieval Metrics found (Hit Rate: {v*100:.1f}%)")
    else:
        print(f"[WARNING] Missing Retrieval Metrics (hit_rate).")


    has_multi_judge = "agreement_rate" in metrics
    if has_multi_judge:
        v = metrics['agreement_rate']
        print(f"[OK] Multi-Judge Metrics found (Agreement Rate: {v*100:.1f}%)")
    else:
        print(f"[WARNING] Missing Multi-Judge Metrics (agreement_rate).")



    if metadata.get("version") or "delta" in data:
        print(f"[OK] Agent Version information found (Regression Mode)")

    print("\n[SUCCESS] Lab is ready for grading!")




if __name__ == "__main__":
    validate_lab()
