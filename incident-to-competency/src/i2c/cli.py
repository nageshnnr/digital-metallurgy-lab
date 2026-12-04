"""Command line entry point.

  i2c run --transcript data/sample/transcript_synthetic.txt --furnace-log demo
  i2c run --audio voice_note.mp4 --model-dir models/sherpa-onnx-whisper-turbo
"""
from __future__ import annotations

import argparse
import json
from datetime import date
from pathlib import Path

import pandas as pd

from . import competency, extract, report, timeline, tracker, training


def run(args: argparse.Namespace) -> dict:
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    case = args.case_id or f"INC-{date.today():%Y%m%d}-01"

    if args.audio:
        from . import transcribe
        segs = transcribe.transcribe(args.audio, args.model_dir, language=args.language)
        text = transcribe.to_text(segs)
        (out / f"{case}_transcript.txt").write_text(text, encoding="utf-8")
    else:
        text = Path(args.transcript).read_text(encoding="utf-8")

    inc = extract.extract(text, engine=args.engine)
    gaps = competency.tag_competencies(inc)
    (out / f"{case}_incident.json").write_text(
        json.dumps({"incident": inc.to_dict(), "competency_gaps": [g.__dict__ for g in gaps]},
                   ensure_ascii=False, indent=2), encoding="utf-8")

    (out / f"{case}_micro_module.md").write_text(training.build_module(inc, gaps, case), encoding="utf-8")
    n_q = training.write_mcq_csv(gaps, out / f"{case}_mcq_bank.csv")

    summary, chart = None, None
    if args.furnace_log:
        df = timeline.synthetic_log() if args.furnace_log == "demo" else pd.read_csv(args.furnace_log)
        if args.furnace_log == "demo":
            df.to_csv(out / "furnace_log_synthetic.csv", index=False)
        events, summary = timeline.analyse(df)
        chart = out / f"{case}_timeline.png"
        timeline.plot(df, events, chart)
        (out / f"{case}_timeline_events.txt").write_text(
            "\n".join(f"{e.time:%H:%M:%S}  {e.kind:<17} {e.detail}" for e in events), encoding="utf-8")

    report.write_report(inc, gaps, out / f"{case}_incident_note.docx", case, summary, chart,
                        plant=args.plant, author=args.author)
    rows = tracker.open_case(out / "learning_tracker.csv", case, args.incident_date or f"{date.today()}",
                             "gas-fired reheating furnace", [g.code for g in gaps], args.crews.split(","))
    result = {"case_id": case, "event_type": inc.event_type, "competencies": [g.code for g in gaps],
              "mcqs": n_q, "tracker_rows": rows, "timeline": summary, "output_dir": str(out)}
    print(json.dumps(result, indent=2, default=str))
    return result


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="i2c", description="Incident-to-Competency learning loop")
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="voice/transcript -> note, competencies, module, MCQs, tracker")
    src = r.add_mutually_exclusive_group(required=True)
    src.add_argument("--audio"); src.add_argument("--transcript")
    r.add_argument("--model-dir", default="models/sherpa-onnx-whisper-turbo")
    r.add_argument("--language", default="hi")
    r.add_argument("--engine", choices=["rules", "anthropic"], default=None)
    r.add_argument("--furnace-log", help="CSV path, or 'demo' for a synthetic log")
    r.add_argument("--case-id"); r.add_argument("--incident-date")
    r.add_argument("--plant", default=""); r.add_argument("--author", default="")
    r.add_argument("--crews", default="Shift A,Shift B,Shift C")
    r.add_argument("--out", default="output")
    m = sub.add_parser("metrics", help="learning-loop metrics from the tracker CSV")
    m.add_argument("--tracker", default="output/learning_tracker.csv")
    a = p.parse_args(argv)
    if a.cmd == "run":
        run(a)
    else:
        print(json.dumps(tracker.metrics(a.tracker), indent=2))


if __name__ == "__main__":
    main()
