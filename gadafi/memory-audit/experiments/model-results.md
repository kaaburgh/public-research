# Abstract correctness model — 2026-12-01

Executed the same JavaScript run() function saved in coherency-model.mjs in the available V8 JavaScript runtime. No GPU or Node CLI was used. Output:

```json
{
  "checks": 1013,
  "randomizedCases": 1000,
  "expectedCounterexamples": 2,
  "seed": "0x5eed1234"
}
```

All checks passed, including expected counterexamples (not unexpected test failures). The two counterexamples show that a generic changed-chunk comparison alone can overwrite GPU data in the same chunk and cannot detect a same-value CPU store. These demonstrate missing assumptions, not a reproduced XCL bug: XCL has additional copy-back, fence and ownership paths. Randomized trials test an explicit-byte-mask oracle only, not hardware. The generation and fence tests are minimal abstract contract checks. They do not prove concurrency, resource barriers, sparse mapping, or D3D12 correctness.
