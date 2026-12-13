# Prepared refresh: same outputs, less repeated sender work

This is an executable algebraic conformance study related to *Fair-Weather No More: Guaranteed Efficiency in Secure Group Messaging*. It does not instantiate its secure lattice construction. The backend is deliberately insecure: small dimensions, B=I, zero ciphertext noise and public fixture keys. It tests data flow and equations, not cryptographic hardness or forward secrecy.

## What changed

The sender already has the refresh seed and next public-key mapping after UpdPK. Reusing that private, operation-local preparation avoids decrypting its own seed ciphertext and recomputing the same per-member shifts. Everyone still derives an individual shift; receivers still process the original ciphertext using the old snapshot. No preparation is transmitted to other parties.

## Recorded result

All128 authored cases completed32 operations under each correct implementation. Prepared refresh and hash caching both produced exactly the reference’s state and ciphertext after every step. The independent checker reconstructed12,452 transitions across correct and diagnostic arms and188,396 message-bit probes.

| API call | Recompute | Hash cache | Prepared |
|---|---:|---:|---:|
| Hash evaluations |263,680|242,432|242,432|
| B-times-shift |263,680|263,680|242,432|
| Decryptions |169,984|169,984|147,456|
| Aggregate/local openings |277,312|277,312|277,312|

Against the stronger hash-cache control, preparation avoids21,248 B-times-shift calls and22,528 decryptions. It saves no additional hash evaluations or opening calls. These are named API-call counts, not hardware timings or scalar-operation estimates. The result does not demonstrate a speedup in a real lattice implementation. Refresh still scans the group, and total group work can remain quadratic.

## Snapshot diagnostic

A separately normalized interpretation of Section6.3’s printed update order mixes pre- and post-refresh mappings. It reaches an invariant mismatch in every authored case and stops at the first invalid state. This is a data-flow diagnostic of our explicit transcription, not an author-confirmed vulnerability, an attack against the paper’s assumptions or evidence about deployed MLS. The reference follows Construction5.10’s preserved input snapshot. Pages63/66 were checked visually; the indexed mirror retains the relevant assignment order. PCRefresh and other compiler questions are outside this experiment.

## Evidence and limits

Protocol87c1fca preceded implementation/input/checker freeze bacb108 and all study outcomes. Cases cover initial sizes2/4/8/16, eight seeds and four schedule families;4,096 operations per correct arm, including2,816 refreshes. The9 separate commitment controls and two-member refresh preflight did not load the study cohort. The checker imports neither runner nor backend. Primitive counts are split by sender/recipients; validation probes and closed-form initialization are excluded. Counter semantics and editorial normalizations are specified before execution.

The cohort is authored, not sampled real traffic. There is no secure-parameter execution, noise experiment, security proof, production memory-erasure test or asymptotic advance. Logical lifetime of a Python object is not secure erasure. Fresh-run and publication evidence are separate gates; their state is recorded in the reproduction and release records.
