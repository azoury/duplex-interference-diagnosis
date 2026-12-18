# Writing handoff

## Core supported claim
Matched interface changes redistribute failures in a specified synthetic
competing-speech turn controller. Gains and regressions coexist; net changes
from text and learned-policy substitution are uncertain at script-group level.
The paper's contribution is auditable diagnostic evidence, not a new architecture.

## Evidence
results/summary.json, paired_comparisons.json, factorial.json,
component_checks.json, by_condition.json, reference_swaps.json, buffer_sweep.json,
runtime.json, integrity_check.json, episodes_results.json and raw features.
See review-stage/result_to_claim.md for the actual claim gate.

## Figure inventory
paper/figures/pipeline.pdf; actions.pdf; sir.pdf; rescues.pdf. Deterministic plotting
sources are scripts/prepare_figures.py and analyze.py. No generated illustration.

## Required interpretation
Do not treat classifier improvements as significant. Report regressions in the
same tables as rescues. Learned classifier is simple TF-IDF logistic regression,
not an LLM. Gate admits a cumulative mixture transcript, not separated speech.
Target slots are synthetic content tags, not downstream task completion.
Negative decision lag is allowed because the clause-end anchor is conservative;
it is not negative physical response latency. Four test voices do not support
speaker-population inference. All device timing is a fixed committed-tail model.

## ARIS provenance
Actual upstream Codex workflow used; research-contract, implementation, fresh
novelty/code/result reviews, evidence existence and paper contract completed.
Same-family reviews remain provisional. No independent conference review claimed.
