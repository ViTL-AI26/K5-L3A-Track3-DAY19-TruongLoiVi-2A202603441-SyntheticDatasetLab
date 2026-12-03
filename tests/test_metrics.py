import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.metrics import dataset_metrics, verifier_metrics
class MetricsTests(unittest.TestCase):
 def test_binary_metrics_and_uncertain_exclusion(self):
  rows=[{"expected_verifier_status":"PASS","actual_verifier_status":"PASS"},{"expected_verifier_status":"FAIL","actual_verifier_status":"FAIL"},{"expected_verifier_status":"PASS","actual_verifier_status":"UNCERTAIN"}]
  m=verifier_metrics(rows); self.assertEqual(m["evaluated_cases"],2); self.assertEqual(m["excluded_uncertain_cases"],1); self.assertEqual(m["accuracy"],1)
 def test_abstention_is_visible_in_coverage_and_decision_accuracy(self):
  rows=[{"expected_verifier_status":"PASS","actual_verifier_status":"PASS"},{"expected_verifier_status":"FAIL","actual_verifier_status":"UNCERTAIN"}]
  m=verifier_metrics(rows); self.assertEqual(m["coverage"],0.5); self.assertEqual(m["decision_accuracy"],0.5)
 def test_duplicate_rate_ignores_attempt_bookkeeping(self):
  rows=[{"question":"Same question", "category":"factual", "metadata":{"attempt":0}}, {"question":"Same question", "category":"factual", "metadata":{"attempt":1}}]
  results=[{"status":"PASS"},{"status":"FAIL"}]
  self.assertEqual(dataset_metrics(rows, results)["duplicate_rate"],0.5)
