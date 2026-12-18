# Paper plan

Working title: When Competing Speech Changes the Wrong Decision: A Controlled
Interface Study of a Full-Duplex Voice Controller.

Paper type: empirical diagnostic study, CVPR 2026 formatting, English, no claim of
conference submission/acceptance. Author: Liuxu Zhou, BUPT.

Main evidence: completed raw-waveform features and matched controller runs only.
No learned full-duplex speech LLM or natural-conversation evaluation is implied.

Sections: abstract; introduction; related work; testbed and dataset; diagnostic
protocol; results; limitations; conclusion; references; reproducibility appendix.

Figures: controlled pipeline/interfaces; baseline action results; SIR response;
paired rescued/regressed episodes. Tables: source/voice partitions; exact baseline
definitions; primary results; paired substitutions; reference swaps; runtime.

Claims/evidence mapping:
1. Distraction causes measurable target-content changes -> clean/mixed traces,
   target WER and slot recovery. Conditional on observed results.
2. Text-interface and actual policy changes affect different subsets -> paired
   per-ID success changes and group intervals. Actual lexical/learned policies
   share admitted traces; reference-text interventions also change availability
   timing and are privileged ceilings, not isolated causal repairs.
3. Playback buffer contributes prescribed virtual residual time -> explicit
   fixed committed-tail model and buffer sweep; not an acoustic measurement claim.

Unfavourable outcomes remain in tables. Correct-content / correct-action ceilings
are distinct from deployed baselines and never evidence of a new robust model.
