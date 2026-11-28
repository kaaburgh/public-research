# v0.3.3 validation status

Implementation and test source commit: `caeea7a9c3fa4a4159d58c506fe400e947475189`. Static check against the published GitHub source: all 151 mutation definitions have the expected anchor multiplicity (one, except intentional two-site z05). 176 test methods are present (127 inherited + 41 PR #9 + 8 new). This is not an executed test count.

The local container is fresh and cannot resolve github.com; direct archive/raw download was unavailable. Original ROMs and local historical v1 inputs are absent. Full unittest execution and mutation execution remain unverified for this version; do not carry over PR #9's successful baseline or mutation results. Further limited local checks, if performed, are recorded separately.

No real-ROM derivation or six-hash match is claimed. Intended next step: diagnostic real-ROM replay after verifying the regression tests.
