# Pass 13 — generation and multi-queue retirement contract (2026-12-04)

## Independent model

`experiments/retirement-model.mjs` enumerates all 90 interleavings of two completion steps on each of three independent queue timelines (upload, direct, download). Each timeline has its own monotonic fence; no cross-queue dependencies assumed. Mapping uses a generation and a backing ID; a recording pin holds the old record alive before a command list has any assigned fence. Unmap retires the old logical binding; a new generation may map to distinct backing while old recordings are still held. Retire only once recording pins are zero AND every recorded queue use is complete. Cancellation releases the pin without creating a fence obligation. The model rejects a stale generation, physical reuse while busy, double release/submit, nonmonotonic completion and completion beyond a submitted fence.

Executed exact selfTest body in V8:

```json
{
  "checks": 1447,
  "schedules": 90,
  "unsafeScalarCompletionStates": 252,
  "unsafeLastQueueCompletionStates": 132,
  "unsafeIgnoringRecordingPins": 90
}
```

Counterexample counts count visited states, not distinct bugs or probabilities. A scalar maximum of independent fence numbers and a last-queue-only rule both admit premature release; ignoring recording pins fails even before submit. A single transitive retirement fence can be valid if its dependency chain provably covers *all* uses, as in previous staging fixture. No unsafe GPU negative controls: the unsafe rules are evaluated only in the abstract model. Model is sequential, assumes serialized mapping/recording bookkeeping and unique physical IDs, excludes overlapping suballocation regions, atomic races, device loss, queue fence overflow and actual reserved resources. No proof of a real runtime.

## Native test source

Commit 79e1622ee262e0a7a524b9be6dfe1cf2a9c323b7 adds separate placed-buffer and three-queue pipeline tests. Aliases share the same heap offset, are sequentially activated with alias barriers and full initialization, and retain old resource/allocator lifetime. CPU gate guarantees the old submitted fence is pending at logical generation change. The generation comparison in this native fixture is illustrative; the abstract model above exercises the actual handle table contract. Pipeline has independent buffers per slot, separate upload and download queues and a direct compute queue, exact readback on every frame before slot reuse. It removes the artificial FIFO serialization between post-copy of frame i and pre-copy of frame i+1, but does not measure overlap. Uses [Microsoft resource aliasing guidance](https://learn.microsoft.com/en-us/windows/win32/direct3d12/memory-aliasing-and-data-inheritance) and [multi-engine synchronization](https://learn.microsoft.com/en-us/windows/win32/direct3d12/user-mode-heap-synchronization). Native CI result not yet observed at the time of writing. No physical GPU timing, no reserved-tile remapping, no simultaneous alias reads/writes. Next record actual CI status; if unavailable keep as unvalidated source.

## Decision

Generation checks alone are insufficient for a submitted list: old backing and descriptors need a lifetime contract spanning recording and submission. A single queue fence cannot generally substitute for a vector of independent queue fences. Do not select or implement a translator optimization from these tests alone. Existing hardware runner and upstream access blockers remain.

## CI follow-up (2026-12-04)

[Workflow run 47239881683](https://github.com/kaaburgh/public-research/actions/runs/47239881683) for exact source commit 79e1622ee262e0a7a524b9be6dfe1cf2a9c323b7 returned `status=completed`, `conclusion=success`, `event=push` in the run API. The workflow invokes Windows CTest including both new tests; individual jobs/steps/log retrieval repeatedly returned ReadTimeout, so no direct verification of individual assertions, adapter data or pending-slot counts. Do not treat aggregate CI status as measured GPU performance. Prior pass 12 direct logs remain verified. Native dGPU still not available.
