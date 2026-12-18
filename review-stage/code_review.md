# Fresh ARIS code review

Reviewer: /root/aris_code_review, fresh context. Same-family provisional;
exact model identifier unavailable.

BLOCKING finding: pilot enumeration changed waveform generation while feature
cache keys stayed fixed. Fix: template assignments now use full-split indices;
feature records include actual WAV SHA-256 and cache hits require a match.
Completed pilot features are not assumed valid merely because a filename exists.

No obvious ONNX fbank scaling/shape or reference-swap labeling defect was found.
The reviewer confirmed held-out text/voice partitions and prefix-only oracle
release. Speaker gating admits the cumulative mixed ASR transcript, not a
source-separated transcript. The paper must describe exactly this baseline.
Slot recovery is a target-content audit, not completed natural dialogue tasks.
Both clarifications will be retained in the manuscript.
