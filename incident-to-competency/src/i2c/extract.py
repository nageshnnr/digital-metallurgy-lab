"""Step 2: transcript -> structured incident record.

Two engines:
  * rules  (default, offline): shop-floor lexicon + regex. Transparent and
           auditable; every field says which words triggered it.
  * llm    (optional): any chat model through an OpenAI-compatible or
           Anthropic endpoint, given the same lexicon hits as hints. Set
           I2C_LLM=anthropic and ANTHROPIC_API_KEY to use it.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import asdict, dataclass, field
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]


@dataclass
class Incident:
    equipment: str = "unknown"
    location_hint: str = ""
    activity: str = "unknown"
    event_type: str = "unknown"
    injuries: list[str] = field(default_factory=list)
    burn_percentages: list[int] = field(default_factory=list)
    medical_response: bool = False
    ppe_gap: bool = False
    signals: dict[str, list[str]] = field(default_factory=dict)  # signal -> matched words
    sequence: list[str] = field(default_factory=list)
    open_questions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)


def load_lexicon(path: str | Path | None = None) -> dict[str, list[str]]:
    path = Path(path or ROOT / "data/lexicon/steel_hinglish.yaml")
    return yaml.safe_load(path.read_text(encoding="utf-8"))["signals"]


def find_signals(text: str, lexicon: dict[str, list[str]]) -> dict[str, list[str]]:
    low = text.lower()
    hits: dict[str, list[str]] = {}
    for sig, words in lexicon.items():
        found = sorted({w for w in words if str(w).lower() in low})
        if found:
            hits[sig] = found
    return hits


def _burns(text: str) -> list[int]:
    vals = [int(x) for x in re.findall(r"(\d{1,2})\s*(?:%|percent|प्रतिशत|परसेंट)", text)]
    return sorted({v for v in vals if 0 < v <= 100}, reverse=True)


SEQUENCE_RULES = [
    ("light_up", "Furnace burner light-up / charging was in progress"),
    ("ignition_failure", "Burner did not ignite on the normal (pulpit) attempt"),
    ("manual_ignition", "Crew prepared manual ignition (torch / jute)"),
    ("door_opening", "Furnace door was opened"),
    ("gas_accumulation", "Unburnt gas had collected inside the furnace"),
    ("positive_pressure", "Sudden ignition created positive pressure"),
    ("flame_out_door", "Flame came out of the furnace opening"),
    ("burn_injury", "Persons near the opening were injured"),
    ("medical_response", "Injured persons were taken for medical treatment"),
]


def extract_rules(text: str, lexicon: dict[str, list[str]] | None = None) -> Incident:
    lex = lexicon or load_lexicon()
    s = find_signals(text, lex)
    inc = Incident(signals=s)
    if "furnace" in s or "burner" in s:
        inc.equipment = "Reheating furnace (gas-fired)"
    if "discharge_area" in s:
        inc.location_hint = "Discharge end"
    if "ignition_failure" in s or "light_up" in s:
        inc.activity = "Burner light-up / re-ignition"
    elif "charging" in s:
        inc.activity = "Furnace charging"
    if "flame_out_door" in s and ("gas_accumulation" in s or "ignition_failure" in s):
        inc.event_type = "Delayed ignition - flame flash-out"
    elif "flame_out_door" in s:
        inc.event_type = "Fire / flame exposure"
    inc.burn_percentages = _burns(text)
    if "burn_injury" in s:
        inc.injuries.append("Burn / flame injury")
    if "हाथ" in text or "hand" in text.lower():
        inc.injuries.append("Hand injury (abrasion or burn)")
    inc.medical_response = "medical_response" in s
    inc.ppe_gap = "ppe_gap" in s
    inc.sequence = [desc for sig, desc in SEQUENCE_RULES if sig in s]
    if "purge" not in s and "ignition_failure" in s:
        inc.open_questions.append("Was the furnace purged after the failed ignition?")
    inc.open_questions += [
        "Exact time and shift (from shift log / furnace data)",
        "Fuel gas type and burner involved",
        "Confirm injury details with the medical report",
    ]
    return inc


LLM_PROMPT = """You are a steel plant safety engineer. From the shop-floor transcript
(Hindi/English mix, speech-to-text errors likely) return JSON with keys:
equipment, location_hint, activity, event_type, injuries (list), burn_percentages (list of int),
medical_response (bool), ppe_gap (bool), sequence (ordered list of short English sentences),
open_questions (list). Do not invent facts; put anything unclear in open_questions.
Lexicon hits found by a rule engine (hints): {hints}
Transcript:
{text}"""


def extract_llm(text: str, lexicon: dict[str, list[str]] | None = None) -> Incident:
    import urllib.request

    lex = lexicon or load_lexicon()
    hints = find_signals(text, lex)
    body = {
        "model": os.environ.get("I2C_MODEL", "claude-sonnet-5-5"),
        "max_tokens": 2000,
        "messages": [{"role": "user", "content": LLM_PROMPT.format(hints=json.dumps(hints, ensure_ascii=False), text=text)}],
    }
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages", data=json.dumps(body).encode(),
        headers={"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01",
                 "content-type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        out = json.loads(r.read())["content"][0]["text"]
    data = json.loads(out[out.find("{"): out.rfind("}") + 1])
    inc = Incident(**{k: v for k, v in data.items() if k in Incident.__dataclass_fields__})
    inc.signals = hints
    return inc


def extract(text: str, engine: str | None = None) -> Incident:
    engine = engine or os.environ.get("I2C_LLM", "rules")
    return extract_llm(text) if engine == "anthropic" else extract_rules(text)
