# Execution plan

1. Install project-isolated CPU dependencies; obtain Vosk small English ASR,
   Piper TTS voices, and a pretrained ONNX speaker model if downloadable.
2. Generate disjoint template splits and voice partitions; synthesize and retain
   actual waveforms and separate source tracks. Record exact source URLs.
3. Sanity: independently inspect selected waveforms, transcripts and durations;
   check clean speech recognisability and reference matching. Freeze configuration.
4. Train only a small text-policy classifier if warranted. Run VAD, identity-only,
   lexical and identity+semantic controls on identical prefix ASR outputs.
5. Cross content-interface oracle, policy oracle and playback executor modes.
   Separate deployable baselines, diagnostic substitutions and buffer stress tests.
6. Aggregate action, target-slot, intrusion and command/buffer timing metrics;
   bootstrap by script and analyse identities, SIR and onset conditions.
7. Fresh result-to-claim reviewer. Only supported bounded claims enter manuscript.
8. CVPR English manuscript, plots, references, compile, visual inspection, fresh
   paper review and deterministic result checks; package code and all results.

No planned result or incomplete test is inserted as an experimental result.
