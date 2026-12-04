"""Step 7: close the loop. One CSV row per case x competency x crew.

Status moves: OPEN -> MODULE_RELEASED -> TESTED -> SIGNED_OFF.
The metrics are the ones a management review cares about: how fast an
incident turns into trained, verified people.
"""
from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path

import pandas as pd

FIELDS = ["case_id", "incident_date", "equipment_family", "competency", "crew", "status",
          "module_released", "test_score", "signed_off"]
STATUSES = ["OPEN", "MODULE_RELEASED", "TESTED", "SIGNED_OFF"]


def open_case(path: str | Path, case_id: str, incident_date: str, family: str, competencies: list[str],
              crews: list[str]) -> int:
    path = Path(path)
    new = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, FIELDS)
        if new:
            w.writeheader()
        n = 0
        for c in competencies:
            for crew in crews:
                w.writerow({"case_id": case_id, "incident_date": incident_date, "equipment_family": family,
                            "competency": c, "crew": crew, "status": "OPEN"})
                n += 1
    return n


def metrics(path: str | Path, today: date | None = None) -> dict:
    df = pd.read_csv(path)
    today = today or date.today()
    d0 = pd.to_datetime(df["incident_date"])
    signed = pd.to_datetime(df["signed_off"], errors="coerce")
    done = df["status"] == "SIGNED_OFF"
    days = (signed - d0).dt.days[done]
    return {
        "cases": df["case_id"].nunique(),
        "rows": len(df),
        "closed_pct": round(100 * done.mean(), 1),
        "median_days_incident_to_signoff": float(days.median()) if len(days) else None,
        "mean_test_score": round(float(pd.to_numeric(df["test_score"], errors="coerce").mean()), 1)
        if df["test_score"].notna().any() else None,
        "open_older_than_30d": int(((~done) & ((pd.Timestamp(today) - d0).dt.days > 30)).sum()),
        "by_status": df["status"].value_counts().reindex(STATUSES, fill_value=0).to_dict(),
    }
