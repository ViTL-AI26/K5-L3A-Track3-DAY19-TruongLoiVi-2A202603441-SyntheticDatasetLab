import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.environment import QAEnvironment
ROOT = Path(__file__).parents[1]
class EnvironmentTests(unittest.TestCase):
 def setUp(self): self.env = QAEnvironment(ROOT / "data/source_documents")
 def test_documents_and_facts_load(self): self.assertGreaterEqual(len(self.env.documents), 4); self.assertIn("retake.fee_vnd", self.env.facts)
 def test_evidence_lookup(self): self.assertEqual(self.env.resolve_evidence("RET-2026-03#retake")[0].id, "retake.maximum_attempts")
 def test_missing_evidence_returns_empty(self): self.assertEqual(self.env.resolve_evidence("MISSING#none"), [])
 def test_every_generator_evidence_reference_resolves(self):
  from synthetic_qa.generator import SyntheticQAGenerator
  for sample in SyntheticQAGenerator(self.env, 19).generate(5):
   for evidence_id in sample["evidence"]: self.assertTrue(self.env.resolve_evidence(evidence_id), evidence_id)
