# Trace-accounting self-test, 2026-12-01

Executed selfTest() in available V8 JavaScript runtime. No Node CLI or GPU used. Synthetic time units, not performance measurements.

```json
{
  "checks": 9,
  "fixture": {
    "frame": 20,
    "gpuBusy": 15,
    "gpuIdle": 5,
    "cpuBusy": 10,
    "cpuGpuOverlap": 5,
    "waitUnion": 10,
    "waitGpuOverlap": 10,
    "waitReasons": {
      "read": 6,
      "ring": 6
    }
  }
}
```

Overlapping waits have union 10 units, although their per-reason totals sum to 12. GPU intervals sum to 20 but union is 15. The model checks interval accounting only; no critical-path inference, no driver behavior, no runtime profiling.
