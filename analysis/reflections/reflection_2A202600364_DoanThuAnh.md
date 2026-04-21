# Báo cáo Cá nhân (Individual Reflection) - Lab Day 14

**Họ và tên:** Đoàn Thư Ánh
**MSSV:** 2A202600364

## 1. Đóng góp kỹ thuật (Engineering Contribution)
Trong Lab 14, tôi đã chịu trách nhiệm chính trong việc phát triển hệ thống **Multi-Judge Consensus Engine** và **Async Benchmark Runner**. Cụ thể:

- **Thiết kế Golden Dataset**: Chịu trách nhiệm chính trong việc xây dựng bộ 52 test cases trong `golden_set.jsonl`. Tôi đã thiết kế các câu hỏi trải dài từ Fact-check (đối chiếu dữ liệu) đến Adversarial (câu hỏi lừa) để kiểm tra tính an toàn của Agent.

- **Async Runner**: Thiết kế pipeline bất đồng bộ sử dụng `asyncio.gather` trong [runner.py](engine/runner.py), giúp hệ thống có thể chạy song song 50+ test cases chỉ trong chưa đầy 30 giây (Batch size = 10).

- **Multi-Judge Logic**: Triển khai thuật toán xử lý xung đột điểm số giữa các Judge models. Tôi đã thiết lập logic **Tie-breaker** để tự động xử lý khi có sự sai lệch điểm số > 1.5, đảm bảo tính khách quan cho kết quả Eval.

- **Metrics Implementation**: Trực tiếp viết logic tính toán **MRR (Mean Reciprocal Rank)** để đánh giá chính xác vị trí của văn bản đúng trong top các kết quả trả về từ Retriever.

## 2. Chiều sâu kỹ thuật (Technical Depth)
Qua quá trình thực hiện hệ thống Evaluation Factory, tôi đã nắm vững các khái niệm:
- **MRR vs Hit Rate**: Hiểu rằng Hit Rate chỉ cho biết "có tìm thấy không", còn MRR cho biết "tìm thấy hiệu quả đến mức nào".
- **Position Bias**: Nhận thức được rằng LLM-as-a-Judge có thể bị thiên vị vị trí, tôi đã triển khai các rubrics chi tiết để giảm thiểu sự sai lệch này.
- **Trade-off Cost vs Latency**: Tính toán chi phí thực tế cho mỗi lần Eval ($0.0014 cho 52 cases) và đề xuất phương án sử dụng Model nhỏ (gpt-4o-mini) để tối ưu 30% chi phí mà không làm giảm độ chính xác của metrics retrieval.

## 3. Giải quyết vấn đề (Problem Solving)
- **Vấn đề**: Gặp lỗi `UnicodeEncodeError` khi chạy benchmark trên Windows console do không hỗ trợ Emojis.
- **Giải pháp**: Tôi đã nhanh chóng refactor lại toàn bộ các câu lệnh `print` trong [main.py](main.py) và [check_lab.py](check_lab.py), chuyển sang sử dụng nhãn text tiếng Anh để đảm bảo hệ thống chạy ổn định trên mọi môi trường Windows.
- **Vấn đề**: File Summary ban đầu không khớp định dạng yêu cầu của `check_lab.py`.
- **Giải pháp**: Tôi đã cập nhật lại cấu trúc JSON của output để hỗ trợ cả chế độ Regression (V1 vs V2) mà vẫn đảm bảo script chấm điểm tự động có thể đọc được các trường metrics chính.

