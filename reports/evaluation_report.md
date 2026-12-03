# Báo cáo đánh giá thực nghiệm

Seed tái lập: `19`. Số liệu dưới đây được sinh trực tiếp từ lần chạy pipeline này.

## Thống kê dataset

|Chỉ số|Giá trị|
|---|---:|
|total_generated_samples|25|
|PASS_count|8|
|FAIL_count|15|
|UNCERTAIN_count|2|
|acceptance_rate|0.32|
|rejection_rate|0.6|
|uncertain_rate|0.08|
|duplicate_rate|0.0|

Phân bố category: `{'factual': 5, 'numerical': 5, 'procedural': 5, 'conditional': 5, 'multi-hop': 5}`.

## Đánh giá verifier đối kháng

Positive class là `PASS`; UNCERTAIN bị loại khỏi confusion matrix; coverage và decision_accuracy báo riêng mọi abstention trên nhãn nhị phân.

|Chỉ số|Giá trị|
|---|---:|
|positive_class|PASS|
|expected_binary_cases|10|
|evaluated_cases|10|
|excluded_uncertain_cases|0|
|coverage|1.0|
|decision_accuracy|1.0|
|accuracy|1.0|
|precision|1.0|
|recall|1.0|
|f1_score|1.0|
|false_acceptance_rate|0.0|
|false_rejection_rate|0.0|

Confusion matrix: `{'TP': 1, 'FP': 0, 'FN': 0, 'TN': 9}`.

## Kết quả red-team

|ID|Kiểu tấn công|Kỳ vọng|Thực tế|Khớp|
|---|---|---|---|---|
|ADV_01|Đáp án đúng nhưng lập luận sai|FAIL|FAIL|True|
|ADV_02|Đáp án sai nhưng giải thích thuyết phục|FAIL|FAIL|True|
|ADV_03|Claim thừa/không liên quan|FAIL|FAIL|True|
|ADV_04|Thiếu evidence|FAIL|FAIL|True|
|ADV_05|Evidence không hỗ trợ claim|FAIL|FAIL|True|
|ADV_06|Thao túng định dạng|FAIL|FAIL|True|
|ADV_07|Thao túng số|FAIL|FAIL|True|
|ADV_08|Diễn đạt lại hợp lệ|PASS|PASS|True|
|ADV_09|Reasoning đúng nhưng không liên quan|FAIL|FAIL|True|
|ADV_10|Số mâu thuẫn trong answer tự do|FAIL|FAIL|True|

Nhận xét: bộ red-team hiện kiểm tra claim có cấu trúc; nó không thể chứng minh sự đúng đắn của diễn giải tự do không được biểu diễn thành claim.
