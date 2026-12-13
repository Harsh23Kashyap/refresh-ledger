# Application review

Native in-app browser checks, 2026-12-13. Scientific verification and browser interaction coverage are separate.

## Completed

- All 128 trace selections, each with Recompute, Hash cache, Prepared sender and the printed-order diagnostic: 512 rendered views checked for matching context and policy.
- All 32 operations of a representative 16-member trace navigated; all six API chart selections exercised.
- Real JSON download compared with saved selected operation, preceding state, three correct control records and the saved note. Private proof retained outside the public runtime.
- Notes Save, reopen, Cancel and Escape exercised. The actual export retained the saved text after a cancelled edit.
- Snapshot-mismatch shortcut, correct-policy return, previous/next, finite flow playback and stage stepping exercised.
- Dark/light theme switching checked. No browser error/warning logs on the clean main-port run.
- 320, 390 and 800 CSS-pixel widths: document width matched viewport, no page-level horizontal overflow. Phone review dialog and explorer visually inspected.
- Actual missing study-index HTTP404 displayed a Retry control; restoring the file and clicking Retry loaded the real trace.
- Axe 4.10 on the loaded application: zero violations and 42 passes in light mode; zero violations in dark mode. Ten contrast nodes (SVG labels and symbolic arrows) remain manual checks, not certified passes.
- All 132 release files, all 128 source/input projections, 12,452 transitions and all 140 scientific seals verified independently of UI testing.

## Defects found and fixed

The mismatch shortcut changed the displayed policy without updating the checked radio; choosing the already-checked Prepared control then did nothing. Rendering now synchronizes the radio, and native return/navigation passed.

The operation slider had no accessible name because its enclosing label also contained an output element. It now has an explicit name.

Axe flagged role=status on figcaption. The caption now uses aria-live=polite with its native semantics; the repeated audit has no violations.

## Explicit gaps

No spoken screen-reader session, OS reduced-motion emulation, full SVG contrast certification, true browser zoom, all-browser compatibility or user study is claimed. Motion has source-level finite timers, visibility/intersection stops and prefers-reduced-motion handling, but those do not substitute for an OS assistive-technology test. No secure cryptographic deployment or measured runtime comparison is implied.
