# Who Said Stop? Separating Evidence Timing and Speaker Attribution in Full-Duplex Interruption Control

[English PDF](paper/main.pdf) · [Field measurements](field/) · [ARIS review record](review-stage/FIELD_REVIEW.md)

## Reproduce the field studies

Run `python field_report.py` from the repository root with NumPy and Matplotlib to print the tables, paired comparisons and robustness checks and regenerate field.pdf and contrasts.pdf. The field directory contains numeric observations and source identifiers. No SID transcripts or meeting waveforms are distributed. These diagnostics use different labels and must not be pooled.

For full CPU inference, use requirements.txt and the model preparation instructions below (Vosk small en-us 0.15 and speaker.onnx), plus assets/commands.zip. Use a clean working copy without the precomputed field JSONs to rebuild AMI. Install curl and run in this order.

    python fetch_field.py
    python fetch_field.py sid
    python ami_fetch.py
    python scripts/field_inputs.py
    python sid_decode.py
    python sid_eval.py
    python sid_decode.py --pad
    python sid_eval.py --pad
    python sid_policy.py
    python second.py
    python ami_field.py
    python joint.py
    python joint.py --go-first
    python joint.py --tail
    python joint.py --offset
    python check_field.py
    python field_report.py

Repeat the download step if interrupted. Expect 1,600 SID files, 16 meeting recordings, 10 eligible AMI sessions and 448 two-reader trials. Raw data and decoder caches stay under assets/field. See [SID-Bench](https://huggingface.co/datasets/kxxia/SID-bench), [AMI recordings mirror](https://huggingface.co/datasets/FluidInference/ami-corpus-mirror), [AMI annotations and licenses](https://groups.inf.ed.ac.uk/ami/download/). Credit to the AMI Consortium and the SID-Bench authors. Follow original corpus terms. AMI word-activity counts and derived window labels adapt the AMI annotations under CC BY 4.0. SID gates are descriptive and do not reproduce official benchmark metrics. The logistic regression uses exploratory five-fold cross-fitting within the English evaluation set and is unsuitable for leaderboard comparison.

## Endpointing and delivery delays

[Endpoint measurements](endpoint/endpoint_summary.json) · [Variable delay](endpoint/jitter.json) · [Earlier venue simulation](review-stage/ENDPOINT_REVIEW.md)

After preparing the boundary audio with capture.py, download [TensorFlow mini Speech Commands](https://storage.googleapis.com/download.tensorflow.org/data/mini_speech_commands.zip) as assets/commands.zip (Pete Warden, Speech Commands, CC BY 4.0, original archive and licenses apply). Check its SHA-256 against endpoint/inputs.json. Run the following from the project root in the Python environment. PocketSphinx uses its packaged English model. The endpoint script creates two local copies of the Vosk model for silence perturbations.

    python endpoint.py
    python endpoint_report.py
    python jitter.py
    python cues.py
    python check_endpoint.py
    python phrases.py
    python phrase_report.py

The last two commands use a disjoint set of 20 target IDs from the same archive for spliced sequences. In phrase_summary.json True means finals only. The split count is shared by both readouts. Endpointing and jitter experiments are separate. Timing measurements use audio clocks and do not demonstrate hardware stop latency.

To inspect saved measurements without downloading models, use endpoint_report.py and check_endpoint.py with the provided archive. Endpoint rows contain counts of timely finals, timely lexical matches, any lexical matches and first matching Vosk text by deadline (the fourth count is unavailable and coded zero for PocketSphinx). Changes give gains, losses and exact two-sided paired p values vs clean for nonempty output. Jitter columns are action, city, Tokyo, strict joint. Each key contains overall percentages, overlap percentages and paired strict percentage point bounds relative to adaptive. The 0.50 speaker checks are exploratory. The cues are scripted proxies. No independent human intent annotation was collected.

[Masked review rounds and changes](review-stage/AUTO_REVIEW.md) · [Additional endpoint and enrollment checks](revision/diagnostics.json)

For the reviewed version run `python diagnose.py` in place of `python replay.py`. It executes the same replay and adds endpoint budgets, swap direction counts, reference text scores and matched-delay intervals. In the diagnostics file the swap arrays give original successes, swapped successes, changes in command presence and both-correct counts. Availability budgets are 1, 1.5, 2, 3, 4 and 5 seconds. The prior ARIS claim audit binds the initial version only.

[English paper](paper/main.pdf) · [Boundary results](revision/summary.json) · [Paired changes](revision/paired.json)

The extension adds 36 development recordings, 216 boundary mixtures, 24 clean recordings and 96 read-speech mixtures. Only the negative offset overlaps. The four read clips are reused. A shared Vosk decoder exposes incremental and finalized observations. The dual path preserves the immediate stop policy and filters finalized words by speaker activity at speech time.

After the original setup below run capture.py, replay.py, audit_revision.py and results_plot.py in order with the same Python environment. Build paper/main.tex with Tectonic. To replay without acoustic inference use the code archive with its revision/traces directory and start at replay.py. For new extraction start in a fresh checkout without cached revision data. Do not mix cached traces across configurations. The earlier ARIS review and audit documents describe the initial experiment only.

In revision/paired.json each array contains positive flips, negative flips, mean change and lower/upper 95% bounds in points. A positive leak change is detrimental. I denotes incremental grace in ms, F arrival, Grace finalized arrival with 1280 ms grace, T acoustic alignment, E segment readout, All unfiltered finals. Threshold sweeps are in revision/sweep.json.

Research coursework by **Liuxu Zhou (Beijing University of Posts and
Telecommunications)**. English paper uses the instructor's CVPR 2026 author kit.
Repository: https://github.com/azoury/duplex-interference-diagnosis

The browsable tree contains code, paper sources, and summaries. The archive
`duplex_interference_diagnosis_code.zip` contains all per-chunk/per-episode
evidence and the text/helper ARIS workflow snapshot. Downloaded pretrained weights
are not redistributed. The separate full input-audio evidence archive is supplied
with the coursework; input waveforms can also be regenerated with the scripts.
This project is a controlled diagnostic experiment, not a newly trained end-to-end
spoken-dialogue model or a reproduction of IRAF, SID, or HiThink Turn.

## Experiment

Actual Piper TTS waveforms are mixed at controlled signal-to-interferer ratios.
Vosk performs incremental ASR; a pretrained WeSpeaker ResNet34 ONNX encoder
matches a separately registered target voice. The controller compares VAD,
speaker-only, lexical and held-out-template-trained TF-IDF logistic policies.
Content-interface substitutions and privileged action ceilings are diagnostic
conditions. Playback uses a fixed committed-tail timing model, not a sound card.

The current implementation does not include Moshi inference, an LLM-generated
follow-up answer, human recordings, or human intent annotation. Target-slot
recovery is an input-content audit, not proof of downstream task completion.

## Reproduce

Use Python 3.11. All inference uses CPU; no paid API is required.

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python scripts/fetch_assets.py
.venv\Scripts\python experiment.py prepare
.venv\Scripts\python experiment.py features
.venv\Scripts\python experiment.py evaluate
.venv\Scripts\python analyze.py
.venv\Scripts\python scripts/fetch_read_speech.py
.venv\Scripts\python scripts/run_external.py
.venv\Scripts\python scripts/hangover_check.py
.venv\Scripts\python scripts/timing_trace.py
.venv\Scripts\python scripts/prepare_figures.py
.venv\Scripts\python scripts/make_tables.py
.venv\Scripts\python scripts/verify_experiment.py
```

On Linux substitute `.venv/bin/python`. Downloaded pretrained weights and
generated large audio are excluded from Git; download URLs and checksums are
recorded in `assets/manifest.json`. Corpus waveforms are regenerated from the
script list with zero Piper synthesis noise. Minor platform/ONNX numeric
differences can occur. Features are cached only when the waveform digest matches.
Do not run `prepare --pilot` after a full extraction without restoring the full
manifest; `--pilot` is a separate smoke-test subset.
Audio digest checks do not bind a cache to changed model weights, configuration
or extractor code. For any such change, regenerate features in a clean checkout;
do not reuse this run's supplied feature observations.

## Evidence and provenance

- `data/scripts.json`, `data/episodes.json`: exact labels and generation parameters.
- `results/features/`: per-chunk ASR, target scores and CPU runtime.
- `results/episodes_results.json`: every evaluated controller condition.
- `results/summary.json`, `paired_comparisons.json`: recomputable aggregates.
- `literature/verified_metadata.json`: official arXiv bibliographic metadata.
- `review-stage/`: actual fresh ARIS review records and response.
- `.aris/runs/`: upstream ARIS resumable workflow state.
- `vendor/downloads.json`: downloaded ARIS and CVPR archive provenance.

ARIS was obtained from https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep
and its Codex workflows were applied to research selection, implementation,
fresh review, evidence-to-claim assessment, writing and numerical audit. Same-family
reviews are provisional and are not conference review scores. See `ARIS_REPORT.md`
for the actual completed stages and any limitations. The packaged ARIS snapshot
retains text and helper sources; it omits upstream demonstration media.

## Scope and use

No natural conversational generalisation is established by synthetic scripted
tests. The supplied components have their own upstream licenses; weights are
downloaded from original sources rather than redistributed. Piper source/runtime
and individual voice models have distinct licensing; see saved model cards.

The original analysis code is released under the MIT License (LICENSE).
