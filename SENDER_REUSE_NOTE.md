# Why local preparation reuse should preserve outputs

This is a conditional implementation-equivalence argument, not a new cryptographic security proof.

Fix valid pre-refresh state S0, aggregate key C0, all key-generation data and the exact encryption coins. UpdPK chooses seed δ, encrypts its bits under C0, computes Δ_i=H(δ,i), and prepares S1[i]=S0[i]+BΔ_i plus the new aggregate key C1.

In the recomputing implementation, the sender then runs UpdSK on S0. Under the paper’s correctness assumptions, it recovers the same seed δ from its own refresh ciphertext. Its repeated hash evaluations and key shifts produce exactly S1. It then adds Δ_sender to its old secret and reconstructs its aggregate opening from S1.

The prepared implementation reuses δ and S1 from that same UpdPK invocation. It performs the identical secret update and aggregate-opening reconstruction. Thus its output state is identical whenever the original primitive correctness condition holds. The wire ciphertext, other recipients’ inputs and their update procedures are unchanged. The implementation must bind preparation to the same pre-refresh snapshot, use it only for the initiating party and discard it logically after the operation. Python object lifetime is not a secure memory-erasure guarantee.

Relative to full recomputation with N current members and λ encrypted seed bits, the sender avoids N repeated H evaluations, N B-times-shift evaluations and λ decryptions. A hash-cache control already avoids those H evaluations; compared with that control, preparation reuse additionally avoids N B-times-shift evaluations and λ decryptions. Every party still reconstructs its aggregate opening over all N users. There is no sublinear-refresh result, and primitive-call reductions are not a measured speedup.

The finite experiment uses an insecure algebraic backend to test the implementation transformation and state snapshots. It cannot test decomposed-LWE hardness, the full matrix-commitment construction, noise bounds, forward secrecy or production secure erasure. The printed-order diagnostic is a separately labeled interpretation of the text’s assignment order; it does not establish an author-confirmed protocol vulnerability.
