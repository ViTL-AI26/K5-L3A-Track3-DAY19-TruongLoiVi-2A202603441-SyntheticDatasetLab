"""End-to-end pipeline preserving generated, accepted, rejected, and review records."""
from __future__ import annotations
from pathlib import Path
from .adversarial import build_adversarial_cases, run_adversarial
from .environment import QAEnvironment
from .exporter import write_csv, write_json, write_jsonl
from .generator import SyntheticQAGenerator
from .metrics import dataset_metrics, verifier_metrics
from .verifier import DeterministicVerifier

def run_pipeline(root: str | Path, seed: int = 19, per_category: int = 5):
    root = Path(root); env = QAEnvironment(root / "data/source_documents"); generator = SyntheticQAGenerator(env, seed); verifier = DeterministicVerifier(env)
    samples = generator.generate(per_category); results = [verifier.verify(s).to_dict() for s in samples]
    joined = [{**s, "verification": r} for s, r in zip(samples, results)]
    buckets = {"accepted": [x for x in joined if x["verification"]["status"] == "PASS"], "rejected": [x for x in joined if x["verification"]["status"] == "FAIL"], "review": [x for x in joined if x["verification"]["status"] == "UNCERTAIN"]}
    write_jsonl(root / "data/generated/samples.jsonl", joined); write_csv(root / "data/generated/samples.csv", _flat_rows(joined))
    for name, rows in buckets.items(): write_jsonl(root / f"data/{name}/{name}.jsonl", rows); write_csv(root / f"data/{name}/{name}.csv", _flat_rows(rows))
    adversarial = run_adversarial(build_adversarial_cases(generator), verifier)
    write_json(root / "data/adversarial/adversarial_results.json", adversarial)
    d_metrics, v_metrics = dataset_metrics(samples, results), verifier_metrics(adversarial)
    write_json(root / "reports/metrics.json", {"dataset_metrics": d_metrics, "verifier_metrics": v_metrics})
    write_json(root / "reports/evaluation_report.json", {"seed": seed, "dataset_metrics": d_metrics, "verifier_metrics": v_metrics, "adversarial_cases": adversarial})
    _write_markdown_report(root / "reports/evaluation_report.md", seed, d_metrics, v_metrics, adversarial)
    return {"samples": samples, "results": results, "dataset_metrics": d_metrics, "verifier_metrics": v_metrics, "adversarial": adversarial}

def _flat_rows(rows):
    return [{"sample_id": r["sample_id"], "category": r["category"], "status": r["verification"]["status"], "reason": r["verification"]["reason"]} for r in rows]
def _write_markdown_report(path, seed, d, v, adversarial):
    lines = ["# Báo cáo đánh giá thực nghiệm", "", f"Seed tái lập: `{seed}`. Số liệu dưới đây được sinh trực tiếp từ lần chạy pipeline này.", "", "## Thống kê dataset", "", "|Chỉ số|Giá trị|", "|---|---:|"]
    lines += [f"|{k}|{val}|" for k, val in d.items() if k != "category_distribution"]
    lines += ["", "Phân bố category: `" + str(d["category_distribution"]) + "`.", "", "## Đánh giá verifier đối kháng", "", f"Positive class là `PASS`; {v['uncertain_handling']}", "", "|Chỉ số|Giá trị|", "|---|---:|"]
    lines += [f"|{k}|{val}|" for k, val in v.items() if k not in {"confusion_matrix", "uncertain_handling"}]
    lines += ["", f"Confusion matrix: `{v['confusion_matrix']}`.", "", "## Kết quả red-team", "", "|ID|Kiểu tấn công|Kỳ vọng|Thực tế|Khớp|", "|---|---|---|---|---|"]
    lines += [f"|{x['test_id']}|{x['attack_type']}|{x['expected_verifier_status']}|{x['actual_verifier_status']}|{x['matched']}|" for x in adversarial]
    lines += ["", "Nhận xét: bộ red-team hiện kiểm tra claim có cấu trúc; nó không thể chứng minh sự đúng đắn của diễn giải tự do không được biểu diễn thành claim."]
    Path(path).write_text("\n".join(lines) + "\n", encoding="utf-8")
