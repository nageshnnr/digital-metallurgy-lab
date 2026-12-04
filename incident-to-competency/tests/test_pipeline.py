from datetime import date
from pathlib import Path

from i2c import competency, extract, timeline, tracker, training
from i2c.transcribe import clean_loops, repetition_quality

SAMPLE = Path(__file__).resolve().parents[1] / "data/sample/transcript_synthetic.txt"


def test_extract_finds_delayed_ignition():
    inc = extract.extract_rules(SAMPLE.read_text(encoding="utf-8"))
    assert inc.event_type == "Delayed ignition - flame flash-out"
    assert inc.burn_percentages == [8, 4]
    assert inc.ppe_gap and inc.medical_response
    assert "Was the furnace purged after the failed ignition?" in inc.open_questions


def test_competency_tags_purging_and_lightup():
    inc = extract.extract_rules(SAMPLE.read_text(encoding="utf-8"))
    codes = [g.code for g in competency.tag_competencies(inc)]
    for c in ("RHF-OPS-01", "RHF-OPS-02", "RHF-SAF-02", "RHF-SAF-03"):
        assert c in codes


def test_mcq_answers_are_valid():
    kb = training.load_knowledge()
    for code, item in kb.items():
        for q in item.get("mcqs", []):
            assert 0 <= q["answer"] < len(q["options"]), (code, q["q"])


def test_timeline_detects_unpurged_retry_and_spike():
    events, s = timeline.analyse(timeline.synthetic_log())
    assert s["ignition_attempts"] == 2
    assert s["failed_attempts"] == 2
    assert s["attempts_without_purge"] >= 1
    assert s["pressure_spikes"] == 1
    assert s["longest_gas_without_flame_s"] >= 60


def test_loop_cleaning():
    looped = "प्लुपिट " * 30
    assert repetition_quality(looped) < 0.2
    assert clean_loops(looped).split().count("प्लुपिट") <= 2


def test_tracker_metrics(tmp_path):
    p = tmp_path / "t.csv"
    tracker.open_case(p, "C1", "2026-01-01", "rhf", ["A", "B"], ["X"])
    m = tracker.metrics(p, today=date(2026, 3, 1))
    assert m["rows"] == 2 and m["closed_pct"] == 0 and m["open_older_than_30d"] == 2
