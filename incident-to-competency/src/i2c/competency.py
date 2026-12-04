"""Step 3: incident -> failed competencies (TCF codes).

Each competency in the TCF taxonomy lists the lexicon signals that point to
it. Score = share of its signals present in the incident, so the ranking is
explainable to an SME: "tagged RHF-OPS-02 because ignition_failure and
gas_accumulation were heard in the report".
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from .extract import ROOT, Incident


@dataclass
class CompetencyGap:
    code: str
    title: str
    score: float
    evidence: list[str]
    job_roles: list[str]


def load_taxonomy(path: str | Path | None = None) -> dict:
    path = Path(path or ROOT / "data/taxonomy/tcf_reheating_furnace.yaml")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def tag_competencies(incident: Incident, taxonomy: dict | None = None, threshold: float = 0.34) -> list[CompetencyGap]:
    tax = taxonomy or load_taxonomy()
    present = set(incident.signals)
    if incident.ppe_gap:
        present.add("ppe_gap")
    gaps = []
    for idx, c in enumerate(tax["competencies"]):
        sig = c["signals"]
        hit = [s for s in sig if s in present]
        score = len(hit) / len(sig)
        if score >= threshold:
            gaps.append((idx, CompetencyGap(c["code"], c["title"], round(score, 2), hit, c["job_roles"])))
    return [g for _, g in sorted(gaps, key=lambda x: (-x[1].score, x[0]))]
