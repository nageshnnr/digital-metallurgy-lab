# Incident-to-Competency (i2c)

**A shop-floor voice note goes in. Trained, tested, signed-off people come out.**

Most first reports of an incident in an Indian steel plant never touch a form.
They travel as a two-minute WhatsApp voice note, half Hindi, half English,
full of plant words like *pulpit*, *discharge*, *masaal* and *bloom*. The formal
report comes days later, and the lesson rarely reaches the crews running the
same kind of equipment in other mills.

This project closes that gap. It treats every incident as a **competency
failure to be fixed**, not just a record to be filed.

```
 voice note (Hindi/English)
        |
        v
 [1] transcribe      local Whisper, two-pass, loop clean-up
        v
 [2] extract         shop-floor lexicon -> structured incident record
        v
 [3] tag competency  incident signals -> TCF codes, with evidence
        v
 [4] train           micro-module + MCQ bank, marked DRAFT for SME
        v
 [5] process data    furnace log -> failed ignitions, purge check, pressure spike
        v
 [6] report          Word note for management
        v
 [7] close the loop  tracker: OPEN -> MODULE_RELEASED -> TESTED -> SIGNED_OFF
```

## What is different here

Voice-to-incident-report tools already exist (SafetyCulture, Sitemate, SaidText and
others). Learning platforms exist too. What is missing is the **link between
them**, and the shop-floor language of Indian plants. This project adds:

| Piece | Why it matters |
|---|---|
| **Steel Hinglish lexicon** (`data/lexicon`) | Matches how people talk *and* how speech-to-text misspells it ("इगनाइट नहीं", "परनस", "गेज बर"). |
| **Incident -> TCF competency tagging** | Each tag shows the words that triggered it, so an SME can check it in seconds. |
| **Learning output, not just a report** | A micro-module, an MCQ bank and the job roles who must take it. |
| **Process-data replay** | The furnace's own data shows failed ignitions, skipped purges and the pressure spike, so you don't depend on memory alone. |
| **Closure metric** | Days from incident to people signed off, a leading indicator that management can track. |

## Quick start

```bash
pip install -e ".[dev]"
i2c run --transcript data/sample/transcript_synthetic.txt --furnace-log demo \
        --case-id DEMO-001 --incident-date 2026-01-15 --plant "Demo rolling mill"
i2c metrics --tracker output/learning_tracker.csv
pytest -q
```

Outputs land in `output/`:

| File | What it is |
|---|---|
| `DEMO-001_incident_note.docx` | Management note with sequence, data findings, competency gaps, open points |
| `DEMO-001_incident.json` | Structured record (for a database or dashboard) |
| `DEMO-001_micro_module.md` | 10-minute toolbox talk / LMS page |
| `DEMO-001_mcq_bank.csv` | Question bank, ready to import after SME validation |
| `DEMO-001_timeline.png`, `_events.txt` | Light-up sequence rebuilt from the furnace log |
| `learning_tracker.csv` | One row per case x competency x crew |

Sample outputs from this run are in [`docs/demo/`](docs/demo/).

![Light-up sequence rebuilt from a synthetic furnace log](docs/demo/DEMO-001_timeline.png)

### From real audio

```bash
pip install -e ".[audio]"
# one-time model download (~560 MB)
mkdir -p models && cd models
curl -LO https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-turbo.tar.bz2
tar xjf sherpa-onnx-whisper-turbo.tar.bz2 && cd ..
i2c run --audio voice_note.mp4 --language hi --model-dir models/sherpa-onnx-whisper-turbo
```

The audio is processed on your own machine. Nothing is uploaded.

### Optional: let an LLM do the extraction

The default rule engine is offline and fully explainable. For messier reports you
can switch to an LLM; the lexicon hits are passed in as hints:

```bash
export I2C_LLM=anthropic ANTHROPIC_API_KEY=...
i2c run --transcript my_transcript.txt
```

Only use this with data your organisation has cleared for external AI services.

## Adapting it to your plant

1. **Taxonomy** - replace `data/taxonomy/tcf_reheating_furnace.yaml` with your
   SME-validated competency framework. Each competency lists the lexicon signals
   that point to it.
2. **Lexicon** - add the words your crews use. Run a few real transcripts and
   add the misspellings the model produces.
3. **Knowledge base** - key points and MCQs per competency in
   `data/knowledge/`. Everything is generated as DRAFT until an SME signs it off.
4. **Process data** - export a 1-second log with the columns listed in
   `src/i2c/timeline.py` and pass it with `--furnace-log path.csv`.

## Limits, stated plainly

- Speech-to-text on noisy, mixed-language audio is good, not perfect. Numbers,
  names and times must be confirmed by a person.
- The rule engine finds what the lexicon knows. Unknown words are missed;
  that is why the lexicon is meant to grow.
- Competency tags and MCQs are suggestions for an SME, not final decisions.
- The sample transcript and furnace log are **synthetic**. No real plant data is
  included in this repository.

## Roadmap

- [ ] Equipment-family index across mills, so one plant's incident alerts every similar unit
- [ ] Expert-interview mode: capture retiring operators' tacit knowledge as knowledge cards
- [ ] LMS export formats (SCORM / iGoT / e-Abhigyan bulk import)
- [ ] Dashboard of closure metrics by plant, equipment family and competency

## Author

Nageswara Rao N - metallurgical engineer, steel manufacturing and learning & development.
Part of the [Digital Metallurgy Lab](../README.md).
