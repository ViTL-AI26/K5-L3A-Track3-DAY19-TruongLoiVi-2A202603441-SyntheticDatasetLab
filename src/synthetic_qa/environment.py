"""Read-only evidence environment backed by fictional, versioned policy documents."""
from __future__ import annotations
from dataclasses import dataclass
from pathlib import Path
import json

@dataclass(frozen=True)
class Fact:
    id: str
    value: object
    type: str
    document_id: str
    section_id: str

@dataclass(frozen=True)
class SourceDocument:
    document_id: str
    title: str
    version: str
    source_reference: str
    sections: list[dict]

class QAEnvironment:
    """Loads policy evidence. It never treats a generated answer as a source."""
    def __init__(self, source_dir: str | Path):
        self.source_dir = Path(source_dir)
        self.documents = self._load_documents()
        self.facts = self._index_facts()

    def _load_documents(self) -> dict[str, SourceDocument]:
        loaded: dict[str, SourceDocument] = {}
        for path in sorted(self.source_dir.glob("*.json")):
            for raw in json.loads(path.read_text(encoding="utf-8")):
                doc = SourceDocument(**raw)
                if doc.document_id in loaded:
                    raise ValueError(f"Duplicate document ID: {doc.document_id}")
                loaded[doc.document_id] = doc
        if not loaded:
            raise ValueError("No source documents found")
        return loaded

    def _index_facts(self) -> dict[str, Fact]:
        facts: dict[str, Fact] = {}
        for doc in self.documents.values():
            for section in doc.sections:
                for raw in section.get("facts", []):
                    fact = Fact(**raw, document_id=doc.document_id, section_id=section["section_id"])
                    if fact.id in facts:
                        raise ValueError(f"Duplicate fact ID: {fact.id}")
                    facts[fact.id] = fact
        return facts

    def evidence_id(self, fact_id: str) -> str:
        fact = self.facts[fact_id]
        return f"{fact.document_id}#{fact.section_id}"

    def resolve_evidence(self, evidence_id: str) -> list[Fact]:
        if "#" not in evidence_id:
            return []
        document_id, section_id = evidence_id.split("#", 1)
        return [f for f in self.facts.values() if f.document_id == document_id and f.section_id == section_id]

    def context_for(self, fact_ids: list[str]) -> str:
        sections = []
        seen = set()
        for fact_id in fact_ids:
            fact = self.facts[fact_id]
            key = (fact.document_id, fact.section_id)
            if key not in seen:
                seen.add(key)
                section = next(s for s in self.documents[fact.document_id].sections if s["section_id"] == fact.section_id)
                sections.append(f"[{self.evidence_id(fact_id)}] {section['content']}")
        return "\n".join(sections)
