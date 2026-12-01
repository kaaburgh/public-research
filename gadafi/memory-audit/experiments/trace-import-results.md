# Trace importer self-test — 2026-12-01

Executed the exact analyzeTrace/selfTest function bodies in V8 (not Node CLI). Fixture generated independently using verified exporter schema. No real trace or hardware measurements.

```json
{
  "checks": 15,
  "completeIntervals": 2,
  "firstFrame": {
    "frameUs": 20,
    "recordedGpuUnionUs": 20,
    "hostSpanUnionUs": 20,
    "waitUnionUs": 12
  },
  "warnings": [
    "2 events lost; coverage incomplete",
    "1 malformed events ignored"
  ]
}
```

Tests exercise frame clipping, overlapping GPU/host/wait intervals, metadata, malformed events, ignored wake flows, lost-event warning, missing GPU timestamps and partial frames. The CLI file-reading wrapper is unexecuted in this environment. No claim of full Chrome trace compatibility or actual dependency analysis.
