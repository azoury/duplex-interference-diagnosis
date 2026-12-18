# Research brief

Author: Liuxu Zhou, Beijing University of Posts and Telecommunications.
Deadline: 2026-12-20. Hardware observed: RTX 3050 Laptop, 4096 MiB; no remote GPU.
Language: English. Format: instructor-specified CVPR 2026 author kit. This is a
course research paper, not a claim of CVPR submission or acceptance.

## Question
Where does competing speech break a low-resource continuously listening dialogue
controller: target attribution/content, interruption policy, or playback execution?

## Scope adaptation
The previously discussed 7B Moshi and full experimental programme cannot be assumed
feasible on this machine. Use a CPU-runnable, explicitly modular voice interaction
testbed. Generate actual waveforms with pretrained TTS, mix them, run pretrained
ASR and speaker verification, then evaluate replayed playback decisions. Keep the
continuous-input timing and cancellation semantics explicit. Do not call this
end-to-end neural dialogue or natural interactive evaluation. No human recordings
or annotation are claimed unless actually collected. No external costs authorized.

## ARIS invocation
/research-pipeline "Competing-speaker failure diagnosis in a resource-bounded
full-duplex controller" -- AUTO_PROCEED: true, AUTO_WRITE: true, VENUE: CVPR,
COMPACT: true, RENDER_HTML: false, assurance: draft, gpu: local.

Upstream source: vendor/aris; download provenance: vendor/downloads.json.
This run uses the Codex adaptation and records same-family reviews as provisional.
Original upstream files are preserved; user project sources/ remains read-only.

## Deliverables
English compiled paper with all completed experimental results and limitations;
reproducible code, configs, per-example outputs, figures, dependency list, ARIS
review traces, and an accessible GitHub code link if an authenticated publishing
route is available. Never invent a repository URL or experimental result.
