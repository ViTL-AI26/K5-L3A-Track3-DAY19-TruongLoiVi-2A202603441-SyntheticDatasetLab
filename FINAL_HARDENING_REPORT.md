# Báo cáo Final Hardening và Bug-fix cuối — Lab 19

## Phạm vi

Hardening này được thực hiện sau audit độc lập, không viết lại kiến trúc. **Hình thức thực hiện: Cá nhân (01 thành viên).** Không thay đổi `README.md`, `RUBRIC.md`, `guide/` hay `assets/`; không có commit, push, pull, reset, rebase, checkout, đổi branch hoặc remote.

## Thay đổi đã thực hiện

|Hạng mục|Thay đổi|Regression test|
|---|---|---|
|Collection payload|`claims`, `reasoning_claims`, `evidence` bắt buộc là `list`; sai kiểu trả `FAIL` với `collection_types=false`.|`test_collection_payload_types_fail_without_crash`, `test_bad_collection_precedes_missing_task_spec`|
|Kiểu number/boolean|So sánh theo `Fact.type`; `True` không được xem là `1`, `1` không được xem là `True`.|`test_bool_is_not_accepted_as_number`, `test_int_is_not_accepted_as_boolean`|
|Số âm|Parser số ở category numerical giữ dấu `-`, nên answer `-250000` bị từ chối.|`test_negative_free_text_number_fails`|
|Adversarial wording|ADV_03 là claim thừa/không liên quan; ADV_05 là evidence không hỗ trợ claim.|Pipeline/red-team output|
|Báo cáo|Đồng bộ 10 red-team cases và 5 phát hiện audit.|`SUBMISSION.md`, báo cáo này|
|`fact_id` schema|Chỉ lookup sau khi `fact_id` là chuỗi không rỗng sau `strip`; mọi kiểu sai trả `FAIL`, không crash.|9 test: list, dict, null, number, boolean, empty, whitespace, thiếu key, non-dict|
|FAIL/UNCERTAIN precedence|Unknown fact không còn return sớm; `FAIL` thắng nếu có lỗi xác định, unknown đơn lẻ vẫn `UNCERTAIN`.|4 test: missing required + unknown, numerical wrong + unknown, known + unknown, unknown alone|

## Kết quả kiểm chứng

- Toàn bộ test suite: **38 passed, 0 failed, 0 skipped**.
- Pipeline chuẩn: `seed=19`, `per_category=5`.
- Dataset: 25 mẫu; 8 `PASS`, 15 `FAIL`, 2 `UNCERTAIN`; tổng trạng thái khớp 25.
- Adversarial: 10/10 nhãn kỳ vọng khớp actual verifier result.
- JSONL và CSV của generated/accepted/rejected/review được parse lại thành công.
- Chạy pipeline hai lần cùng seed; checksum của `samples.jsonl`, `metrics.json` và `adversarial_results.json` trùng khớp.

Checksum lần chạy cuối (`seed=19`, `per_category=5`):

```text
547517cce922dec48dcd22787b710de22801da12  data/generated/samples.jsonl
242f12564631d0d06bace54552707fc0893a0629  reports/metrics.json
bbcdd4a8f1d30bc5770dd3610ff20061fc3ddd9a  data/adversarial/adversarial_results.json
```

## Metrics đối kháng

Positive class là `PASS`. Với 10 ca binary: `TP=1`, `FP=0`, `FN=0`, `TN=9`; Accuracy, Precision, Recall và F1-score là 1.0, FAR/FRR là 0.0. `UNCERTAIN` không bị ép vào confusion matrix; coverage và decision accuracy được công bố riêng. Đây là kết quả trên suite 10 ca, không phải khẳng định verifier hoàn hảo.

## Hai bug cuối: nguyên nhân và cách sửa

`fact_id` trước đây chỉ được kiểm tra tồn tại key; một list hoặc dictionary không hashable có thể làm lookup vào `environment.facts` ném exception. Verifier nay chặn schema sai ở `_claim_schema_errors` trước lookup, nên payload sai trả `FAIL` kèm lỗi đọc được.

Trước đây unknown fact return `UNCERTAIN` ngay cả khi answer, required claims hoặc evidence đã có lỗi xác định. Verifier nay tách known/unknown claims, tiếp tục kiểm mọi known fact và evidence, rồi áp dụng thứ tự `FAIL` → `UNCERTAIN` → `PASS`. Nhãn của 10 ca adversarial không thay đổi.

Thay đổi thứ tự này làm một sample trong pool chuẩn đổi trạng thái theo đúng quy tắc mới: `QA_0020` có `unknown.policy` và đồng thời answer thiếu token bắt buộc `no active`, nên đổi từ `UNCERTAIN` thành `FAIL`. Vì vậy metrics thực tế sau bug-fix là 8/15/2, không phải 8/14/3.

## Giới hạn giữ nguyên

Không có test conflict resolution liên tài liệu vì corpus hư cấu không có source mâu thuẫn thật. Verifier vẫn là rule-based/structured; nó không hiểu toàn bộ ngữ nghĩa của lập luận tự do ngoài các ràng buộc đã mô hình hóa.
