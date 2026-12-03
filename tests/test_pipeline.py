import sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))
from synthetic_qa.pipeline import run_pipeline
ROOT=Path(__file__).parents[1]
class PipelineTests(unittest.TestCase):
 def test_end_to_end_exports(self):
  out=run_pipeline(ROOT, seed=22, per_category=1)
  self.assertEqual(out["dataset_metrics"]["total_generated_samples"],5)
  self.assertTrue((ROOT / "data/generated/samples.jsonl").exists())
