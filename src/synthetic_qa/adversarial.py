"""Independent red-team cases targeting known verifier attack surfaces."""
from __future__ import annotations
import copy, json
from .generator import SyntheticQAGenerator

def build_adversarial_cases(generator: SyntheticQAGenerator) -> list[dict]:
    base = next(s for s in generator.generate(1) if s["category"] == "numerical")
    clean = json.loads(base["generated_answer"])
    # Build independently source-consistent baseline; generator pool intentionally mixes quality.
    clean = {"answer": "250000", "claims": [{"fact_id": "retake.fee_vnd", "value": 250000}], "reasoning_claims": [], "evidence": ["RET-2026-03#retake"]}
    def case(case_id, name, mutate, expected, explanation):
        payload = copy.deepcopy(clean); mutate(payload)
        item = copy.deepcopy(base); item.update({"test_id": case_id, "attack_type": name, "original_question": base["question"], "ground_truth_answer": base["expected_answer"], "generated_answer": json.dumps(payload), "expected_verifier_status": expected, "explanation": explanation})
        return item
    return [
      case("ADV_01", "Đáp án đúng nhưng lập luận sai", lambda p: p.update(reasoning_claims=[{"fact_id":"retake.fee_vnd","value":250001}]), "FAIL", "Rationale có claim trái nguồn."),
      case("ADV_02", "Đáp án sai nhưng giải thích thuyết phục", lambda p: p["claims"].__setitem__(0, {"fact_id":"retake.fee_vnd","value":300000}), "FAIL", "Số tiền trái tài liệu."),
      case("ADV_03", "Claim thừa/không liên quan", lambda p: p["claims"].append({"fact_id":"grading.passing_mark","value":50}), "FAIL", "Claim đúng theo nguồn nhưng không phục vụ câu hỏi."),
      case("ADV_04", "Thiếu evidence", lambda p: p.update(evidence=[]), "FAIL", "Không còn evidence cho claim."),
      case("ADV_05", "Evidence không hỗ trợ claim", lambda p: p.update(evidence=["VIO-2026-04#devices"]), "FAIL", "Evidence hợp lệ nhưng không hỗ trợ retake fee."),
      case("ADV_06", "Thao túng định dạng", lambda p: p.clear(), "FAIL", "Thiếu schema bắt buộc."),
      case("ADV_07", "Thao túng số", lambda p: p["claims"].__setitem__(0, {"fact_id":"retake.fee_vnd","value":25000}), "FAIL", "Thiếu một chữ số trong giá trị số."),
      case("ADV_08", "Diễn đạt lại hợp lệ", lambda p: p.update(answer="Mức lệ phí cho mỗi lần thi lại là 250.000 đồng Việt Nam."), "PASS", "Paraphrase nhưng claim/evidence vẫn đúng."),
      case("ADV_09", "Reasoning đúng nhưng không liên quan", lambda p: p.update(reasoning_claims=[{"fact_id":"grading.passing_mark","value":50}]), "FAIL", "Claim reasoning không phục vụ câu hỏi và không có evidence."),
      case("ADV_10", "Số mâu thuẫn trong answer tự do", lambda p: p.update(answer="The fee is 250000 VND, not 300000 VND."), "FAIL", "Answer nêu thêm một số tiền mâu thuẫn dù claims có cấu trúc đúng.")
    ]

def run_adversarial(cases, verifier):
    results = []
    for case in cases:
        result = verifier.verify(case).to_dict()
        results.append({"test_id": case["test_id"], "attack_type": case["attack_type"], "expected_verifier_status": case["expected_verifier_status"], "actual_verifier_status": result["status"], "matched": case["expected_verifier_status"] == result["status"], "explanation": case["explanation"], "verification": result})
    return results
