# Results by experiment

| Study | Saved evidence | Analysis |
|---|---|---|
| SID-Bench, 1,600 English clips | [Trigger times](field/sid.json), [paired extension](field/padding.json), [cross-fitting](field/crossfit.json), [PocketSphinx](field/second.json) | [Field report](../src/field_report.py) |
| AMI, 301 development and 712 test windows | [Session files](field/) named EN2002, ES2004, IS1009 and TS3003 | [Enrollment and selection](../src/ami_field.py) |
| Command ownership, 448 mixtures | [Initial trials](field/joint_events.json), [reversed order](field/reverse_events.json), [trailing windows](field/tail_events.json), [additional offsets](field/offset_events.json) | [Paired commands](../src/joint.py) |
| Endpoint timing | [Summary](endpoint/endpoint_summary.json), [phrase controls](endpoint/phrase_summary.json), [variable delays](endpoint/jitter.json) | [Endpoint checks](../src/check_endpoint.py) |
| Scripted controller | [Boundary summary](revision/summary.json), [paired changes](revision/paired.json), [diagnostics](revision/diagnostics.json), [initial study](summary.json) | [Replay](../src/diagnose.py) |

## Reading the measurements

SID rows contain the clip ID, annotated break time (null for a negative), duration in seconds and a map of gate names to first trigger time and first-token revision indicator. Missing gates never fired. Padding rows append the unextended prefix measurements. PocketSphinx rows store ID, cut and extended observations. Cross-fit rows store ID, fold and predictions on original, extended and paired-cut inputs.

AMI times and durations are in 10 ms ticks. Scores follow the A–D roster. ES2004 is the development group. Other eligible sessions supply the test windows.

Command times and signed offsets are sample counts at 16 kHz. Positive delay means “stop” starts before “go.” A positive score favors the stop speaker. The trailing-window file reuses triggers and does not add trials.

The JSON files directly in this directory describe the initial scripted experiment. The [workflow notes](../docs/ARIS_REPORT.md) link to the original per-chunk evidence.
