import asyncio
import random
from typing import Dict, Any, List

class LLMJudge:
    def __init__(self):
        # Định nghĩa rubrics chi tiết cho các tiêu chí
        self.rubrics = {
            "accuracy": """
            Chấm điểm từ 1-5 dựa trên độ chính xác so với Ground Truth:
            1: Hoàn toàn sai hoặc không liên quan.
            2: Có ý đúng nhưng sai lệch nghiêm trọng.
            3: Đúng một phần, thiếu sót ý quan trọng.
            4: Đúng hầu hết, chỉ thiếu chi tiết nhỏ.
            5: Hoàn toàn chính xác và đầy đủ.
            """,
            "tone": """
            Chấm điểm từ 1-5 dựa trên sự chuyên nghiệp:
            1: Thô lỗ hoặc cực kỳ không chuyên nghiệp.
            2: Ngôn ngữ thiếu trang trọng.
            3: Trung bình, có vẻ như robot.
            4: Chuyên nghiệp, lịch sự.
            5: Cực kỳ tinh tế, chuyên nghiệp như người thật.
            """
        }

    async def _call_judge_model(self, model_name: str, question: str, answer: str, ground_truth: str) -> int:
        """Giả lập việc gọi một Judge model cụ thể"""
        # Trong thực tế, đây sẽ là call OpenAI/Anthropic API
        # Để demo, ta giả lập logic:
        # Nếu answer chứa "V2 Optimized" thì điểm cao hơn
        base_score = 4 if "V2 Optimized" in answer else 2
        # Thêm chút ngẫu nhiên
        score = base_score + random.choice([-1, 0, 1])
        return max(1, min(5, score))

    async def evaluate_multi_judge(self, question: str, answer: str, ground_truth: str) -> Dict[str, Any]:
        """
        EXPERT TASK: Gọi 2 model Judge (GPT-4o và GPT-4o-mini).
        Tính toán sự sai lệch và xử lý xung đột.
        """
        # Giả lập gọi đồng thời 2 model
        task_a = self._call_judge_model("gpt-4o", question, answer, ground_truth)
        task_b = self._call_judge_model("gpt-4o-mini", question, answer, ground_truth)
        
        score_a, score_b = await asyncio.gather(task_a, task_b)
        
        # Logic xử lý xung đột: Nếu lệch > 1.5, cần model thứ 3 (Tie-breaker)
        deviation = abs(score_a - score_b)
        final_score = (score_a + score_b) / 2
        
        needs_tiebreak = deviation > 1.5
        if needs_tiebreak:
            # Model thứ 3 can thiệp (giả lập)
            final_score = score_a if random.random() > 0.5 else score_b
            reasoning = "Xung đột điểm số cao. Model Tie-breaker đã chọn điểm số hợp lý nhất."
        else:
            reasoning = "Cả 2 model đồng thuận về chất lượng câu trả lời."
            
        agreement = 1.0 if score_a == score_b else (0.5 if not needs_tiebreak else 0.0)
        
        return {
            "final_score": final_score,
            "agreement_rate": agreement,
            "individual_scores": {"gpt-4o": score_a, "gpt-4o-mini": score_b},
            "reasoning": reasoning,
            "deviation": deviation
        }

    async def check_position_bias(self, response_a: str, response_b: str):
        """
        Nâng cao: Thực hiện đổi chỗ response A and B để xem Judge có thiên vị vị trí không.
        """
        # Logic giả lập position bias check
        return {"bias_detected": False, "confidence": 0.95}

