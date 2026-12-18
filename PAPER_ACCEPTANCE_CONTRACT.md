# Paper acceptance contract

status: accepted, revision 2; reviewer /root/aris_contract_review
review-independence: same-family, exact model identifier unavailable
acceptance: provisional contract acceptance, not completed-manuscript approval
assurance: draft
venue-format: CVPR2026-v1(latex), course paper

1. Title/abstract identify a controlled modular controller study.
2. Every abstract/result number resolves to machine-readable completed results.
3. Distinguish independent script counts from episode and derived row counts.
4. Exact train/development/test template and voice partitions are stated.
5. Identify Vosk ASR and WeSpeaker pretrained model; no fabricated Moshi experiment.
6. State that identity gating admits cumulative mixture ASR text, not separated speech.
7. Describe correct-content release after observed clause ends and privileged action
   ceilings separately. Reference text changes both content and availability time;
   gains are neither deployable recognition gains nor isolated causal repairs.
8. Matched lexical/learned policy comparisons within a content condition consume
   identical admitted traces. VAD and speaker-only baselines use other inputs.
9. Report both yield success and false stops with explicit denominators.
10. Define target-slot recovery as content audit, not natural task completion.
11. Playback uses the fixed committed-tail model stop=command+buffer duration,
    distinct from CPU wall time and real device latency. Aggregate buffer sweeps.
12. Include silence, target-absent, clean, mixed, non-yield and reference-swap controls.
13. All primary thresholds come from development data; retain every test episode.
14. Report paired rescues/regressions and script-group intervals.
15. Related work includes IRAF, SID, HiThink Turn, UAF, SpeakerTurn, Duplex Cue,
    ECHO and BRIDGE, with official titles and bibliographic identifiers.
16. Limit claims to synthetic voices, scripted labels and the evaluated system.
17. PDF compiles in the requested official template, has readable plots, no missing
    citations/references or main-body text exceeding column boundaries.
18. Archive includes exact runnable code, dependencies, dataset manifest and raw
    results; any published repository URL must exist and be accessible.

19. Account from manifest: 494 episodes overall, 296 primary test episodes plus
    72 test swaps; primary has 72 per clean/-5/0/+5 condition and four each absent
    and silence. Report 36 linguistic scripts and eight control IDs separately.
    The 240 text scripts include unvoiced training texts, not waveform trials.
20. Binding metrics: primary excludes swaps and uses 80ms tail; yield success
    requires command>=onset and stop<=clause-end anchor+1.5s; HOLD requires no
    command. Give n_yield/n_hold/n_content. WER and slot recovery use final admitted
    target-present text; conditional median decision lag uses successful yields.
    Intervals cluster by script within scripted class/control strata; no inference
    across speaker populations or unseen template families is implied.
21. Record exact Piper voice, Vosk/WeSpeaker model provenance, CPU/hardware and
    extraction concurrency. Validate every manifest audio/cache pair and complete
    result coverage; missing files or unverified bibliography block completion.

Acceptance is contingent on completed artifacts. Review is same-family provisional,
not a conference decision or independent-model validation.
