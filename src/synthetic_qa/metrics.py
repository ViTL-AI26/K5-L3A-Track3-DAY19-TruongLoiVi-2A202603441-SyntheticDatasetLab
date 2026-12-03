"""Metrics derived from stored outputs, with explicit UNCERTAIN treatment."""
from __future__ import annotations
from collections import Counter

def dataset_metrics(samples, results):
    statuses = Counter(r["status"] for r in results)
    total = len(samples)
    # Measure duplicates from question content, not generation bookkeeping.
    questions = [s["question"].strip().casefold() for s in samples]
    return {"total_generated_samples": total, "PASS_count": statuses["PASS"], "FAIL_count": statuses["FAIL"], "UNCERTAIN_count": statuses["UNCERTAIN"], "acceptance_rate": statuses["PASS"] / total if total else None, "rejection_rate": statuses["FAIL"] / total if total else None, "uncertain_rate": statuses["UNCERTAIN"] / total if total else None, "category_distribution": dict(Counter(s["category"] for s in samples)), "duplicate_rate": 1 - len(set(questions)) / total if total else None}

def verifier_metrics(adversarial_results):
    # Positive means expected/actual PASS. Binary precision/recall are reported only
    # for resolved decisions, while coverage and decision_accuracy expose abstentions.
    expected_binary = [r for r in adversarial_results if r["expected_verifier_status"] in {"PASS", "FAIL"}]
    eligible = [r for r in expected_binary if r["actual_verifier_status"] in {"PASS", "FAIL"}]
    tp = sum(r["expected_verifier_status"] == "PASS" and r["actual_verifier_status"] == "PASS" for r in eligible)
    fp = sum(r["expected_verifier_status"] == "FAIL" and r["actual_verifier_status"] == "PASS" for r in eligible)
    fn = sum(r["expected_verifier_status"] == "PASS" and r["actual_verifier_status"] == "FAIL" for r in eligible)
    tn = sum(r["expected_verifier_status"] == "FAIL" and r["actual_verifier_status"] == "FAIL" for r in eligible)
    precision = tp / (tp + fp) if tp + fp else None; recall = tp / (tp + fn) if tp + fn else None
    resolved_accuracy = (tp + tn) / len(eligible) if eligible else None
    exact_binary_decisions = sum(r["expected_verifier_status"] == r["actual_verifier_status"] for r in expected_binary)
    return {"positive_class": "PASS", "uncertain_handling": "UNCERTAIN bị loại khỏi confusion matrix; coverage và decision_accuracy báo riêng mọi abstention trên nhãn nhị phân.", "expected_binary_cases": len(expected_binary), "evaluated_cases": len(eligible), "excluded_uncertain_cases": len(expected_binary) - len(eligible), "coverage": len(eligible) / len(expected_binary) if expected_binary else None, "decision_accuracy": exact_binary_decisions / len(expected_binary) if expected_binary else None, "accuracy": resolved_accuracy, "precision": precision, "recall": recall, "f1_score": 2 * precision * recall / (precision + recall) if precision is not None and recall is not None and precision + recall else None, "false_acceptance_rate": fp / (fp + tn) if fp + tn else None, "false_rejection_rate": fn / (fn + tp) if fn + tp else None, "confusion_matrix": {"TP": tp, "FP": fp, "FN": fn, "TN": tn}}
