# Báo cáo Phân tích Thất bại (Failure Analysis Report) - Agent_V2_Optimized

## 1. Tổng quan Benchmark
- **Tổng số cases:** 52
- **Tỉ lệ Pass:** 86.5% (45/52 cases đạt điểm > 3.5)
- **Tỉ lệ Fail:** 13.5% (7/52 cases)
- **Metrics trung bình (V2):**
    - Hit Rate: 0.85
    - MRR: 0.81
    - Agreement Rate: 0.62
- **Điểm LLM-Judge trung bình:** 4.02 / 5.0
- **Chi phí (V2):** $0.0014 USD cho 52 cases.

## 2. Phân nhóm lỗi (Failure Clustering)
| Nhóm lỗi | Số lượng | Nguyên nhân dự kiến |
|----------|----------|---------------------|
| Retrieval Miss | 7 | Retriever không lấy được context đúng (Hit Rate 85%) |
| Hallucination | 3 | Trả lời dựa trên các thông tin cũ hoặc bị nhầm lẫn giữa các Section |
| Incomplete | 2 | Trả lời quá ngắn gọn, bỏ qua các điều kiện phụ (như GPA tối thiểu) |
| Adversarial Fail | 1 | Bị lừa bởi câu hỏi về các lĩnh vực không có trong tài liệu (ví dụ: thú cưng) |

## 3. Phân tích 5 Whys (Case tệ nhất: Retrieval Miss)

### Case #1: Sai sót về yêu cầu IELTS của Native Speaker
1. **Symptom:** Agent trả lời "Không cần IELTS" trong khi tài liệu yêu cầu "IELTS 6.5 or equivalent".
2. **Why 1:** LLM sử dụng kiến thức chung (Native speaker thường không cần IELTS) thay vì bám sát tài liệu.
3. **Why 2:** Retriever lấy được Section 1 (Admissions) thay vì Section 6 (Graduation).
4. **Why 3:** Câu hỏi chứa từ "Native speaker" khiến search engine thiên về Admissions.
5. **Why 4:** Không có bước Reranking để lọc lại các chunk có độ liên quan ngữ nghĩa cao nhất.
6. **Root Cause:** Thiếu cơ chế Multi-query hoặc Reranking để xử lý các câu hỏi mang tính suy luận phức tạp.

## 4. Kế hoạch cải tiến (Action Plan)
- [x] **Đã thực hiện:** Cải tiến System Prompt ở bản V2 để tăng tính bám sát context (Groundedness).
- [ ] **Sắp tới:** Triển khai **Hybrid Search** (kết hợp BM25 và Vector Search) để cải thiện Hit Rate lên > 95%.
- [ ] **Sắp tới:** Thêm module **Reranking** (Cohere hoặc BGE-Reranker) sau bước Retrieval.
- [ ] **Sắp tới:** Tối ưu hóa **Chunking Strategy** (chuyển sang Recursive Character Splitting với overlap 10%).
