# Supplement protocol and interpretation

## Human-read check
Fixed before main aggregate inspection:18 matched target-role episodes from the
first test slot of all9 template families, each at3 nominal SIRs, yielding54.
Background speech: first eligible >=5second clip from each of the first4 unique
readers encountered in streamed LibriSpeech test-clean. This is a convenience
subset, not the benchmark's standard evaluation or human intent labels. Freeze
speaker/policy thresholds; do not replace the primary test set.

## Exploratory timing intervention
Declared after main results: gated slot recovery46.88% vs ungated91.67% suggests
testing whether incremental ASR updates arrive after the acoustic gate closes.
Keep the exact ASR hypotheses and speaker scores fixed. Allow transcript updates
for0/320/640/1280ms after the last trusted active window, then stop updating.
Report every horizon, including action regressions and distractor-content risks;
do not select a winner on test data. Compare synthetic and already fixed human-read
interference sets separately. This is a timing-interface diagnostic, not a new
target-speaker extraction method or confirmatory preregistered main outcome.
