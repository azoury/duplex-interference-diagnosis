# Completed main experiments

All 398 required mixture audio files were processed with Vosk and WeSpeaker.
494 episodes (including development, primary test and reference swaps) generated
10,374 evaluated rows. Integrity check PASS; thresholds frozen from development.

Primary: 296 test episodes, 96 YIELD and 200 HOLD; 288 target-present content
audits; 36 linguistic scripts plus eight negative-control IDs. Four held-out
synthetic voices. No human annotation, Moshi run or physical playback measurement.

Speaker+lexical action success 74.32%; speaker+learned 76.35%. On 288 paired
target-present episodes, policy replacement rescues39/regresses35, +1.39pp
[−7.65,+11.11]. Reference-text replacement under lexical rescues40/regresses62,
−7.64pp [−20.49,+4.17]. No reliable aggregate improvement is established.

Content audit: ungated final-text slot recovery91.67%, gated46.88%. Clean raw
ASR WER4.38%; clean-window speaker AUC0.918 (correlated windows, descriptive).
RTF0.661 summed file wall cost/audio duration; p90 update441ms;22.1% updates
exceed320ms. Playback residual is the assigned buffer constant, not measured
device execution. Gold-action100% and reference-text0WER are construction checks.

Fresh ARIS result-to-claim /root/aris_result_review: PARTIAL, CONTINUE with
bounded diagnostic claim. Exact model identifier not exposed, same-family
provisional. No causal decomposition, synergy, significant superiority or live
deployment claim. Full review saved in review-stage/result_to_claim.md.

Supplementary human-read interference check: fixed54episodes/four LibriSpeech
readers before inspecting main results; running without retuning. It will remain
supplementary, not replace the original primary objective.
