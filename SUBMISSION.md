# Báo cáo nộp Lab 19 — Synthetic QA Dataset Lab

## 1. Tổng quan dự án

Đây là hệ thống sinh và sàng lọc dataset hỏi-đáp (QA) tổng hợp về quy định thi cử **hư cấu**. **Hình thức thực hiện: Cá nhân (01 thành viên).** Hệ thống chạy offline bằng Python chuẩn, tạo câu hỏi, sinh câu trả lời có cấu trúc, rồi dùng deterministic verifier để phân loại `PASS`, `FAIL` hoặc `UNCERTAIN`.

## 2. Bối cảnh và vấn đề nghiên cứu

Dữ liệu tổng hợp có thể có câu trả lời đúng bề mặt nhưng thiếu bằng chứng, thêm claim không cần thiết hoặc mâu thuẫn nguồn. Mục tiêu là kiểm tra các lỗi này trước khi đưa mẫu vào tập được chấp nhận, thay vì coi output sinh ra là ground truth.

## 3. Mục tiêu thực hiện

Xây dựng một environment truy xuất được nguồn; sinh năm loại câu hỏi (factual, numerical, procedural, conditional, multi-hop); lọc theo verifier độc lập; lưu các bucket cùng lý do; red-team verifier; và tái tạo toàn bộ số liệu từ file output.

## 4. Thiết kế kiến trúc hệ thống

`data/source_documents → QAEnvironment → SyntheticQAGenerator → DeterministicVerifier → {accepted, rejected, review} → metrics/reports`.

Module chính: `environment.py` nạp fact có provenance; `generator.py` sinh theo seed; `verifier.py` chấm; `adversarial.py` tạo ca kiểm thử đối kháng; `pipeline.py` điều phối và export; `metrics.py` tính chỉ số.

## 5. Thiết kế môi trường kiểm thử

`data/source_documents/examination_regulations.json` gồm bốn tài liệu có `document_id`, tiêu đề, phiên bản, source reference, section và fact. Nội dung chỉ là chính sách hư cấu cho lab, không phải quy định chính thức của VinUni hay tổ chức khác. Context mang evidence ID dạng `DOCUMENT#section` để người đọc truy vết.

## 6. Phương pháp sinh dữ liệu tổng hợp

Generator rule-based dùng `random.Random(seed)` để tạo năm category cân bằng. Mỗi sample gồm `sample_id`, `question`, `context`, `expected_answer`, `generated_answer`, `evidence`, `category`, `metadata`. `expected_answer` được dựng từ fact nguồn trước khi tạo variant lỗi; nó không được verifier sử dụng. Pool cố ý trộn câu đúng, claim sai, thiếu evidence, claim thừa, reasoning sai và claim ngoài phạm vi để pipeline có cả ba trạng thái.

## 7. Phương pháp kiểm chứng tự động

Verifier yêu cầu JSON có `answer`, `claims`, `reasoning_claims`, `evidence`; ba trường collection phải là `list`, nếu sai kiểu thì `FAIL` có lý do thay vì crash. Mỗi claim phải là dictionary có `fact_id` là chuỗi không rỗng sau `strip` và `value`; payload có `fact_id` dạng list, dictionary, null, số, boolean hoặc chuỗi rỗng bị `FAIL` trước mọi lookup. Verifier kiểm tra answer có token nguồn cần thiết, claim bắt buộc, kiểu/giá trị typed, evidence ID, độ phủ evidence và claim thừa. So sánh kiểu phân biệt `bool` với `int`; câu numerical cũng phát hiện số âm hoặc số mâu thuẫn trong answer tự do. `UNCERTAIN` chỉ được dùng khi có fact chưa biết nhưng không có lỗi xác định nào khác; lỗi schema, answer, required claim, số, source hoặc evidence luôn ưu tiên `FAIL`. Đây không phải so sánh chuỗi với `expected_answer`.

## 8. Thiết kế kiểm thử đối kháng

Bộ red-team có **10 ca**. Tám dạng bắt buộc là: đáp án đúng/lập luận sai, đáp án sai có vẻ thuyết phục, claim thừa/không liên quan (ADV_03), thiếu evidence, evidence không hỗ trợ claim (ADV_05), schema bị phá, số sai và paraphrase hợp lệ. ADV_09 và ADV_10 mở rộng cho reasoning đúng nhưng không liên quan và số mâu thuẫn trong answer tự do. Nhãn kỳ vọng được viết riêng trong `adversarial.py`; không thay đổi nhãn để cải thiện chỉ số. Corpus không có các tài liệu nguồn mâu thuẫn thực sự, nên hệ thống không tuyên bố đã kiểm thử conflict resolution liên tài liệu.

## 9. Thiết lập thực nghiệm

Lần chạy công bố dùng Python 3 và `seed=19`, `per_category=5`, chạy offline. Lệnh và output chính xác ở phần 16. Kết quả thực nghiệm được lưu tại `reports/evaluation_report.{md,json}` và `reports/metrics.json`.

## 10. Thống kê bộ dữ liệu

Các số liệu dưới đây được đối chiếu trực tiếp với `reports/metrics.json` và `data/adversarial/adversarial_results.json`. Dataset có phân bố cân bằng: 5 mẫu cho mỗi category.

|Chỉ số thực nghiệm|Kết quả|
|---|---:|
|Total samples|25|
|`PASS`|8 (32%)|
|`FAIL`|15 (60%)|
|`UNCERTAIN`|2 (8%)|
|Duplicate rate|0%|
|Adversarial khớp nhãn kỳ vọng|10/10|

Báo cáo thực nghiệm và artifact lưu trên repository vẫn là nguồn có thể tái tính cho các số liệu này.

## 11. Các chỉ số đánh giá

Dataset metrics gồm tổng số sinh, số/tỉ lệ `PASS`, `FAIL`, `UNCERTAIN`, phân bố category và duplicate rate. Với verifier, positive class là `PASS`; Accuracy, Precision, Recall, F1-score, FAR/FRR và confusion matrix chỉ tính trên các ca có cả nhãn kỳ vọng nhị phân (`PASS` hoặc `FAIL`) và prediction nhị phân tương ứng. `UNCERTAIN` được báo cáo riêng, không bị ép thành `PASS` hoặc `FAIL` và không được đưa vào confusion matrix nhị phân. Coverage và decision accuracy được công bố riêng để thể hiện mọi trường hợp abstention.

## 12. Kết quả và phân tích

`evaluation_report.md` trình bày số liệu do pipeline vừa chạy. Dataset có cả mẫu nhận và loại, cho thấy verifier thực sự phân biệt các lỗi cấu trúc/evidence thay vì luôn chấp nhận. Bảng red-team nêu từng nhãn kỳ vọng và thực tế; đó là bằng chứng có thể kiểm tra lại thay cho khẳng định chung chung về độ chính xác.

## 13. Phân tích các trường hợp thất bại

Hệ thống từ chối claim thêm ngay cả khi claim đó đúng theo nguồn, vì claim không phục vụ câu hỏi làm tăng nguy cơ câu trả lời lan man. `UNCERTAIN` xuất hiện khi output nhắc một fact không tồn tại trong nguồn; đây là hành vi thận trọng, không phải kết luận output sai. Verifier không thể xác nhận suy luận tự do nếu không được biểu diễn thành `reasoning_claims`.

## 14. Hạn chế của hệ thống

Corpus nhỏ, hư cấu và chỉ bằng tiếng Anh; generator rule-based không đánh giá năng lực của LLM thật. Kiểm tra token của `answer` chưa thay thế semantic understanding. Các báo cáo không tuyên bố verifier đúng trong mọi tình huống.

## 15. Khả năng tái lập thực nghiệm

Cùng source documents, Python và seed cho ra cùng sample, status và metrics. Pipeline không sửa dữ liệu nguồn; chỉ tạo output dưới `data/generated`, `data/accepted`, `data/rejected`, `data/review`, `data/adversarial` và `reports`.

## 16. Hướng dẫn cài đặt và chạy chương trình

```bash
python3 -m pip install -r requirements.txt
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 scripts/run_pipeline.py --seed 19 --per-category 5
```

Không cần API key, mạng Internet hay model trả phí. Cần chạy pipeline sau test vì test end-to-end dùng một cấu hình nhỏ để kiểm tra export.

## 17. Đối chiếu yêu cầu và rubric Lab 19

|Tiêu chí rubric gốc|Triển khai|Bằng chứng|Trạng thái|
|---|---|---|---|
|Verifier|Kiểm chứng schema, answer, claim và evidence bằng code|`src/synthetic_qa/verifier.py`; `tests/test_verifier.py`|PASS|
|Tự thử lừa|10 ca red-team độc lập, bao phủ 8 dạng bắt buộc|`adversarial.py`; `data/adversarial/adversarial_results.json`|PASS|
|Số liệu|Tính từ output đã lưu, không nhập tay|`metrics.py`; `reports/metrics.json`|PASS|
|Ý tưởng và giới hạn|Domain hư cấu, giới hạn nêu rõ|Mục 5, 13, 14 của tài liệu này|PASS|

Mức `PASS` trong bảng chỉ xác nhận artifact/bằng chứng có mặt theo rubric gốc, không phải tự chấm điểm tổng thể.

## 18. Kết quả rà soát độc lập với pha triển khai

Quy trình rà soát nội bộ được thực hiện tách biệt với pha triển khai và được ghi tại `AUDIT_REPORT.md`; đây không phải tuyên bố về một bên thứ ba kiểm toán. Quy trình này phát hiện và khắc phục **5 vấn đề**: evidence/unsupported handling cho `reasoning_claims`, duplicate rate bị ảnh hưởng bởi metadata `attempt`, cách công bố accuracy khi có `UNCERTAIN`, độ đa dạng wording/category, và số mâu thuẫn trong answer tự do của câu numerical. Final hardening tiếp tục bổ sung schema guard cho collection payload, phân biệt `bool`/`int` và nhận diện số âm; chi tiết tại `FINAL_HARDENING_REPORT.md`.

Sau final hardening, số test, kết quả pipeline và checksum được ghi nhận trong `FINAL_HARDENING_REPORT.md`. Các chỉ số 1.0 chỉ phản ánh 10 ca red-team hiện tại, không được xem là chứng minh verifier hoàn hảo.

## 19. Final bug-fix trước khi nộp

Vòng sửa cuối xử lý hai lỗi: (1) `fact_id` chưa được xác thực kiểu trước khi lookup có thể gây exception với payload độc hại; (2) fact chưa biết có thể che khuất lỗi `FAIL` đã xác định. Verifier nay validate schema claim trước lookup và chỉ trả `UNCERTAIN` khi không có lỗi xác định khác. Kết quả chạy cuối ghi nhận **38 tests passed, 0 failed, 0 skipped**; regression suite bao gồm 9 dạng schema `fact_id` sai và 4 tình huống ưu tiên `FAIL`/`UNCERTAIN`. Pipeline chuẩn sau sửa tạo 25 mẫu: 8 `PASS`, 15 `FAIL`, 2 `UNCERTAIN`; `QA_0020` được phân loại lại đúng thành `FAIL` vì có lỗi answer xác định ngoài unknown fact. 10 nhãn adversarial không thay đổi; checksum tái lập được ghi trong `FINAL_HARDENING_REPORT.md`.
