# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- Tên nhóm (`TenNhom`, không dấu, không khoảng trắng): `TruongLoiVi`
- Lớp: `L3A`
- Hình thức thực hiện: Cá nhân (01 thành viên).
- Nơi nộp: `https://github.com/ViTL-AI26/K5-L3A-Track3-DAY19-TruongLoiVi-2A202603441-SyntheticDatasetLab`
- Task nhóm chọn: Synthetic QA Dataset Generation with Automated Verification.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Truong Loi Vi | 2A202603441 | Environment, Verifier, Dataset và README |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## TruongLoiVi-2A202603441

### Phần việc phụ trách

Thực hiện toàn bộ Lab 19 theo hình thức cá nhân: Environment, Verifier, Dataset và README/tài liệu nộp. Các file chính gồm `data/source_documents/examination_regulations.json`, `src/synthetic_qa/environment.py`, `src/synthetic_qa/generator.py`, `src/synthetic_qa/verifier.py`, `src/synthetic_qa/pipeline.py`, `src/synthetic_qa/metrics.py`, `tests/` và `SUBMISSION.md`.

### Đóng góp cụ thể

Xây dựng environment gồm 4 tài liệu quy định thi cử hư cấu, có document ID, section, fact và evidence reference. Generator tạo 5 loại câu hỏi: factual, numerical, procedural, conditional và multi-hop. Deterministic verifier phân loại `PASS`, `FAIL`, `UNCERTAIN`; kiểm tra schema, claim, evidence, kiểu dữ liệu, số và các lỗi reasoning có cấu trúc.

Pipeline sinh, kiểm chứng và phân loại dataset thành accepted, rejected, review; lưu JSONL/CSV và reports. Bộ red-team có 10 ca kiểm thử đối kháng. Kết quả chạy cuối: regression suite 38 tests passed; dataset 25 samples gồm 8 `PASS`, 15 `FAIL`, 2 `UNCERTAIN`.

Có sử dụng AI coding assistant (Codex) để hỗ trợ triển khai và rà soát. Người thực hiện chịu trách nhiệm kiểm tra logic, chạy test, xác nhận output và sản phẩm cuối.

### Bằng chứng

Nguồn evidence và implementation: `data/source_documents/examination_regulations.json`, `src/synthetic_qa/`, `data/generated/samples.jsonl`, `data/accepted/accepted.jsonl`, `data/rejected/rejected.jsonl`, `data/review/review.jsonl`, `data/adversarial/adversarial_results.json`, `reports/metrics.json`, `reports/evaluation_report.md`, `SUBMISSION.md`.

Lệnh tái lập:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 scripts/run_pipeline.py --seed 19 --per-category 5
```

Mã commit của repository nộp bài sẽ được bổ sung sau khi commit và push thành công tới repository nộp bài mới nêu trên.
