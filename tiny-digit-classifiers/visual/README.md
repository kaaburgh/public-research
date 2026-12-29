# Reusing a spectral tile for additive quantization

Research branch based on f1be7ab. EMNIST Digits **validation only**. No test files were loaded. This is a new design in this experiment, with no claim of historical priority.

## Observed non-dominated programs

|Complete ASCII bytes|Tile × 6 channels|Encoded bytes|Correct / 24000|Accuracy|Trainer / seed / step (zero based)|
|---:|---|---:|---:|---:|---|
|[154](model154.py)|3×3|55|22060|91.917%|search 46 599|
|[190](model190.py)|4×3|91|22553|93.971%|additive 52 1399|
|[227](model227.py)|4×3|127|22908|95.450%|additive 51 1399|
|[340](model340.py)|4×4|240|23084|96.183%|additive 51 599|
|[460](model460.py)|4×4|360|23164|96.517%|search 44 599|
|[700](model700.py)|5×5|600|23178|96.575%|additive 51 599|

All six files executed on every validation image with NumPy imported once per model. The exact counts matched float32 search. See [confusions, paired gains/losses and replay seconds](replay.json). No trailing newline, include imports and encoded bytes, exclude Python and NumPy. Supply upright float64 X and read p. The last 240 bytes buy only 14 examples. This small difference is unreliable after selection. The table covers the 130 recorded checkpoints, not all attainable sizes.

## From images to a hypothesis

![Training examples](errors.png)

Rows 0–9. Left to right, first four correct, four mistakes, five largest wrong margins, four closest correct calls, five examples of the most common wrong destination and its mean. Destinations 6,8,0,5,9,3,0,9,9,7. Margins use unit feature norms, not calibrated posterior probabilities. The strongest mistakes include ambiguous shapes. A crossed seven can look like the cap of a nine. The 9→7 mean has a thin upper loop. 4→9 also concentrates ink around the upper junction. Style centroids below show how strongly slant varies even within one class. Averaging can hide gaps.

![Eight K-means centroids per class](styles.png)

A synthetic bar on the 21600 train sevens changes 7→9 from 646 to 5503 (horizontal) or 733 (vertical), using 2×12 white pixels at the center. This tests orientation sensitivity. It cannot establish the fraction of natural errors caused by crossbars. Ink overlap differs between interventions. See geometry.py. On validation, baseline → 227 bytes gives 7→9 79→69, 9→7 109→54, 8→9 58→33, 4→9 75→35, 3→5 54→54. Across classes 1156 corrected and 400 newly wrong.

![Feature stages](maps.png)

Pairs of rows for 7,9,8,4. Upper row X, two gradients, six second-stage arrays grouped by input derivative, then six products in C order. Lower row six irfftn planes (first 28 columns), then pixelwise +1 finite differences for feature indices 0,1,6,9,18,21,36,56,127. Independent signed scales, gray zero. The second gradient also differentiates along the **two-component axis**. The transform is therefore more than a spatial Hessian. Multiplying by ink suppresses exterior responses. Low output indices combine broad spatial patterns with edge orientation and curvature. The input image is treated as Fourier coefficients. No physical image spectrum was measured. Maps suggest paired contour sensitivity and limited localization of small gaps. The strip also samples the two directions unequally.

![Weights](weights.png)

Original, retrained power 128, saved sine, negative logistic slopes. Class means removed per column because common shifts cancel. Last three rows per panel are 7−9, 8−9, 3−5. Original padded black. Singular values divided by Frobenius norm in svd.txt. Top three LR directions explain roughly 56% of squared norm. There is no obvious very low rank shortcut. This is not a rank-constrained accuracy test.

![Strip versus tile](tile.png)

Red shows energy magnitude (Euclidean norm) across six channels, green coverage in the first 8×8 positions, rows 7,9,8. Right, centered weight columns before and after folding. The striking flat tail of the saved 128-byte baseline motivated reusing positions. **22 of the last 71 columns have zero class range**, versus none of the first 57. Median class range falls from 1.631 to 0.145 in units of 2^63. This could partly reflect inherited initialization.

NumPy resize cycles through the flattened tile. For tile length D the effective column j is the sum of decoded columns j, j+D, ... . The 227-byte model spends 127 bytes on 72 positions, giving the first 55 two codewords each. A pair has up to 4371 unordered combinations before collisions. The 154-byte model only repeats one position. Its score mainly tests training and window choice. No extra lookup table is stored. The classifier remains linear in the extracted features.

## Tests and limits

* Frozen original scores 18798 on validation. Historical MNIST 9511/10000 and EMNIST 31116/40000 are from the parent README. The retrained 57-byte result file expected by train_emnist.py was unavailable at results/emnist-retrained.json. Its reported test accuracy was not reproduced.
* Power string from ../results/128-error-analysis.json reproduces 22152 (226 source bytes using source(4,3,power)). Final sine checkpoint ../results/128-gram-train-005.json reproduces 21953 with sin(1.75 × exponent × byte + 1). The 21978 intermediate score has no corresponding string in that file. Logistic regression on unit-normalized 128 features with intercept and C=100 reproduces 23621, with convergence warning after 100 iterations. C=1 yields 23506. Matching counts do not guarantee identical coefficients.
* With search seed 43 and 129 bytes of weights, widths 3/4/5 yield 22316/22538/22506. For matched 227-byte runs (seeds 45,46,47), strip width 4 vs 4×4 tile gives 22515/22459, 22574/22660, 22644/22767. One reversal. On 24000 examples held out from train before refitting (seed 20261230), same comparison seed 44 gives 22610/22655. The 4×3 additive control seed 51 with 72 vs 127 bytes gives 21982/22806 on this internal split. This isolates extra coding capacity at unequal size. The full 756-example gain over historical power also includes a different optimizer and selection. Internal data had been seen during earlier exploration, so neither split is pristine.
* Absolute and squared first derivatives yield 20126 and 20554 at width 5. Absolute products and gradient × second gradient peaked below 22538 in the tested windows. Simply extending the strip to 384 bytes of weights reached 22726. Small 2×3 and 3×2 tiles lost heavily at 154 bytes. These are bounded trials. More training sometimes hurt.
* Open hypothesis: allocate second codewords by discriminative benefit instead of flat order, especially for asymmetric 7/9 junctions. Any permutation cost must be charged. No explicit loop detector or writer-disjoint evaluation here.

## Replay

Python 3.12.16 on 64-bit Linux, requirements.txt. Place original train gzip files here. Image and label SHA256 respectively f7c95004d14d81af89522e67d8f0c781dfb3bd544181c81bfe1eb6b41c35b726 and 6638a6ff5fe2eefd9cca2471995b46c82986b8e4b2a70d2f5ce8e05d7edb319e. data.py follows local128.py (one transpose, per-class permutations seed 20261228, 216000/24000). For frozen replay run python replay.py. For all experiments use bash reproduce.sh in a clean copy. The stages were run separately here. Thread scheduling, BLAS and ties can change retraining. Feature cache generation took about 32 s and two logistic fits together 46 s on this host.

runs.txt fields separated by the first nine spaces are kind, width, byte count, seed, iteration, program size, train correct, validation correct, cumulative wall seconds and raw ASCII (preserve spaces). Kinds 0–7 follow search.source, 10+h denotes a tile of height h. Seeds 51/52 use additive.py and others use search.py. Search starts from ridge projection, minimizes a local diagonal quadratic cross-entropy surrogate over printable bytes in blocks then singly. Additive starts with successive residual projections and folds repeated positions during optimization. Individual experiments can be rerun independently. holdout.txt and control.txt use 192000/24000 within train. No downloaded data are committed.
