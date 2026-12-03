import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.environment import QAEnvironment
from synthetic_qa.generator import SyntheticQAGenerator, TEMPLATES
ROOT = Path(__file__).parents[1]
class GeneratorTests(unittest.TestCase):
 def test_schema_and_categories(self):
  rows = SyntheticQAGenerator(QAEnvironment(ROOT / "data/source_documents"), 19).generate(2)
  self.assertEqual({r["category"] for r in rows}, set(TEMPLATES)); self.assertTrue(all({"sample_id","question","context","expected_answer","generated_answer","evidence","metadata"} <= set(r) for r in rows))
 def test_seed_reproducibility(self):
  env = QAEnvironment(ROOT / "data/source_documents"); self.assertEqual(SyntheticQAGenerator(env, 7).generate(1), SyntheticQAGenerator(env, 7).generate(1))
 def test_empty_input(self): self.assertEqual(SyntheticQAGenerator(QAEnvironment(ROOT / "data/source_documents")).generate(0), [])
 def test_question_variants_are_semantically_distinct(self):
  rows = SyntheticQAGenerator(QAEnvironment(ROOT / "data/source_documents"), 19).generate(5)
  self.assertEqual(len({r["question"] for r in rows}), 25)
