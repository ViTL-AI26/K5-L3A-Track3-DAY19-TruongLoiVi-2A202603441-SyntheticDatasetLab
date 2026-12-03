import sys, unittest, json
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.environment import QAEnvironment
from synthetic_qa.generator import SyntheticQAGenerator
from synthetic_qa.verifier import DeterministicVerifier
ROOT=Path(__file__).parents[1]
class VerifierTests(unittest.TestCase):
 def setUp(self):
  env=QAEnvironment(ROOT / "data/source_documents"); self.row=SyntheticQAGenerator(env,19).generate(1)[0]; self.v=DeterministicVerifier(env)
 def test_correct_answer_passes(self): self.assertEqual(self.v.verify(self.row).status, "PASS")
 def test_bad_json_fails(self): self.row["generated_answer"]="not json"; self.assertEqual(self.v.verify(self.row).status, "FAIL")
 def test_missing_evidence_fails(self):
  a=json.loads(self.row["generated_answer"]); a["evidence"]=[]; self.row["generated_answer"]=json.dumps(a); self.assertEqual(self.v.verify(self.row).status,"FAIL")
 def test_unknown_claim_uncertain(self):
  a=json.loads(self.row["generated_answer"]); a["claims"].append({"fact_id":"no.fact","value":1}); self.row["generated_answer"]=json.dumps(a); self.assertEqual(self.v.verify(self.row).status,"UNCERTAIN")
 def test_unsupported_reasoning_claim_fails(self):
  a=json.loads(self.row["generated_answer"]); a["reasoning_claims"]=[{"fact_id":"grading.passing_mark","value":50}]; self.row["generated_answer"]=json.dumps(a); result=self.v.verify(self.row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["no_unsupported_claims"])
 def test_reasoning_claim_without_evidence_fails(self):
  a=json.loads(self.row["generated_answer"]); a["reasoning_claims"]=[{"fact_id":"grading.passing_mark","value":50}]; self.row["generated_answer"]=json.dumps(a); result=self.v.verify(self.row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["evidence_complete"])
 def test_conflicting_free_text_number_fails(self):
  row=next(r for r in SyntheticQAGenerator(self.v.environment,19).generate(1) if r["category"]=="numerical")
  a=json.loads(row["generated_answer"]); a.update(answer="The fee is 250000 VND, not 300000 VND."); a["claims"]=[{"fact_id":"retake.fee_vnd","value":250000}]; a["evidence"]=["RET-2026-03#retake"]; row["generated_answer"]=json.dumps(a); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["numerical_consistency"])
 def test_collection_payload_types_fail_without_crash(self):
  for field, invalid in [("claims", {}), ("reasoning_claims", "[]"), ("evidence", None)]:
   with self.subTest(field=field):
    row=dict(self.row); answer=json.loads(row["generated_answer"]); answer[field]=invalid; row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["collection_types"])
 def test_bad_collection_precedes_missing_task_spec(self):
  row=dict(self.row); row["metadata"]={}; answer=json.loads(row["generated_answer"]); answer["claims"]={}; row["generated_answer"]=json.dumps(answer); self.assertEqual(self.v.verify(row).status,"FAIL")
 def test_bool_is_not_accepted_as_number(self):
  row=next(r for r in SyntheticQAGenerator(self.v.environment,19).generate(1) if r["category"]=="numerical")
  answer=json.loads(row["generated_answer"]); answer["claims"]=[{"fact_id":"retake.fee_vnd","value":True}]; answer["evidence"]=["RET-2026-03#retake"]; row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["source_consistency"])
 def test_int_is_not_accepted_as_boolean(self):
  row=next(r for r in SyntheticQAGenerator(self.v.environment,19).generate(1) if r["category"]=="conditional")
  answer=json.loads(row["generated_answer"]); answer["claims"]=[{"fact_id":"eligibility.minimum_credits","value":12},{"fact_id":"eligibility.no_active_hold","value":1}]; answer["evidence"]=["REG-2026-01#eligibility"]; row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["source_consistency"])
 def test_negative_free_text_number_fails(self):
  row=next(r for r in SyntheticQAGenerator(self.v.environment,19).generate(1) if r["category"]=="numerical")
  answer=json.loads(row["generated_answer"]); answer.update(answer="The fee is -250000 VND.", claims=[{"fact_id":"retake.fee_vnd","value":250000}], evidence=["RET-2026-03#retake"]); row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["numerical_consistency"])
 def _assert_invalid_fact_id_fails(self, value):
  row=dict(self.row); answer=json.loads(row["generated_answer"]); answer["claims"]=[{"fact_id":value,"value":"written warning and incident report"}]; row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["claim_schema"])
 def test_fact_id_list_fails(self): self._assert_invalid_fact_id_fails([])
 def test_fact_id_dict_fails(self): self._assert_invalid_fact_id_fails({})
 def test_fact_id_null_fails(self): self._assert_invalid_fact_id_fails(None)
 def test_fact_id_number_fails(self): self._assert_invalid_fact_id_fails(123)
 def test_fact_id_boolean_fails(self): self._assert_invalid_fact_id_fails(True)
 def test_fact_id_empty_string_fails(self): self._assert_invalid_fact_id_fails("")
 def test_fact_id_whitespace_fails(self): self._assert_invalid_fact_id_fails("   ")
 def test_claim_missing_fact_id_fails(self):
  row=dict(self.row); answer=json.loads(row["generated_answer"]); answer["claims"]=[{"value":"written warning and incident report"}]; row["generated_answer"]=json.dumps(answer); self.assertEqual(self.v.verify(row).status,"FAIL")
 def test_claim_not_dictionary_fails(self):
  row=dict(self.row); answer=json.loads(row["generated_answer"]); answer["claims"]=["not a claim"]; row["generated_answer"]=json.dumps(answer); self.assertEqual(self.v.verify(row).status,"FAIL")
 def test_missing_required_claim_plus_unknown_fact_fails(self):
  row=dict(self.row); answer=json.loads(row["generated_answer"]); answer["claims"]=[{"fact_id":"unknown.policy","value":"unknown"}]; row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["required_claims_present"])
 def test_wrong_numerical_answer_plus_unknown_fact_fails(self):
  row=next(r for r in SyntheticQAGenerator(self.v.environment,19).generate(1) if r["category"]=="numerical")
  answer=json.loads(row["generated_answer"]); answer.update(answer="999", claims=[{"fact_id":"retake.fee_vnd","value":250000},{"fact_id":"unknown.policy","value":"unknown"}], evidence=["RET-2026-03#retake"]); row["generated_answer"]=json.dumps(answer); result=self.v.verify(row); self.assertEqual(result.status,"FAIL"); self.assertFalse(result.checks["answer_content"])
 def test_known_claim_plus_unknown_fact_is_uncertain(self):
  row=dict(self.row); answer=json.loads(row["generated_answer"]); answer["claims"].append({"fact_id":"unknown.policy","value":"unknown"}); row["generated_answer"]=json.dumps(answer); self.assertEqual(self.v.verify(row).status,"UNCERTAIN")
 def test_unknown_fact_alone_is_uncertain(self):
  row=dict(self.row); row["metadata"]={**row["metadata"], "required_fact_ids":["unknown.policy"]}; answer=json.loads(row["generated_answer"]); answer["claims"]=[{"fact_id":"unknown.policy","value":"unknown"}]; row["generated_answer"]=json.dumps(answer); self.assertEqual(self.v.verify(row).status,"UNCERTAIN")
