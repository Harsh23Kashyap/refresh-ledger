# Prepared refresh: prospective executable conformance study

Status: frozen before any study outcomes. Paper: Bartusek, Bitansky, Dodis, Garg and Wu, *Fair-Weather No More: Guaranteed Efficiency in Secure Group Messaging*, author PDF SHA2569024ab446185e5330202b6fb5e65d93a225da78909b24e124d831370eab2645b. Full74 pages/4545physical layout lines read. Mirror November12 upload has different PDF bytes; complete528-line extraction diff reviewed, with definition-symbol/font/spacing differences and the relevant instruction orders unchanged. No official executable artifact identified in scoped exact-title GitHub and author/coauthor resource searches; absence not proven.

## Question and extension

Can an implementation reuse the sender’s already-computed private refresh preparation while preserving every output of Construction5.10, with explicit immutable input snapshots? This is a local implementation extension. It does not solve sublinear forward-secure refresh, change per-user random shifts, or establish security for modified parameters.

The paper’s sender computes the next public-key mapping in UpdPK, then runs UpdSK for itself. A recomputing implementation derives the same shifts and public keys again. Candidate `prepared` reuses that operation-local seed/next mapping, recomputes its own new aggregate opening from the next mapping, and updates its secret once. Other recipients receive only the original refresh ciphertext and use the old mapping. No private preparation is transmitted or retained beyond the operation.

## Arms

1. `recompute`: Construction5.10 primitive flow, using a preserved pre-refresh mapping for every recipient; all sender/receiver computations repeated.
2. `hash-cache`: same correct snapshot discipline; sender’s H(seed,index) values are cached only within that one operation, but public-key shifts and refresh-seed decryption still repeat. Strong control for simple hash memoization.
3. `prepared`: sender reuses its local preparation, avoids its redundant seed decryption, H evaluations and B-times-shift computations. Aggregate openings still rebuilt for each recipient; no asymptotic improvement claimed.
4. `printed-order`: diagnostic interpretation of Section6.3’s assignment order: UpdPK overwrites S, then sender UpdSK receives that updated S and updated pk with the prior secret/aggregate key. Remaining recipients also receive the post-refresh mapping as suggested by the Section6.1 global update ordering. This diagnostic is not a secure baseline. Stop it at its first invariant failure; do not propagate invalid states and count cascades as independent bugs.

All arms normalize the text’s set-versus-mapping notation to index→public-key maps and begin from a consistent nonempty group. PCRefresh is excluded: Section6.2 has additional state-initialization questions that this study does not resolve. No malicious network, delayed/dropped messages, corrupted-key attacks or production MLS behavior are simulated. Differences from pseudocode are explicit rather than silently repaired.

## Exact algebraic test backend

Use q=65537, n=2,m=3, B=I2, two-coordinate secret r and three-coordinate per-index verifier v. These do NOT instantiate Fact3.5: mhat=2 instead of4m^5, B is not decomposed-LWE distributed, there is no compression/security, and ciphertext error is zero. The backend tests equations and compiler data flow only.

For a singleton public key t at index j, deterministic C_j is a2×3 matrix with small SHAKE-derived entries. Define z_(j,i)=1[j=i]t−C_j v_i modq. Then C_j v_i=1[j=i]t−B z_(j,i) exactly. Keys satisfy t_i=B r_i+p−A v_i. Aggregate C and z are singleton sums. Encryption/decryption follow the paper’s arithmetic with e=0. Every consistent current member must decrypt both message bits exactly. Public test secrets/seed values are fixtures, never real user keys.

Hash H maps an8-bit seed and index to a2-bit shift, using SHAKE as deterministic fixture generation, not a proof-quality random oracle or a secure refresh parameter. A new operation consumes a prospectively generated seed. All randomness and schedule choices are fixed inputs shared across arms. No tuning after scoring.

## Cohort

4 initial group sizes (2,4,8,16) ×8 input seeds ×4 schedule families =128 authored cases. Each has32 operations. Families: refresh-only, alternating churn, grow-and-contract, rotating initiator. Membership changes are valid, never empty; each operation records an existing initiator and legal add/remove target. Removed members retain their last individual key and rejoin through the stated join-aggregation procedure. No PCRefresh. Initial parameters, key-generation vectors, operation seed coins and schedules are pinned before scoring. These are synthetic conformance fixtures, not a natural benchmark.

## Endpoints and accounting

Primary: count of complete cases where `prepared` equals `recompute` at every step, including mapping, aggregate public key, every current individual/aggregate secret state, refresh ciphertext and both-bit decryption outcomes. Any discrepancy is a failure, not something to average away. Compare `hash-cache` on the same criterion. Diagnostic: first printed-order invariant failure with exact source step; no generic upstream vulnerability claim.

Secondary: actual executed call counts for H, B-times-shift, Com, Open, Enc and Dec, broken down sender/recipients. Counters increment only at their functions. Report candidate versus both correct controls; initialization and membership work separate from refresh work. No hardware time, bandwidth byte size or full-lattice primitive cost is inferred from these counts. Refresh remains O(group size) per party, and aggregate group work may be quadratic.

Checker independently reconstructs verifier/commitment definitions, membership/key consistency, aggregate commitments/openings, every refresh ciphertext’s decrypted seed, saved message-bit witnesses and counter formulas from the saved state transitions. It may not import the runner/kernel. Include separate tiny non-cohort controls for the commitment identity and correct two-member refresh before scoring. Freeze input generator, inputs, runner and checker in Git before the study runs. Fresh full run compares all nontiming scientific bytes. Preserve every failure. No significance interval is required for a deterministic authored conformance census.

### Pre-execution accounting clarification

Counters are named API calls in the algebraic implementation, not inner scalar arithmetic or hardware measurements. `Open` internally evaluates the deterministic commitment definition; that internal arithmetic is not an additional standalone `Com` API call. `H_requests` counts cache lookups as well as evaluations; `H` counts actual SHAKE evaluations. The sender and recipients are counted separately. Fixture initialization uses closed-form sums and is not timed or included in operation-call totals. Every recipient’s own opening is recomputed once in addition to the sum, equally across all arms. Two-bit validation probes are excluded from algorithm-call totals and checked independently.

For the printed-order diagnostic, the sender reads UpdPK’s returned mapping; after its UpdSK, the sender’s returned mapping is installed globally, and the remaining recipients read that mapping. This tracks Section6.1’s stated installation order. Its first invalid state is retained and the arm stops. This remains an explicitly normalized interpretation of printed pseudocode, not an author artifact or author-confirmed defect.
