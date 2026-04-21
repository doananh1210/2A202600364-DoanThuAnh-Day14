import asyncio
import time
from typing import List, Dict
from engine.retrieval_eval import RetrievalEvaluator
from engine.llm_judge import LLMJudge

class BenchmarkRunner:
    def __init__(self, agent, evaluator: RetrievalEvaluator, judge: LLMJudge):
        self.agent = agent
        self.evaluator = evaluator
        self.judge = judge

    async def run_single_test(self, test_case: Dict) -> Dict:
        start_time = time.perf_counter()
        
        # 1. Gọi Agent
        response = await self.agent.query(test_case["question"])
        latency = time.perf_counter() - start_time
        
        # 2. Retrieval Evaluation (Hit Rate & MRR)
        # Chúng ta truyền ground_truth_id vào mảng để khớp với API của evaluator
        expected_ids = [test_case["ground_truth_id"]]
        retrieved_ids = response.get("retrieved_ids", [])
        
        hit_rate = self.evaluator.calculate_hit_rate(expected_ids, retrieved_ids)
        mrr = self.evaluator.calculate_mrr(expected_ids, retrieved_ids)
        
        # 3. Multi-Judge
        judge_result = await self.judge.evaluate_multi_judge(
            test_case["question"], 
            response["answer"], 
            test_case["expected_answer"]
        )
        
        return {
            "question": test_case["question"],
            "agent_response": response["answer"],
            "expected_answer": test_case["expected_answer"],
            "latency": latency,
            "retrieval": {
                "hit_rate": hit_rate,
                "mrr": mrr,
                "retrieved_ids": retrieved_ids,
                "expected_ids": expected_ids
            },
            "judge": judge_result,
            "metadata": response.get("metadata", {}),
            "status": "pass" if judge_result["final_score"] >= 3.5 else "fail"
        }

    async def run_all(self, dataset: List[Dict], batch_size: int = 10) -> List[Dict]:
        """
        Chạy song song bằng asyncio.gather với giới hạn batch_size.
        """
        results = []
        for i in range(0, len(dataset), batch_size):
            batch = dataset[i:i + batch_size]
            tasks = [self.run_single_test(case) for case in batch]
            batch_results = await asyncio.gather(*tasks)
            results.extend(batch_results)
        return results

