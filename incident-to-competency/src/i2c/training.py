"""Step 4: competency gaps -> micro-module + MCQ test, ready for the LMS.

Writes a Markdown micro-module (fits a 10-minute toolbox talk or an
e-Abhigyan / iGoT page) and a CSV question bank in a simple import layout.
All generated content is marked DRAFT until an SME validates it.
"""
from __future__ import annotations

import csv
from pathlib import Path

import yaml

from .competency import CompetencyGap
from .extract import ROOT, Incident


def load_knowledge(path: str | Path | None = None) -> dict:
    path = Path(path or ROOT / "data/knowledge/rhf_knowledge.yaml")
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def build_module(incident: Incident, gaps: list[CompetencyGap], case_id: str, kb: dict | None = None) -> str:
    kb = kb or load_knowledge()
    lines = [f"# Micro-module {case_id}: learning from a real incident", "",
             "> DRAFT - to be validated by SME before release.", "",
             "## What happened (anonymised)", ""]
    lines += [f"{i}. {s}" for i, s in enumerate(incident.sequence, 1)] or ["(sequence not available)"]
    lines += ["", "## Why it matters", "",
              f"Event type: **{incident.event_type}** during **{incident.activity}** "
              f"on **{incident.equipment}**.", "", "## What every crew member must know", ""]
    for g in gaps:
        pts = kb.get(g.code, {}).get("key_points", [])
        if not pts:
            continue
        lines += [f"### {g.code} - {g.title}", ""] + [f"- {p}" for p in pts] + [""]
    lines += ["## Who should take this module", ""]
    roles = sorted({r for g in gaps for r in g.job_roles})
    lines += [f"- {r}" for r in roles] + ["", "## Check your understanding", "",
              f"Take the {len(collect_mcqs(gaps, kb))}-question test in the LMS (pass mark 80%)."]
    return "\n".join(lines) + "\n"


def collect_mcqs(gaps: list[CompetencyGap], kb: dict | None = None) -> list[dict]:
    kb = kb or load_knowledge()
    out = []
    for g in gaps:
        for q in kb.get(g.code, {}).get("mcqs", []):
            out.append({"competency": g.code, **q})
    return out


def write_mcq_csv(gaps: list[CompetencyGap], path: str | Path, kb: dict | None = None) -> int:
    qs = collect_mcqs(gaps, kb)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["competency", "question", "option_a", "option_b", "option_c", "option_d", "correct", "explanation", "status"])
        for q in qs:
            opts = (q["options"] + ["", "", "", ""])[:4]
            w.writerow([q["competency"], q["q"], *opts, "ABCD"[q["answer"]], q["why"], "DRAFT-SME"])
    return len(qs)
