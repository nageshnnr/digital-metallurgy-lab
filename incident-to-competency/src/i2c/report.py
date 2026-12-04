"""Step 6: write the management note (Word) from the structured record."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, RGBColor

from .competency import CompetencyGap
from .extract import Incident

NAVY = RGBColor(0x1F, 0x3B, 0x57)


def _table(doc, rows, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    for i, r in enumerate(rows):
        for j, v in enumerate(r):
            cell = t.cell(i, j)
            cell.text = str(v)
            for p in cell.paragraphs:
                for run in p.runs:
                    run.font.size = Pt(9.5)
                    run.bold = header and i == 0
    return t


def write_report(incident: Incident, gaps: list[CompetencyGap], path: str | Path, case_id: str,
                 timeline_summary: dict | None = None, chart: str | Path | None = None,
                 plant: str = "", author: str = "") -> None:
    doc = Document()
    st = doc.styles["Normal"]; st.font.name = "Arial"; st.font.size = Pt(11)
    h = doc.add_paragraph(); h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = h.add_run("PRELIMINARY INCIDENT NOTE"); r.bold = True; r.font.size = Pt(16); r.font.color.rgb = NAVY
    sub = doc.add_paragraph(f"{incident.event_type} | {incident.equipment} | Case {case_id}")
    sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    _table(doc, [["Field", "Detail"],
                 ["Plant / unit", plant or "-"],
                 ["Location", incident.location_hint or "-"],
                 ["Activity", incident.activity],
                 ["Injuries", ", ".join(incident.injuries) or "None reported"],
                 ["Burn extent (reported)", ", ".join(f"about {b}%" for b in incident.burn_percentages) or "-"],
                 ["Medical response", "Yes" if incident.medical_response else "Not mentioned"],
                 ["PPE gap mentioned", "Yes" if incident.ppe_gap else "No"],
                 ["Prepared", f"{date.today():%d %b %Y}" + (f" by {author}" if author else "")]])

    doc.add_heading("Sequence of events (as reported)", level=2)
    for s in incident.sequence:
        doc.add_paragraph(s, style="List Number")

    if timeline_summary:
        doc.add_heading("What the furnace data shows", level=2)
        ts = timeline_summary
        doc.add_paragraph(
            f"{ts['ignition_attempts']} ignition attempts, {ts['failed_attempts']} without flame, "
            f"{ts['attempts_without_purge']} made without a purge. Gas flowed with no flame for up to "
            f"{ts['longest_gas_without_flame_s']} s (about {ts['total_unburnt_gas_nm3']} Nm3 unburnt). "
            f"Peak furnace pressure {ts['peak_pressure_pa']:.0f} Pa.")
        if chart and Path(chart).exists():
            doc.add_picture(str(chart), width=Pt(430))

    doc.add_heading("Competency gaps behind the event", level=2)
    _table(doc, [["TCF code", "Competency", "Match", "Evidence heard"]] +
           [[g.code, g.title, f"{g.score:.0%}", ", ".join(g.evidence)] for g in gaps])

    doc.add_heading("Learning loop", level=2)
    roles = sorted({r for g in gaps for r in g.job_roles})
    doc.add_paragraph(f"A micro-module and MCQ test for {len(gaps)} competencies has been drafted for: "
                      f"{', '.join(roles)}. Release after SME validation; close the case when crews "
                      "on the same equipment family pass the test and are signed off on the job.")

    doc.add_heading("Open points to confirm", level=2)
    for q in incident.open_questions:
        doc.add_paragraph(q, style="List Bullet")
    note = doc.add_paragraph("Auto-drafted from a voice report. Facts must be verified before circulation; "
                             "the formal root-cause analysis rests with the plant.")
    note.runs[0].italic = True
    doc.save(str(path))
