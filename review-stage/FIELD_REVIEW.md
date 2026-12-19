# ARIS field-study review log

We adapted the ARIS auto-review loop to separate Codex reviewer contexts. Each round used fresh masked source, three reviewers without prior conversation and a separate chair given their conclusions. The packet from scripts/mask_field.py expands the manuscript and removes author, affiliation and repository URL. These are same-family simulations, not independent human evaluations or official conference decisions. Reviewers assessed scientific merit from source text and captions, not the rendered PDF, execution environment or conference formatting. The common seven-point scale is a local comparison convention. 3 indicates weak reject, 4 borderline, 5 weak accept. The course paper retains its requested CVPR layout.

## Round 1

|Reviewer|Interspeech|ICASSP|Confidence|
|---|---:|---:|---:|
|Literature and contribution|4|3|4/5|
|Technical and statistical validity|5|4|4/5|
|Interaction and reproducibility|5|4|4/5|
|Chair|5|4| |

R1 found the clip-boundary result compelling but questioned transfer to trained decisions and requested literature on incremental stability and personalized keyword detection. R2 pointed out that Carry only executes queued actions and that the chosen window matches the onset difference. R3 requested continuous follow-up, a causal localization comparison and a disclosed feedback vocabulary. The chair prioritized actual continued decoding and independently varied gaps, giving weak accept for Interspeech and borderline for ICASSP.

Revisions include an additional 960 ms of decoder input on all negatives and 128 seeded positives, an exploratory grouped lexical classifier, trailing windows, four more signed offsets, an interaction interval resampling reader pairs, two references, the token list and reproducible numerical records. Silence continuation does not simulate real follow-up speech. Readers are reused across offset checks. Trailing windows do not estimate true word times.

## Round 2

|Reviewer|Interspeech|ICASSP|Confidence|
|---|---:|---:|---:|
|Literature and contribution|5|4|4/5|
|Technical and statistical validity|5|4|4/5|
|Interaction and reproducibility|5|4|4/5|
|Chair|5|4| |

All reviewers identified single-decoder evidence for the truncation result as a limitation. The chair credited the measured silence intervention and considered the order effect predictable. R1 wanted natural continuation and keyword localization. R2 requested cluster uncertainty and rerun sensitivity. R3 wanted real-time measurements and a clearer AMI table. The chair recommended weak accept at Interspeech and borderline at ICASSP.

Follow-up work covers PocketSphinx streaming hypotheses, grouped gap intervals, Vosk rerun disagreements and a revised AMI heading. We corrected the cut Two count to 109 from the paired trace. The README covers all commands. We retain the distinction between a finite recording and a live assistant. No latency or false-alarm claim per hour is inferred from clipped trials.

## Round 3

|Reviewer|Interspeech|ICASSP|Confidence|
|---|---:|---:|---:|
|Literature and contribution|5|4|4/5|
|Technical and statistical validity|5|4|4/5|
|Interaction and reproducibility|5|4|4/5|
|Chair|5|4| |

The final masked draft includes paired replication on 500 PocketSphinx negatives. All reviewers considered the boundary result the main contribution. R1 requested a trained continuous detector at matched recall and causal localization. R2 emphasized natural competing commands, real speech continuation and speaker-verified clusters. R3 highlighted simulated playback and the absence of second-decoder positive trials. The chair recommended Interspeech weak accept and ICASSP borderline leaning reject. After padding, even the stable PocketSphinx trigger fires on 492 of 500 negatives. The replication supports the existence of an evaluation artifact, not deployment readiness.

The released package includes input hashes, timestamps and numeric decisions for reproducing the analysis. Full transcripts and raw SID and AMI recordings are excluded. Fresh decoding can vary. Further validation should include positive interruption latency on a second recognizer and spontaneous command ownership.
