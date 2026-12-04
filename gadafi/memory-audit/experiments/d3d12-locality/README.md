# Independent D3D12 locality benchmark — initial source, pass 8

Purpose: reproduce the *shape* of the dependent-read result in [issue #4036](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/4036) without title data or translator code. Its exact source/dispatch dimensions were not provided, so this is not a reproduction of its 94–115x factor. First step of P2: read-only locality, not yet staging/coherence/fence stress benchmark.

## What is compared

The same compiled compute shader and deterministic data are used for DEFAULT VRAM (populated via UPLOAD and copy), CUSTOM WRITE_BACK L0 (CPU-filled mapped system memory), and optionally GPU_UPLOAD (CPU-filled, feature-gated). Three patterns: dependent random single-cycle traversal, group-shared dependent traversal (broadcast/cache benefit), and sequential addresses (coalesced throughput control). 64 MiB by default, 2048 lanes, 128 loads each. The data generator makes one cycle; distinct lanes start at distinct positions, but chains can visit same nodes across time. This does not reproduce game shader instruction mix, occupancy, cache flush or exact access footprint. Logical loads are not PCIe bytes, GPU timestamp duration is not single-load latency. All output lanes are compared against CPU reference after every pilot/warmup/sample; invalid timestamps, failed fence, unexpected output, low budget headroom abort. Optional unsupported GPU_UPLOAD is explicit SKIP; unsupported L0 returns 3 without claiming result. No driver setting changes. Conservative pilot rejects very slow workloads; TDR risk cannot be eliminated, use small inputs first. No game files.

Timestamp and state design follows Microsoft [timing](https://learn.microsoft.com/en-us/windows/win32/direct3d12/timing), [resource barriers](https://learn.microsoft.com/en-us/windows/win32/direct3d12/using-resource-barriers-to-synchronize-resource-states-in-direct3d-12), [heap types](https://learn.microsoft.com/en-us/windows/win32/api/d3d12/ne-d3d12-d3d12_heap_type), [committed resources](https://learn.microsoft.com/en-us/windows/win32/api/d3d12/nf-d3d12-id3d12device-createcommittedresource). GPU timings bracket Dispatch, output transfer and fence happen after it. CPU wall includes command recording, execution, output copy and fence, excludes reference computation and final comparison. Input init logged separately, not comparable as GPU time. One queue/fence per run, wait before reusing allocator. No stable power-state manipulation. DXGI usage sampled outside timing; actual physical residency remains unproven.

## Build and run

Portable oracle test on Linux/macOS:
```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```

Windows x64 Visual Studio developer shell, CMake and Windows SDK:
```powershell
cmake -S . -B build -A x64
cmake --build build --config Release
ctest --test-dir build -C Release --output-on-failure
$env:LOCALITY_DEBUG = '1'
.\build\Release\locality.exe 0 1 256 16 6 > validation.csv 2> validation.txt
Remove-Item Env:LOCALITY_DEBUG
.\build\Release\locality.exe 0 64 2048 128 8 > samples.csv 2> metadata.txt
```

First argument is DXGI adapter index (verify adapter name in stderr; software/non-discrete rejected). Debug validation requires Graphics Tools; run separately and do not compare debug performance. GPU_UPLOAD option is OFF by default; build separate directory with -DLOCALITY_ENABLE_GPU_UPLOAD=ON only with SDK exposing OPTIONS16/GPU_UPLOAD, runtime capability checked. No Agility runtime bundled. GPU_UPLOAD may be unavailable even on compatible hardware. Do not silently substitute UPLOAD. Exit 0 and COMPLETE marker required; CSV may be partial after abort. Record driver/PCIe generation and negotiated width/ReBAR state, GPU clocks/power state, OS and background load separately. Use same hardware, vary working set (1/4/16/64 MiB), threads/steps, repeated fresh processes and paired block order. Warm full dispatch before timing; caches not flushed, warm-state benchmark. For actual occupancy and physical PCIe traffic, pair with profiler in separate run. Do not report absolute GPU latency or frame FPS from this test. Validation includes exact output but not general mixed writes/aliases.

## Validation in this session

Portable oracle.hpp and oracle-test.cpp compiled with C++17 and -O2 -Wall -Wextra -Werror -pedantic on Linux, output: 524 checks passed. Checks verify deterministic permutation, cycle coverage, full-cycle return, shared starts and small explicit reference values. The test compiles only CPU code, not shader or Windows implementation. This environment has no Windows SDK, D3D12 device, dxc or cross compiler. locality.cpp has not been compiled or run; HLSL/root signatures/resource states/driver support need Windows validation before measurement. No GPU timings. Native test is an initial implementation, not a finished verified harness. Subsequent P2 stages: exact transfer/staging measurements and mixed ownership/readback tests after native read-only validation.

## Pass 10 — validation path

Exact Git blob copies of oracle.hpp (9fe6015066788ee3b0a5f43d3eaf4019e21de681) and oracle-test.cpp (906e33418fa0acfd5a0095f103a2df8686304718) were compiled again on Linux with GCC 14.2 -O2 -Wall -Wextra -Werror -pedantic and Clang 17 ASan+UBSan. Both returned 524 checks passed, no sanitizer diagnostics. Added explicit --warp-smoke mode: Windows software adapter, DEFAULT+UPLOAD staging only, 18 dispatches, exact output per lane, no GPU timings or DXGI budget claims. Normal hardware mode continues to reject software/UMA. CTest invokes the smoke test on Windows; optional LOCALITY_DEBUG=1 requires installed Graphics Tools and validates InfoQueue. No assertion of Windows correctness until the smoke actually runs. GPU_UPLOAD remains opt-in and not covered by software tests.

## Pass 11 — partial CPU writes and fence-retired staging (correctness only)

`locality.exe --warp-ownership` (software) or `locality.exe --ownership ADAPTER_INDEX` (discrete adapter) executes three variants: one staging slot / exact partial updates, three fence-retired slots / exact updates, three slots / deliberately stale whole-page upload. 24 compute dispatches each, 4 x 64 KiB pages, overlapping ordered CPU pre-write, shader UAV write, CPU post-write. Each slot is reused only after its own queue signal completes. All 65536 dwords are checked after each variant. Correct variants must be byte-exact; negative variant must match a separate stale-mirror oracle and differ at exactly 224 dwords from correct output. Records observed pending-slot peak without asserting hardware overlap. CPU upload in this test intentionally fills full staging payload; the actual CopyBufferRegion uses only the explicit range in the positive path. No timing data, no cross-queue or remap semantics, no title data. Software test is added to Windows CTest. Native hardware not yet tested.

Pass 11 CI [46781451187](https://github.com/kaaburgh/public-research/actions/runs/46781451187) passed all 3 Windows CTest tests. Correct variants: zero differing words, stale variant: expected 224 differing words. See [pass11-validation.md](../../pass11-validation.md). Native runner `python run-locality.py --self-test` passed 14 checks on Linux. Use `python run-locality.py --exe build/Release/locality.exe --output results-01 --adapter 0 --notes "driver / PCIe link / ReBAR / build commit"` after Windows build. Hardware runner not executed here.

## Pass 12 — explicit copy/direct queue dependencies

Added two ownership variants to the same test. Pre/post copies are recorded in separate COPY lists, direct compute waits on pre-copy fence, post-copy waits on compute fence, next pre-copy ordered by copy queue FIFO. Target buffer returns to COMMON on direct queue; COPY lists use buffer promotion/decay. Slot retirement waits for post-copy fence, which transitively orders earlier direct work, before CPU changes upload data or resets any allocator. All lists recorded before enqueue; queue wait/signal failure aborts without unsafe reuse. Correct and intentionally stale modes use identical CPU/GPU data and expected results as the single-queue test. No cross-queue timing claim; same resource dependencies serialize compute and copy in this fixture. Independent memory ranges and overlapping throughput remain future work. Pending CI result is not claimed as success until verified.

## Pass 13 — placed aliases and independent-resource pipeline

Two new correctness-only tests: `locality.exe --warp-alias` or `--alias ADAPTER_INDEX` creates two placed buffers at the same heap offset, activates each with an aliasing barrier and full initialization, reads back both generations. A CPU-signaled gate holds the old submission pending while the logical generation changes; old resources remain alive and the second list is FIFO-ordered. This is safe alias reuse, not a simultaneous-alias or reserved-tile remapping test; the generation comparison is illustrative rather than a production handle table. `--warp-pipeline` or `--pipeline ADAPTER_INDEX` uses separate upload, direct and download queues and one versus three independent resource slots, 24 frames each; validate every result before recycling its staging slot, with explicit fences and COMMON handoff. No timing data; pending fences alone do not prove physical overlap. CTest added both software tests; success only after actual CI log verification.
