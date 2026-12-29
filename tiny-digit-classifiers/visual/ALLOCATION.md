# Do important coefficients deserve more bytes?

Follow-up to the spectral tile experiment. The observed frontier changes at 340 bytes only. [best340.py](best340.py) scores 23110/24000 (96.292%) vs 23084 previously. The winner is a conventional 4×4 cyclic tile, seed 71. At 227 bytes the earlier [model227.py](model227.py) remains best (22908). These are selected validation maxima. No test access.

## Experimental design

Use the parent visual environment and data.py cache. Run bash allocation.sh for a fresh experiment or python paired.py and python check_best.py for frozen replays. Scripts are in this directory. The training stages were run separately in parallel with OPENBLAS_NUM_THREADS=1. Logs include seed, step, elapsed seconds, scores and source. Float32 search can change with BLAS and hardware.

Screen on a 192000/24000 partition of the original 216000 (permutation seed 301272). A ridge teacher fits 32000 training rows. On another 16000, score each coefficient by squared residual error in the margin between the true label and closest competitor after successive codeword projections. Weight small absolute margins more, triple weight on 7→9, 9→7 and 8→9. This diagonal proxy ignores cross-feature cancellation. Ranking uses seed 411. Enumerate ordered index lists covering one axis with up to two extra entries, subtract index syntax from payload, then train the proxy winner per axis with the same residual optimizer and batches as the control. Compare final step 1399. Two checkpoints per fit.

Mean correct on the internal 24000, seeds 61–63.

|Layout|227|340|
|---|---:|---:|
|Plain cyclic|22731.0|22987.7|
|First spatial axis|22618.0|22936.0|
|Second spatial axis|22632.3|23047.7|
|Axis of size 2|22458.7|22875.3|
|Axis of size 3|22665.7|22959.0|
|Transpose|22600.0|—|
|Reverse rows|22521.3|—|
|Uncharged per-feature allocation|22743.3|—|

The last row is a heuristic diagnostic, not an upper bound or a runnable compressed model. It gives the allocator 127 bytes plus free index choices (one to four per feature), only +12.3 examples on average. Its source size is null. See oracle.py for reconstruction. [Internal logs](internal.jsonl) cover 39 fits. The extra transpose and reversal entries are labeled by indexing fragments.

## Fixed comparisons on the original validation split

Freeze the best explicit axis from each budget, refit on 216000 with new seeds 71–73. The 227 layout uses 115 bytes plus syntax for [:4,:3,:,[0,1,2,2]] vs 127 plain. The 340 layout uses 229 plus [:4,[0,3,2,1,1,2]] vs 240 plain. All programs include imports. [Confirmation logs](confirmation.jsonl) contain 12 fits. Compare paired runs at the same final iteration, not the best checkpoint.

|Budget|Seed|Plain|Allocated|Delta|
|---:|---:|---:|---:|---:|
|227|71|22753|22734|−19|
|227|72|22871|22724|−147|
|227|73|22862|22771|−91|
|340|71|23110|23071|−39|
|340|72|23068|23062|−6|
|340|73|23108|23048|−60|

[Paired counts](paired.txt) list size, seed, plain and allocated vectors (correct, 7→9, 9→7, 8→9), gained, lost. At 227 bytes 9→7 improved every time, from 81/62/70 to 66/50/63, but total accuracy fell by 0.357 pp. At 340 bytes the internal improvement of 60 examples reversed to −35 (−0.146 pp). Repeated seeds share examples. Neither split gives a fresh final test. There is no evidence for replacing cyclic reuse with this particular error proxy and layout family.

Verification used all validation images via matrix replay, direct execution every 113th example for each confirmation checkpoint and full source execution for both new session maxima ([timings](direct.txt)). The 26-example improvement at 340 is a seed result, not evidence for the allocator.
