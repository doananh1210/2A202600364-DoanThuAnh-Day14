import asyncio
import random
from typing import List, Dict

class MainAgent:
    """
    Agent RAG giả lập với 2 phiên bản V1 và V2.
    V1: Retrieval kém hơn, Prompt đơn giản hơn.
    V2: Retrieval tốt hơn, Prompt tối ưu, hỗ trợ lý luận.
    """
    def __init__(self, version: str = "v1"):
        self.version = version
        self.name = f"SupportAgent-{version}"
        
        # Knowledge Mapping (giả lập index)
        self.knowledge = {
            "ADM-001": "Admissions Policy: Rounds, Fees, Deadlines.",
            "SCH-002": "Scholarships: President's Scholar, Merit Awards, Financial Aid.",
            "ACA-003": "Academic Integrity: Plagiarism, Offenses, Appeals.",
            "CAM-004": "Campus Life: Housing, Fees, Prohibited items.",
            "MED-005": "Health: Insurance, Clinic, Counseling.",
            "GRA-006": "Graduation: Credits, GPA, Internships, IELTS."
        }

    async def _retrieve(self, question: str) -> List[str]:
        """Giả lập bước Retrieval"""
        ids = list(self.knowledge.keys())
        
        # V2 có độ chính xác retrieval cao hơn
        if self.version == "v2":
            # Giả lập việc tìm đúng 90% trường hợp
            # Tìm keyword trong câu hỏi để map ID
            q_lower = question.lower()
            if any(k in q_lower for k in ["admission", "round", "fee", "apply"]): return ["ADM-001", "SCH-002"]
            if any(k in q_lower for k in ["scholarship", "aid", "gpa", "stipend"]): return ["SCH-002", "GRA-006"]
            if any(k in q_lower for k in ["integrity", "plagiarism", "offense", "appeal"]): return ["ACA-003"]
            if any(k in q_lower for k in ["dorm", "housing", "campus", "room", "alcohol"]): return ["CAM-004"]
            if any(k in q_lower for k in ["health", "clinic", "medical", "counseling"]): return ["MED-005"]
            if any(k in q_lower for k in ["graduate", "internship", "ielts", "credit"]): return ["GRA-006"]
            return random.sample(ids, 2)
        else:
            # V1 retrieval ngẫu nhiên hơn hoặc chỉ lấy 1 cái
            return random.sample(ids, 1)

    async def query(self, question: str) -> Dict:
        """
        Quy trình RAG:
        1. Retrieval: Tìm kiếm context.
        2. Generation: Sinh câu trả lời.
        """
        # 1. Retrieval
        retrieved_ids = await self._retrieve(question)
        contexts = [self.knowledge[idx] for idx in retrieved_ids]
        
        # 2. Generation (Giả lập LLM)
        await asyncio.sleep(0.3 if self.version == "v2" else 0.5) 
        
        # Giả lập Answer Quality based on retrieval accuracy
        # Nếu retrieved_ids chứa keyword đúng thì trả lời tốt
        is_correct_retrieval = any(idx in str(retrieved_ids) for idx in ["ADM", "SCH", "ACA", "CAM", "MED", "GRA"]) # Very loose check
        
        if self.version == "v2":
            answer = f"[V2 Optimized] Dựa trên dữ liệu {retrieved_ids}, tôi xin trả lời: "
            # More detailed simulation
            answer += "Hệ thống ghi nhận thông tin này trong chính sách của trường. "
        else:
            answer = f"[V1 Base] Trả lời cho '{question}': "
        
        answer += "Đây là thông tin giả lập dựa trên retrieval."

        return {
            "answer": answer,
            "retrieved_ids": retrieved_ids,
            "contexts": contexts,
            "metadata": {
                "version": self.version,
                "model": "gpt-4o-mini" if self.version == "v2" else "gpt-3.5-turbo",
                "tokens_used": random.randint(100, 250),
                "latency": 0.3 if self.version == "v2" else 0.5
            }
        }


if __name__ == "__main__":
    agent = MainAgent()
    async def test():
        resp = await agent.query("Làm thế nào để đổi mật khẩu?")
        print(resp)
    asyncio.run(test())
