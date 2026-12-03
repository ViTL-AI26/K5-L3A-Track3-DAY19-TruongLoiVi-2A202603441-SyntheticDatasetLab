# Báo cáo Audit độc lập — Lab 19

## Phạm vi và nguyên tắc

Audit này xem xét implementation hiện có của Lab 19, không viết lại kiến trúc. **Hình thức thực hiện: Cá nhân (01 thành viên).** Các tài liệu nguồn là chính sách thi cử hư cấu; không đại diện quy định của VinUni hay tổ chức thật.

Đã đọc toàn bộ các module `environment`, `generator`, `verifier`, `adversarial`, `pipeline`, `metrics`, script chạy và test. Không thay đổi `README.md`, `RUBRIC.md`, `guide/` hoặc `assets/`; không thực hiện commit, push, đổi branch hay đổi remote.

## Kết luận tóm tắt

Verifier không dựa vào so sánh chuỗi với `expected_answer`: nó kiểm tra output JSON có cấu trúc đối chiếu fact và evidence từ source documents. Audit phát hiện **5 lỗi/phần thiếu** cần khắc phục, đã sửa và bổ sung test. Final hardening sau audit bổ sung guard kiểu payload, phân biệt `bool`/`int` và kiểm tra số âm; kết quả cuối cùng nằm trong `FINAL_HARDENING_REPORT.md`.

## Phát hiện và khắc phục

|ID|Mức độ|Phát hiện|Nguyên nhân|Khắc phục và bằng chứng|
|---|---|---|---|---|
|AUD-01|Cao|`reasoning_claims` đúng fact nhưng không liên quan có thể không bị xem là unsupported; evidence completeness chỉ xét fact bắt buộc.|Kiểm tra claim thừa và độ phủ evidence chỉ áp dụng chưa đầy đủ lên reasoning.|Verifier nay xét `claims + reasoning_claims` cho claim thừa và evidence. Thêm `test_unsupported_reasoning_claim_fails`, `test_reasoning_claim_without_evidence_fails`; thêm ADV_09.|
|AUD-02|Trung bình|`duplicate_rate` ghép câu hỏi với `attempt`, nên attempt khác nhau có thể che trùng lặp câu hỏi.|Bookkeeping bị đưa vào khóa dedupe.|Metric dùng câu hỏi đã chuẩn hóa (`strip().casefold()`). Thêm `test_duplicate_rate_ignores_attempt_bookkeeping`.|
|AUD-03|Trung bình|Accuracy nhị phân có thể không phản ánh abstention `UNCERTAIN` nếu chỉ loại chúng khỏi confusion matrix.|Thiếu chỉ số coverage/decision accuracy.|Giữ `accuracy` trên quyết định nhị phân đã resolve, đồng thời thêm `coverage` và `decision_accuracy` trên toàn bộ nhãn nhị phân. Thêm test abstention.|
|AUD-04|Thấp|25 câu ban đầu khác nhau chủ yếu bằng hậu tố Scenario.|Thiếu đa dạng diễn đạt theo category.|Bổ sung năm wording khác nhau/category, có kiểm tra 25 câu là duy nhất bằng `test_question_variants_are_semantically_distinct`.|
|AUD-05|Trung bình|Answer tự do có thể chứa thêm số mâu thuẫn trong khi claim cấu trúc vẫn đúng.|Chỉ kiểm token số đúng, chưa cấm số số học khác ở category numerical.|Bổ sung `numerical_consistency` và ADV_10; test `test_conflicting_free_text_number_fails`.|

## 1. Source code và kiến trúc

- `environment.py` đọc document có version/provenance, từ đó index fact duy nhất và resolve evidence ID dạng `DOCUMENT#section`.
- `generator.py` lấy ground truth từ fact nguồn trước khi tạo variant output lỗi. `expected_answer` không được truyền vào verifier.
- `verifier.py` kiểm schema, answer, claim bắt buộc, fact ID, giá trị source, claim thừa, evidence ID, evidence coverage và số mâu thuẫn; nó trả `PASS`, `FAIL` hoặc `UNCERTAIN` kèm lý do.
- `adversarial.py` tạo payload từ baseline source-consistent, đặt `expected_verifier_status` trước khi gọi verifier.
- `pipeline.py` lưu cả generated, accepted, rejected và review; metrics đọc từ kết quả verify thực tế.

## 2. Hiệu lực của verifier

|Nội dung audit|Kết quả|
|---|---|
|Unsupported claims|`claims` và `reasoning_claims` ngoài required facts đều `FAIL`; ADV_03 và ADV_09 xác nhận.|
|Missing evidence|Fact được assert phải được section evidence hỗ trợ; ADV_04 xác nhận.|
|Evidence không hỗ trợ claim|Evidence section không chứa fact cần thiết dẫn tới thiếu support/`FAIL`; ADV_05 xác nhận. Không có hai source document mâu thuẫn thực sự trong corpus hư cấu, nên không có tuyên bố về conflict resolution liên tài liệu.|
|Numerical errors|Claim số sai và số mâu thuẫn trong answer tự do đều `FAIL`; ADV_07 và ADV_10 xác nhận.|
|Reasoning sai|Reasoning claim sai, thừa hoặc thiếu evidence bị `FAIL`; ADV_01 và ADV_09 xác nhận.|
|So sánh chuỗi|Không đọc `sample.expected_answer`. Kiểm token chỉ là lớp format/content bổ trợ; quyết định chính dựa trên fact/evidence cấu trúc.|

## 3. Kiểm tra adversarial và ground-truth labels

Sau audit có 10 ca, trong đó tám nhóm bắt buộc vẫn hiện diện độc lập: reasoning sai, đáp án sai thuyết phục, claim bổ sung, thiếu evidence, evidence không hỗ trợ, thao túng định dạng, thao túng số, paraphrase. ADV_09 và ADV_10 mở rộng cho reasoning đúng nhưng không liên quan và số mâu thuẫn trong answer tự do.

`expected_verifier_status` là nhãn do từng attack scenario định nghĩa trong `build_adversarial_cases`; `actual_verifier_status` chỉ được tạo sau khi gọi `verifier.verify`. Hàm metrics chỉ đọc hai trường đã lưu. Vì vậy nhãn không được suy ra từ prediction, và không bị đổi để tăng metrics.

## 4. Metrics và UNCERTAIN

Positive class là `PASS`. Trên các ca binary đã resolve: `TP=1`, `FP=0`, `FN=0`, `TN=9`; do đó Accuracy, Precision, Recall, F1-score đều 1.0, FAR=`FP/(FP+TN)=0.0`, FRR=`FN/(TP+FN)=0.0`.

`UNCERTAIN` không bị ép thành PASS/FAIL trong confusion matrix. Báo cáo riêng:

- `expected_binary_cases`: 10
- `evaluated_cases`: 10
- `excluded_uncertain_cases`: 0
- `coverage`: 1.0
- `decision_accuracy`: 1.0

Việc công bố cả coverage và decision_accuracy tránh việc một verifier abstain nhiều lần mà vẫn có accuracy resolved-only cao.

## 5. Dataset, evidence và source documents

Lần chạy chuẩn cuối `seed=19`, `per_category=5` có 25 sample, phân bố đều 5 category; 8 `PASS`, 15 `FAIL`, 2 `UNCERTAIN`, duplicate rate 0.0. Tất cả evidence của generator resolve được về source document có thật; JSONL và CSV cho generated/accepted/rejected/review đều parse lại thành công. `QA_0020` là mẫu chuyển sang `FAIL` vì nó vừa có unknown fact vừa thiếu nội dung answer bắt buộc.

Source corpus có 4 document, fact ID duy nhất và metadata nguồn. Nó đủ để kiểm thử thiết kế, nhưng nhỏ và hư cấu nên không thể suy rộng thành đánh giá policy QA ngoài lab.

## 6. Reproducibility

Đã chạy pipeline hai lần cùng `seed=19`, `per_category=5`. Checksum của ba artifact sau trùng khớp:

- `data/generated/samples.jsonl`
- `reports/metrics.json`
- `data/adversarial/adversarial_results.json`

Lệnh tái lập:

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 scripts/run_pipeline.py --seed 19 --per-category 5
```

## 7. Đối chiếu rubric Lab 19

|Tiêu chí từ RUBRIC.md|Kết quả audit|Bằng chứng|
|---|---|---|
|Verifier|Đạt ở phạm vi structured QA; phát hiện lỗi và đã có regression tests.|`verifier.py`, `tests/test_verifier.py`|
|Tự thử lừa|Đạt; 10 ca, bao phủ tối thiểu 8 dạng và lưu actual/expected.|`adversarial.py`, `data/adversarial/adversarial_results.json`|
|Số liệu|Đạt; metrics tính từ output, JSONL/CSV parse được, status total và checksum được kiểm.|`metrics.py`, `reports/metrics.json`|
|Ý tưởng và giới hạn|Đạt; domain hư cấu và giới hạn semantic/rule-based đã nêu rõ.|`SUBMISSION.md`, báo cáo này|

## Giới hạn còn lại

- Verifier không có năng lực hiểu ngữ nghĩa tổng quát; nó cần claim có cấu trúc và chỉ có kiểm tra số tự do ở category numerical.
- Corpus không chứa policy mâu thuẫn thật giữa các phiên bản, nên không đánh giá conflict resolution liên tài liệu.
- 10 adversarial cases là regression suite nhỏ, không thay thế đánh giá thủ công quy mô lớn.

Các giới hạn này được giữ nguyên trong báo cáo để không diễn giải quá mức các chỉ số 1.0 trên suite nhỏ.

## Phụ lục — Final bug-fix

Hai lỗi được phát hiện ở vòng cuối: `fact_id` không được xác thực là chuỗi trước lookup, và nhánh unknown fact trả `UNCERTAIN` quá sớm nên có thể che lỗi đã xác định. Cách sửa không thay đổi kiến trúc hay nhãn ground truth: verifier kiểm schema từng claim trước lookup, chuẩn hóa `fact_id` hợp lệ bằng `strip`, chỉ đối chiếu source với known facts, tích lũy mọi lỗi xác định và chỉ trả `UNCERTAIN` khi không có lỗi đó. Regression suite được mở rộng lên 38 tests. Kết quả pipeline cuối là 25 mẫu: 8 `PASS`, 15 `FAIL`, 2 `UNCERTAIN`; `QA_0020` đổi từ `UNCERTAIN` sang `FAIL` vì có unknown fact kèm lỗi answer xác định. Các checksum và kết quả thực nghiệm cuối cùng được ghi tại `FINAL_HARDENING_REPORT.md`.
