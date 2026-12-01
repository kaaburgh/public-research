# Refresh matrix driver validation — 2026-12-01

Ran exact pure parseBench/makePlan/selfTest functions in V8. Initial test caught an overly broad FAILED regexp matching the success text `0 failed`; fixed and reran, including Windows CRLF fixture. Native Windows CLI, Cargo, file I/O and process runner not executed. No measured performance.

```json
{
  "checks": 16,
  "runs": 24,
  "blocks": 6
}
```

Run `node experiments/run-refresh-matrix.mjs --self-test`, then on Windows from a trusted checkout `node experiments/run-refresh-matrix.mjs --run C:\\src\\VIctory-NVIDIA C:\\results\\refresh-a-b 6`. Destination must be new, preferably outside checkout. The first run may compile; timed measurements occur inside the existing test. Record power/affinity/driver manually. No real results yet. Review stdout/stderr before drawing conclusions; failure halts rather than silently dropping samples.
