# Kế hoạch triển khai Lab 19

## Phạm vi và hình thức

- **Tên bài:** Synthetic QA Dataset Generation with Automated Verification.
- **Lĩnh vực:** quy định thi cử giả lập cho mục đích giáo dục.
- **Hình thức thực hiện:** **Cá nhân (01 thành viên)**.
- Toàn bộ quy định nguồn là hư cấu, không đại diện cho VinUni hay bất kỳ trường nào.

## Tóm tắt yêu cầu Lab 19

Lab yêu cầu một environment có verifier bằng code, dùng environment đó để sinh nhiều lượt dữ liệu và chỉ giữ các lượt `PASS`. Bài nộp phải lưu phần bị loại cùng lý do, tự thử lừa verifier, và công bố số liệu có thể tính lại. Rubric gốc đánh giá verifier, red-team, tính trung thực của số liệu, cùng ý tưởng và giới hạn; không ưu tiên dataset lớn.

## Deliverable

|Deliverable|Vị trí|Mục đích|
|---|---|---|
|Tài liệu nguồn hư cấu|`data/source_documents/`|Fact có ID, document/section ID, phiên bản và tham chiếu nguồn|
|Environment|`src/synthetic_qa/environment.py`|Nạp tài liệu, tra fact/evidence, dựng context|
|Generator|`generator.py`|Sinh 5 loại câu hỏi theo seed, kiểm tra trùng lặp|
|Verifier|`verifier.py`|Chấm schema, answer, claim, evidence, mâu thuẫn và trạng thái|
|Red-team|`adversarial.py`|8 kiểu tấn công có nhãn độc lập|
|Pipeline và export|`pipeline.py`, `exporter.py`|Sinh, chấm, chia bucket, JSONL/CSV/report|
|Kiểm thử|`tests/`|Kiểm tra đơn vị và end-to-end|

## Đối chiếu rubric

|Tiêu chí rubric gốc|Triển khai|Bằng chứng dự kiến|Trạng thái|
|---|---|---|---|
|Verifier|`verifier.py` kiểm claim/evidence độc lập với `expected_answer`|`tests/test_verifier.py`, output pipeline|PASS|
|Tự thử lừa|8 ca trong `adversarial.py`|`data/adversarial/adversarial_results.json`|PASS|
|Số liệu|`metrics.py` tính từ kết quả đã lưu|`reports/metrics.json`|PASS|
|Ý tưởng và giới hạn|Phân tích hư cấu/rule-based trong `SUBMISSION.md`|`SUBMISSION.md`|PASS|

## Kiến trúc

`source documents → QAEnvironment → SyntheticQAGenerator → DeterministicVerifier → accepted/rejected/review → metrics & reports`.

Mỗi câu trả lời dùng JSON có cấu trúc gồm `answer`, `claims`, `reasoning_claims`, `evidence`. Verifier đối chiếu các claim và evidence với tài liệu nguồn đang nạp; không đọc `expected_answer` của sample.

## Kế hoạch kiểm thử

- Environment: nạp document, tra evidence hợp lệ/thiếu.
- Generator: schema, đủ category, seed, input rỗng.
- Verifier: câu đúng, JSON sai, thiếu evidence, fact không biết.
- Red-team: 8 nhãn kỳ vọng so với kết quả thực tế.
- Pipeline: export JSONL/CSV và số lượng end-to-end.

## Rủi ro kỹ thuật

- Rule-based verifier chỉ hiểu claim cấu trúc, không hiểu hoàn toàn suy luận tự do.
- Mẫu quy định hư cấu nhỏ nên không đại diện chính sách thật.
- `UNCERTAIN` được tách khỏi confusion matrix để không biến thành `PASS` hoặc `FAIL` giả tạo.
