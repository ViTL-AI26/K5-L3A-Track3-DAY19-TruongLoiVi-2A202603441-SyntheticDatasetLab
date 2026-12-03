import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.environment import QAEnvironment
from synthetic_qa.generator import SyntheticQAGenerator
from synthetic_qa.verifier import DeterministicVerifier
from synthetic_qa.adversarial import build_adversarial_cases, run_adversarial
ROOT=Path(__file__).parents[1]
class AdversarialTests(unittest.TestCase):
 def test_all_adversarial_cases_match_labels(self):
  env=QAEnvironment(ROOT / "data/source_documents"); out=run_adversarial(build_adversarial_cases(SyntheticQAGenerator(env)), DeterministicVerifier(env)); self.assertEqual(len(out),10); self.assertTrue(all(x["matched"] for x in out))
