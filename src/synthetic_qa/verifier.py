"""Independent, deterministic verification over source-derived constraints."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import json
import re
from .environment import QAEnvironment

@dataclass
class VerificationResult:
    sample_id: str
    status: str
    checks: dict
    errors: list[str]
    warnings: list[str]
    reason: str
    verifier_version: str = "1.0"
    def to_dict(self): return asdict(self)

class DeterministicVerifier:
    """Verifies structured claims against public source facts, never expected_answer."""
    REQUIRED_KEYS = {"answer", "claims", "reasoning_claims", "evidence"}
    def __init__(self, environment: QAEnvironment): self.environment = environment

    def verify(self, sample: dict) -> VerificationResult:
        sample_id = sample.get("sample_id", "UNKNOWN")
        try: response = json.loads(sample.get("generated_answer", ""))
        except (TypeError, json.JSONDecodeError):
            return self._result(sample_id, "FAIL", {"format": False}, ["generated_answer không phải JSON hợp lệ."], [], "Sai định dạng đầu ra.")
        if not isinstance(response, dict) or not self.REQUIRED_KEYS.issubset(response):
            return self._result(sample_id, "FAIL", {"format": False}, ["Thiếu trường bắt buộc của câu trả lời có cấu trúc."], [], "Không thể kiểm chứng vì schema không hợp lệ.")
        checks, errors, warnings = {"format": True}, [], []
        claims = response["claims"]
        reasoning = response["reasoning_claims"]
        evidence = response["evidence"]
        answer = response["answer"]
        collection_fields = {"claims": claims, "reasoning_claims": reasoning, "evidence": evidence}
        invalid_collections = [name for name, value in collection_fields.items() if not isinstance(value, list)]
        if invalid_collections:
            return self._result(sample_id, "FAIL", {**checks, "collection_types": False}, [f"Trường phải là list: {', '.join(invalid_collections)}."], [], "Schema collection không hợp lệ.")
        checks["collection_types"] = True
        required = sample.get("metadata", {}).get("required_fact_ids", [])
        if not required:
            return self._result(sample_id, "UNCERTAIN", {**checks, "task_spec": False}, [], ["Thiếu ràng buộc nguồn cho câu hỏi."], "Không đủ thông tin để kết luận.")
        if not isinstance(answer, str) or not answer.strip():
            return self._result(sample_id, "FAIL", {**checks, "answer_present": False}, ["Trường answer trống hoặc không phải chuỗi."], [], "Không có câu trả lời có thể đọc được.")
        normal_answer = answer.lower().replace(".", "").replace(",", "")
        required_tokens = sample.get("metadata", {}).get("answer_tokens", [])
        missing_tokens = [token for token in required_tokens if token.lower().replace(".", "").replace(",", "") not in normal_answer]
        checks["answer_content"] = not missing_tokens
        if missing_tokens: errors.append(f"Answer không nêu đủ nội dung bắt buộc: {', '.join(missing_tokens)}.")
        if sample.get("category") == "numerical":
            expected_numbers = {str(self.environment.facts[fid].value) for fid in required if self.environment.facts[fid].type == "number"}
            observed_numbers = {re.sub(r"[,.\s]", "", match) for match in re.findall(r"-?\d[\d,.\s]*", answer)}
            invalid_numbers = sorted(observed_numbers - expected_numbers)
            checks["numerical_consistency"] = not invalid_numbers
            if invalid_numbers: errors.append(f"Answer chứa giá trị số mâu thuẫn: {', '.join(invalid_numbers)}.")
        claim_schema_errors = self._claim_schema_errors(claims + reasoning)
        if claim_schema_errors:
            return self._result(sample_id, "FAIL", {**checks, "claim_schema": False}, claim_schema_errors, [], "Schema claim không hợp lệ.")
        for claim in claims + reasoning:
            claim["fact_id"] = claim["fact_id"].strip()
        checks["claim_schema"] = True
        supplied = {x["fact_id"]: x["value"] for x in claims}
        checks["required_claims_present"] = all(fid in supplied for fid in required)
        if not checks["required_claims_present"]: errors.append("Thiếu claim bắt buộc cho câu hỏi.")
        all_claims = claims + reasoning
        unknown = [x["fact_id"] for x in all_claims if x["fact_id"] not in self.environment.facts]
        known_claims = [x for x in all_claims if x["fact_id"] in self.environment.facts]
        checks["known_facts"] = not unknown
        # reasoning_claims are assertions too: do not allow a correct-but-irrelevant
        # assertion to bypass the unsupported-claim or evidence checks.
        extras = [x["fact_id"] for x in known_claims if x["fact_id"] not in required]
        checks["no_unsupported_claims"] = not extras
        if extras: errors.append(f"Có claim bổ sung không cần thiết/không được yêu cầu: {', '.join(extras)}.")
        mismatches = [x["fact_id"] for x in known_claims if not self._value_matches_fact(x["value"], self.environment.facts[x["fact_id"]])]
        checks["source_consistency"] = not mismatches
        if mismatches: errors.append(f"Giá trị mâu thuẫn tài liệu nguồn: {', '.join(mismatches)}.")
        invalid_evidence = [e for e in evidence if not isinstance(e, str) or not self.environment.resolve_evidence(e)]
        checks["valid_evidence_ids"] = not invalid_evidence
        if invalid_evidence: errors.append("Evidence ID không hợp lệ.")
        covered = {fact.id for e in evidence if isinstance(e, str) for fact in self.environment.resolve_evidence(e)}
        asserted_fact_ids = {x["fact_id"] for x in known_claims}
        missing_support = sorted(asserted_fact_ids - covered)
        checks["evidence_complete"] = not missing_support
        if missing_support: errors.append(f"Thiếu evidence hỗ trợ: {', '.join(missing_support)}.")
        if errors:
            return self._result(sample_id, "FAIL", checks, errors, warnings, "; ".join(errors))
        if unknown:
            warnings.append(f"Không có fact nguồn: {', '.join(unknown)}.")
            return self._result(sample_id, "UNCERTAIN", checks, [], warnings, "Có claim ngoài phạm vi tài liệu nguồn nhưng không có lỗi xác định khác.")
        return self._result(sample_id, "PASS", checks, [], warnings, "Tất cả claim bắt buộc, evidence và giá trị đều nhất quán với tài liệu nguồn.")

    @staticmethod
    def _result(sample_id, status, checks, errors, warnings, reason):
        return VerificationResult(sample_id, status, checks, errors, warnings, reason)

    @staticmethod
    def _value_matches_fact(value, fact) -> bool:
        """Compare values with source-declared type; Python's bool/int equality is unsafe."""
        if fact.type == "boolean":
            return type(value) is bool and value == fact.value
        if fact.type == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool) and value == fact.value
        return isinstance(value, str) and value == fact.value

    @staticmethod
    def _claim_schema_errors(claims: list[object]) -> list[str]:
        errors = []
        for index, claim in enumerate(claims):
            label = f"Claim tại vị trí {index}"
            if not isinstance(claim, dict):
                errors.append(f"{label} phải là dictionary.")
                continue
            if "fact_id" not in claim:
                errors.append(f"{label} thiếu fact_id.")
            if "value" not in claim:
                errors.append(f"{label} thiếu value.")
            if "fact_id" in claim and (not isinstance(claim["fact_id"], str) or not claim["fact_id"].strip()):
                errors.append(f"{label} có fact_id không phải chuỗi không rỗng.")
        return errors
