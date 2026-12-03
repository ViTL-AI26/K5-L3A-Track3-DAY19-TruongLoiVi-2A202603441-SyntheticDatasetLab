#!/usr/bin/env python3
import argparse, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT / "src"))
from synthetic_qa.pipeline import run_pipeline
parser = argparse.ArgumentParser(description="Chạy pipeline Synthetic QA Dataset Lab.")
parser.add_argument("--seed", type=int, default=19); parser.add_argument("--per-category", type=int, default=5)
args = parser.parse_args(); outcome = run_pipeline(ROOT, args.seed, args.per_category)
print(f"Đã tạo {outcome['dataset_metrics']['total_generated_samples']} mẫu | PASS={outcome['dataset_metrics']['PASS_count']} FAIL={outcome['dataset_metrics']['FAIL_count']} UNCERTAIN={outcome['dataset_metrics']['UNCERTAIN_count']}")
