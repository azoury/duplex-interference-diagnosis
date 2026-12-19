# Who Said Stop?

**Separating Evidence Timing and Speaker Attribution in Full-Duplex Interruption Control**  
Liuxu Zhou · Beijing University of Posts and Telecommunications

[Read the paper](paper/main.pdf) · [Reproduce the experiments](docs/REPRODUCE.md) · [Download the repository](https://github.com/azoury/duplex-interference-diagnosis/archive/refs/heads/main.zip) · [ARIS review log](review-stage/FIELD_REVIEW.md)

A voice assistant can miss an interruption because a word arrives late or because it attributes the command to the wrong speaker. We test these explanations separately with CPU-based streaming recognition, meeting speech and paired commands.

![A comparison of evidence timing and speaker attribution](paper/figures/overview.png)

## Findings

- **Recording boundaries matter.** Across 500 SID-Bench negatives, requiring a persistent first token avoided 66 false triggers on the paired Vosk run. With 960 ms of additional silence, it avoided just one. The corresponding PocketSphinx counts were 69 and zero.
- **Speaker selection depends on the task.** A four-person margin passed both enrollment queries on 601 of 712 AMI test windows. Single-reference cosine passed 559. Meeting activity labels describe who spoke more, without establishing interruption intent.
- **Order changes the outcome.** Using only the first 400 ms for attribution improved joint success by 17.2 percentage points when “stop” led by 400 ms. It reduced success by 23.4 points when “go” led by the same amount.

## Quick check

From the repository root, use Python 3.11. The first command only needs the standard library.

```bash
python src/check_field.py
python -m pip install numpy matplotlib
python src/field_report.py
```

The report uses saved observations and regenerates the two comparison figures. No models or audio downloads are required for this check.

## Repository guide

| Start here | Contents |
|---|---|
| [Paper](paper/) | [PDF](paper/main.pdf), [LaTeX](paper/main.tex), references, figures and tables |
| [Experiments](src/) | Recognition, speaker attribution, controller replay and analysis |
| [Results](results/README.md) | Study index, event records, summaries and checks |
| [Data](data/) and [manifests](assets/) | Scripted trial definitions and upstream asset metadata |
| [Utilities](scripts/) | Downloads, data verification and paper build tools |
| [Research workflow](docs/ARIS_REPORT.md) | ARIS usage, review history and archived evidence |

The playback clock is simulated. SID results use a custom diagnostic protocol. The review records document AI simulations. No official conference decision or end-to-end speech-model performance is claimed.

Code is covered by the [repository license](LICENSE). External corpora, weights and template files retain their respective terms. See [data sources and permissions](docs/REPRODUCE.md#sources).
