# Research contract, frozen before results

Primary question: does replacing the target-content admission interface versus
the interruption policy rescue different subsets of failures under competing
speech, beyond a VAD and a speaker-only baseline?

Primary outcome: episode-level correct action within a fixed deadline; report
target request content/slot recovery separately. Targeted stops and held speech
must both succeed. Do not use a single stop rate as success.

Predictions: content-interface substitutions will rescue some but not all errors;
policy substitutions may additionally rescue errors. Both can be falsified by
zero paired rescue or predominantly negative changes. Execution under correct
commands may be near-perfect apart from specified finite buffers; zero failures
is an admissible result. Playback buffer sensitivity is deterministic simulation,
not measured human-perceived acoustic latency.

Comparators: VAD; speaker-only; lexical policy without identity; speaker plus
lexical policy; learned policy if enough training data is available. No fake
IRAF/SID/HiThink reproduction. All use identical episode audio and event timing.

Evidence boundary: synthetic speakers and scripted intent; no independent human
annotation; no claim of live conversational generalisation. Playback is a virtual
sample queue. Real wall-clock ASR and speaker costs measured independently.

Statistics: group bootstrap by base script, stratified action types, 95% intervals;
report all base scripts even if baseline fails; held-out template families and
speaker voices. All primary thresholds selected on development data only.

Integrity: retain all runs and failure records; oracle interfaces are diagnostic
substitutions using only released prefix labels, not deployable methods. No
automatic inference that an oracle rescue uniquely identifies internal causality.
