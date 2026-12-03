"""Seeded rule-based question and answer generator; no network or paid model required."""
from __future__ import annotations
import json, random, copy
from collections import Counter
from .environment import QAEnvironment

TEMPLATES = {
 "factual": ("What consequence follows when a candidate uses an unauthorized phone during an examination?", ["violation.phone_consequence"]),
 "numerical": ("What is the retake fee in VND?", ["retake.fee_vnd"]),
 "procedural": ("What must a candidate do before a 09:00 regular examination?", ["procedure.arrival_minutes", "procedure.id_required", "schedule.regular_start"]),
 "conditional": ("Is a student with 12 completed credits and no active disciplinary hold eligible?", ["eligibility.minimum_credits", "eligibility.no_active_hold"]),
 "multi-hop": ("By what date must an eligible student complete registration, and what eligibility conditions apply?", ["registration.closes", "eligibility.minimum_credits", "eligibility.no_active_hold"]),
}

QUESTION_VARIANTS = {
 "factual": ["What consequence follows when a candidate uses an unauthorized phone during an examination?", "Under the conduct policy, what happens if a phone is used without authorization?", "State the documented outcome for unauthorized phone use in an exam.", "Which conduct consequence is assigned to a candidate using an unauthorized phone?", "What does the policy require after unauthorized phone use during an examination?"],
 "numerical": ["What is the retake fee in VND?", "How many VND does one retake attempt cost?", "State the monetary fee charged for each retake.", "What amount must an eligible student pay for a retake?", "According to the retake policy, give the fee in VND."],
 "procedural": ["What must a candidate do before a 09:00 regular examination?", "Describe the arrival and identification requirements for the regular session.", "For a 09:00 exam, when should a candidate arrive and what must they present?", "State the required pre-exam arrival time and document.", "What two procedural actions are required before the regular examination starts?"],
 "conditional": ["Is a student with 12 completed credits and no active disciplinary hold eligible?", "Does completing 12 credits with no active hold satisfy eligibility?", "Determine eligibility for a student meeting both stated conditions.", "Can a student with exactly 12 credits and no disciplinary hold register?", "What is the eligibility outcome when both policy conditions are met?"],
 "multi-hop": ["By what date must an eligible student complete registration, and what eligibility conditions apply?", "Combine the registration deadline with the conditions a student must satisfy.", "What deadline and eligibility requirements govern exam registration?", "State both the final registration date and the prerequisites for eligibility.", "Before which date may a qualifying student register, and what makes the student qualify?"]
}

class SyntheticQAGenerator:
    def __init__(self, environment: QAEnvironment, seed: int = 19):
        self.environment, self.seed, self.rng = environment, seed, random.Random(seed)
        self._variation_offset = self.rng.randrange(5)

    def generate(self, per_category: int = 5) -> list[dict]:
        if per_category < 1: return []
        samples, index = [], 1
        for category, (question, fact_ids) in TEMPLATES.items():
            for attempt in range(per_category):
                sample = self._sample(index, category, question, fact_ids, attempt)
                samples.append(sample); index += 1
        self._assert_no_duplicates(samples)
        return samples

    def _sample(self, index, category, question, fact_ids, attempt):
        claims = [{"fact_id": fid, "value": self.environment.facts[fid].value} for fid in fact_ids]
        answer = self._answer_text(category, claims)
        expected = self._answer_text(category, claims)
        answer_tokens = self._answer_tokens(category, claims)
        variant = (index + self.seed) % 7
        generated = {"answer": answer, "claims": copy.deepcopy(claims), "reasoning_claims": [], "evidence": [self.environment.evidence_id(fid) for fid in fact_ids]}
        # Deterministic mixed-quality pool exercises all verifier outcomes.
        if variant == 0: generated["claims"][0]["value"] = self._wrong_value(fact_ids[0])
        elif variant == 1: generated["evidence"] = generated["evidence"][:-1]
        elif variant == 2: generated["claims"].append({"fact_id": "grading.passing_mark", "value": 50})
        elif variant == 3: generated["reasoning_claims"] = [{"fact_id": fact_ids[0], "value": self._wrong_value(fact_ids[0])}]
        elif variant == 4: generated["claims"].append({"fact_id": "unknown.policy", "value": "unknown"})
        variants = QUESTION_VARIANTS[category]
        varied_question = variants[(attempt + self._variation_offset) % len(variants)]
        if attempt >= len(variants): varied_question = f"{varied_question} (Scenario {attempt + 1})"
        return {"sample_id": f"QA_{index:04d}", "question": varied_question, "context": self.environment.context_for(fact_ids), "expected_answer": expected, "generated_answer": json.dumps(generated, ensure_ascii=False, sort_keys=True), "evidence": [self.environment.evidence_id(fid) for fid in fact_ids], "category": category, "metadata": {"seed": self.seed, "attempt": attempt, "required_fact_ids": fact_ids, "answer_tokens": answer_tokens, "source_is_fictional": True}}

    def _answer_text(self, category, claims):
        values = {x["fact_id"]: x["value"] for x in claims}
        if category == "conditional": return "Yes. The student meets the 12-credit and no-active-hold requirements."
        if category == "procedural": return "Arrive 30 minutes before 09:00 and present a student ID card."
        if category == "multi-hop": return "Register by 2026-04-15 after completing at least 12 credits with no active disciplinary hold."
        return str(next(iter(values.values())))

    def _wrong_value(self, fact_id):
        value = self.environment.facts[fact_id].value
        return value + 1 if isinstance(value, int) else "not supported"

    @staticmethod
    def _answer_tokens(category, claims):
        if category == "factual": return ["written warning", "incident report"]
        if category == "numerical": return [str(claims[0]["value"])]
        if category == "procedural": return ["30", "09:00", "id"]
        if category == "conditional": return ["yes", "12", "no active"]
        return ["2026-04-15", "12", "no active"]

    @staticmethod
    def _assert_no_duplicates(samples):
        questions = [s["question"] for s in samples]
        if len(questions) != len(set(questions)): raise ValueError("Duplicate generated sample")

    @staticmethod
    def category_distribution(samples): return dict(Counter(s["category"] for s in samples))
