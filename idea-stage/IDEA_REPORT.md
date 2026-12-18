# Idea report

## Literature landscape
IRAF (arXiv:2606.06559) already learns target-conditioned causal feature gating.
SID (2603.24144) already studies interruption semantics and false-alarm/latency
tradeoffs. HiThink Turn (2609.34096) conditions intent on playback state.
UAF (2604.19221) combines reference speech, recognition and separate control heads.
SpeakerTurn (2610.39828) combines target transcription and turn labels, including
reference-swapped tests. Duplex Cue (2609.13117) separates uptake from yielding;
ECHO (2609.17360) uses matched contextual contrasts. BRIDGE (2612.07578) already
studies representation/execution discrepancies with frozen-model interventions.
Official abstracts/full texts were inspected in the parent research discussion;
metadata will be re-fetched before final bibliography. None is claimed reproduced.

## Ranked ideas
1. Controlled component interventions in a CPU-runnable competing-speech testbed.
   Selected for actual execution; novelty is a bounded experimental analysis.
2. A target-conditioned gate before Moshi. Rejected as insufficient novelty and
   unsuitable as the only required experiment on the available 4GB GPU.
3. A newly claimed listening/yielding decoupling architecture. Rejected because
   closely related factorisations and separate heads already exist.

## Novelty verification
No first-of-its-kind mechanism claim. Proposed value: auditable waveform-level
inputs and matched component substitutions that separate target text admission,
policy errors and cancellation timing. A successful run establishes only the
tested pipeline's behaviour, not the internal causes of end-to-end speech LLMs.

## External critical review
Fresh same-family reviewer /root/aris_novelty_review: PROCEED WITH CAUTION.
Exact model identifier unavailable. Full response and implementation changes are
recorded in review-stage/novelty_review.md. Acceptance remains provisional.
