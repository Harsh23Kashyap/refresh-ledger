# Refresh Ledger

A small implementation study of sender-side preparation in *Fair-Weather No More: Guaranteed Efficiency in Secure Group Messaging* by Bartusek, Bitansky, Dodis, Garg and Wu (CRYPTO 2026).

[Interactive trace review](https://harsh23kashyap.github.io/refresh-ledger/) · [Source paper](https://www.cs.utexas.edu/~dwu4/papers/GroupMessaging.pdf)

**This is an insecure algebraic fixture, not secure messaging software. Never use these keys or parameters to protect messages.**

The prepared-sender implementation preserved the recomputing reference outputs in all 128 authored cases. Compared with operation-local hash caching, it saved 21,248 B-times-shift calls and 22,528 decryptions across 2,816 refreshes. It saved no further hash evaluations or openings. These are counted API operations, not measured latency or an asymptotic improvement.

A separate printed-order diagnostic stops at the first inconsistent snapshot. It represents an explicit interpretation of the text, not an author-confirmed vulnerability.

## Reproduce

Python 3.12 or later; standard library only. Run from the repository root:

```sh
python3 analysis/preflight.py
python3 analysis/check_study.py
python3 analysis/run_study.py --out results/fresh
python3 analysis/check_study.py --out results/fresh
python3 verify_release.py
python3 -m http.server 4583 --directory website
```

The runner refuses to overwrite an existing output directory. First outcomes, independent scalar validation, frozen inputs and a byte-identical fresh reproduction are retained. The independent checker reconstructs all 12,452 saved transitions and 188,396 message-bit probes without importing the execution kernel.

## Evidence and limits

- `PROTOCOL.md`: prospective scope, normalization and controls, frozen before scoring.
- `READING_NOTES.md` / `PAPER_READ_COVERAGE.json`: complete 74-page reading and version comparison.
- `RESULTS.md`: measured counters and negative boundaries.
- `SENDER_REUSE_NOTE.md`: conditional equivalence argument, not a new security proof.
- `EVIDENCE_SEAL.json`: immutable scientific input/code/result hashes.
- `REPRODUCTION.json`: first/fresh comparison.
- `UI_REVIEW.md`: browser checks and manual gaps.

The backend deliberately uses tiny dimensions, a small seed range, deterministic fixtures and zero noise. It excludes PCRefresh, malicious keys, network behavior, production MLS, secure memory erasure and cryptographic security evaluation. Source PDFs are linked rather than redistributed. The site replays saved evidence; it performs no live cryptography.

The application offers state snapshots, per-operation control comparisons, a finite four-stage explanation, local review notes and a source-bound JSON export. There are no third-party scripts, analytics, model services or external fonts.
