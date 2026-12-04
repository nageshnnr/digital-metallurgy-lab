# Incident-to-Competency

**A shop-floor voice note goes in. Trained, tested, signed-off people come out.**

Most first reports of an incident in an Indian steel plant never touch a form. They travel as a two-minute WhatsApp voice note, half Hindi, half English, full of plant words like *pulpit*, *discharge*, *masaal* and *bloom*. The formal report comes days later, and the lesson rarely reaches the crews running the same kind of equipment in other mills.

Incident-to-Competency treats every incident as a **competency failure to be fixed**, not just a record to be filed.

## How it works

```
 voice note (Hindi/English)
        |
 [1] transcribe      speech-to-text, run offline
 [2] extract         shop-floor lexicon -> structured incident record
 [3] tag competency  incident -> competency framework codes, with evidence
 [4] train           micro-module + MCQ test, drafted for SME review
 [5] process data    furnace log -> failed ignitions, skipped purges, pressure spikes
 [6] report          management note
 [7] close the loop  tracker: days from incident to crews tested and signed off
```

## What is different

Voice-to-incident-report tools already exist, and so do learning platforms. What is missing is the **link between them**, built for how Indian plants actually talk:

- A Hindi-English **steel-plant lexicon**, including the way speech-to-text misspells plant words
- **Incident to competency tagging**, where each tag shows the words that triggered it
- **Learning output**, not just a report: a micro-module, an MCQ test and who must take it
- **Process-data replay** that shows what the furnace itself recorded
- A **closure metric**: days from incident to people tested and signed off

## Demo

A synthetic reheating-furnace case: two failed ignition attempts, the second without a purge, then a delayed ignition and a pressure spike.

![Light-up sequence rebuilt from a synthetic furnace log](timeline-demo.png)

## Get the code

The code is not public. It is **free on request** for learning, research or a pilot in your plant. Write to nag2sign@gmail.com or message me on [LinkedIn](https://www.linkedin.com/in/nageswara-rao-n) with a line on how you plan to use it.

Nageswara Rao N, metallurgical engineer. Part of the [Digital Metallurgy Lab](../README.md).
