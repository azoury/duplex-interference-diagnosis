# Reproduction guide

Use Python 3.11 from the repository root. Run a fresh extraction in a separate checkout because it replaces saved results. The paper and quick checks work without a GPU.

## Saved results

```bash
python src/check_field.py
python -m pip install numpy matplotlib scipy soundfile
python src/check_endpoint.py
python src/field_report.py
```

The checks cover trial identity, matched prefixes, cross-validation groups, enrollment separation, 768 decoder cases and 15,120 schedule cases. The report prints the paper measurements and writes field.pdf and contrasts.pdf under paper/figures. See the [results index](../results/README.md).

## Sources

- [SID-Bench](https://huggingface.co/datasets/kxxia/SID-bench) supplies English test clips. The diagnostic window differs from official benchmark scoring. The lexical control cross-fits within the evaluation split.
- [AMI recordings](https://huggingface.co/datasets/FluidInference/ami-corpus-mirror) and [AMI manual annotations](https://groups.inf.ed.ac.uk/ami/download/) supply mixed-headset audio and word times. Activity windows adapt AMI Consortium annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Download [mini Speech Commands](https://storage.googleapis.com/download.tensorflow.org/data/mini_speech_commands.zip) to `assets/commands.zip` for reciprocal and endpoint trials. Credit to Pete Warden, CC BY 4.0. Compare its SHA-256 with [inputs.json](../results/endpoint/inputs.json).
- See [model sources](../assets/manifest.json) and [read-speech sources](../assets/read_speech/manifest.json). Respect the original licenses. Audio and pretrained weights are obtained separately.

## Full CPU setup

Create a virtual environment and activate it before installing dependencies. Use curl for AMI.

```bash
python -m pip install -r requirements.txt
python scripts/fetch_assets.py
```

Confirm that assets contains the Vosk small English 0.15 directory and speaker.onnx. The setup also retrieves Piper voices used in the appendix.

## SID, AMI and reciprocal commands

```bash
python src/fetch_field.py
python src/fetch_field.py sid
python src/ami_fetch.py
python scripts/field_inputs.py
python src/sid_decode.py
python src/sid_eval.py
python src/sid_decode.py --pad
python src/sid_eval.py --pad
python src/sid_policy.py
python src/second.py
python src/ami_field.py --refresh
python src/joint.py
python src/joint.py --go-first
python src/joint.py --tail
python src/joint.py --offset
python src/check_field.py
python src/field_report.py
```

The input check verifies 1,618 files against [recorded hashes](../results/field/inputs_sha256.json). Repeat incomplete downloads before decoding. The --refresh option recomputes AMI observations even when session JSONs exist. Independent decoder runs can vary. The cut and extended conditions for each padding trial use the same run.

## Scripted controller and endpoint controls

```bash
python src/experiment.py prepare
python src/experiment.py features
python src/experiment.py evaluate
python src/analyze.py
python scripts/fetch_read_speech.py
python scripts/run_external.py
python scripts/hangover_check.py
python scripts/timing_trace.py
python scripts/make_tables.py
python scripts/verify_experiment.py
python src/capture.py
python src/diagnose.py
python src/audit_revision.py
python src/results_plot.py
python src/stress.py
python src/endpoint.py
python src/endpoint_report.py
python src/jitter.py
python src/cues.py
python src/check_endpoint.py
python src/phrases.py
python src/phrase_report.py
```

Capture creates the boundary audio and observations under results/revision. Diagnose runs replay as part of its import. Avoid mixing caches across model versions. See [archived observations](ARIS_REPORT.md) for the original evidence bundle.

## Paper

Run `python scripts/build_paper.py` with Tectonic or latexmk on PATH. The [compiled PDF](../paper/main.pdf) and all required LaTeX inputs are included. The course submission uses the CVPR author kit.
