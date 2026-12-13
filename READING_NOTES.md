# Reading notes — in progress

Paper: Fair-Weather No More: Guaranteed Efficiency in Secure Group Messaging, Bartusek, Bitansky, Dodis, Garg and Wu, CRYPTO2026 author PDF. Read lines1–1080 of4545; the remaining formal construction/proofs/references/appendix are pending. No experiment selected.

The relevant distinction is between communication, per-user computation and total group work. The basic incremental DBE construction aggregates singleton commitments/openings so Add/Remove update existing keys without rescanning the roster. A newly joining user still needs the roster. The stronger forward-secure construction retains sublinear communication but requires linear-in-group refresh computation and roster storage. Do not present it as a practical MLS implementation or as having sublinear refresh computation.

Formal guarantees are selective/passive and assumption-based (decomposed LWE; random oracle additionally for updatability). The passive adversary does not craft malicious network messages. Sender-assisted rotation and receiver erasure matter; post-compromise refresh differs from forward-secrecy refresh. The paper identifies its own common-shift zeroizing attack in AppendixA; reproducing that attack alone would not be a new advance. AppendixA is not yet read.

Read definitions4.2–4.6 carefully: index/public-key membership validation gates updates; Add-existing and Remove-wrong-key are no-ops/rejected. All ASK updates use the pre-operation mapping, even though APK returns a new mapping. Joining ASK initialized from its own secret then folds prior users; leaving ASK becomesbottom. These are implementation-sensitive invariants, not yet an authored test result or a discovered bug.

The matrix-commitment dimension4m^5 and asymptotic notation conceal substantial concrete costs. The claimed construction is implementable in principle, with parameters likely too large for practical CGKA. The author’s optimistic introductory phrasing must not become an empirical efficiency claim. Full proof reading and artifact search remain necessary before selecting substantive feasible work.

## Full reading completed

All lines1–4545 now read, including the complete hybrid proofs, references and AppendixA. Pages63 and66 visually inspected. The indexed mirror’s complete528-line text diff also reviewed: the relevant state-reset and snapshot assignment orders remain. No independent proof verification or author confirmation is claimed.

Theorem4.15/5.15 prove static, not adaptive, security of the particular constructions. Hybrid key reparametrization uses superpolynomial secret range and a leftover-hash argument; the finite backend will not model that security. Lemma5.20’s scalar statistical distance is1/(B+1); the vector argument is a union/hybrid bound. The fresh-key and refresh noise requirements are large and explicit. AppendixA gives a zeroizing strategy sketch, not an executable artifact or a result this project can advertise as new.

Implementation-sensitive details: Definition5.4 feeds the old mapping into every UpdateASK, and mapping consistency is explicit. Section6.3 instead writes the result of UpdPK back to S before invoking sender UpdSK. Section6.1 also installs new group public parameters before processing recipients. These are candidate data-flow ambiguities to audit, not a claimed break of decomposed LWE or an author-confirmed defect. The exact source is page66 (and the oracle sequence on page60), checked visually.

Section6.2 PCRefresh resets the caller’s aggregate public key tobottom before adding its fresh identity; Join returns K without an explicit decryption assignment. These observations are retained for future source discussion but excluded from the current refresh-only implementation question. Do not silently repair them and call a complete compiler reproduction. Empty-group bootstrap, collision conditioning and set/mapping notation also need explicit operational interpretation.

Selected extension: reuse the initiating party’s private, operation-local refresh preparation, while preserving the old mapping until every update is computed. A simple hash-cache control isolates reuse beyond hash memoization. The new executable backend will test exact algebraic/state conformance and actual primitive-call counts, with no secure-parameter, theorem or real-world speed claim.
