# v0.3.3 validation status

Implementation and test source commit: `caeea7a9c3fa4a4159d58c506fe400e947475189`. Static check against the published GitHub source: all 151 mutation definitions have the expected anchor multiplicity (one, except intentional two-site z05). 176 test methods are present (127 inherited + 41 PR #9 + 8 new). This is not an executed test count.

The local container is fresh and cannot resolve github.com; direct archive/raw download was unavailable. Original ROMs and local historical v1 inputs are absent. Full unittest execution and mutation execution remain unverified for this version; do not carry over PR #9's successful baseline or mutation results. Further limited local checks, if performed, are recorded separately.

No real-ROM derivation or six-hash match is claimed. Intended next step: diagnostic real-ROM replay after verifying the regression tests.

## Limited local checks

Python 3.13.5: **20/20 isolated scenario checks passed** on source definitions copied from the published commit (Invalid, Checker.run, state, historical_status, aggregate_historical), with a stub for Checker._run and synthetic component rows. Covered normal return, ordinary internal errors, non-ASCII exception class sanitization, preservation of structural Invalid, propagation of KeyboardInterrupt, diagnostic coordinates and lineage, unknown/blocked targets, equivalent-class refutation, refutation assurance precedence and aggregation order. This is an isolated snippet check, not execution of the committed full modules or the 176-test suite. Full-module integration and mutation execution are still outstanding.
