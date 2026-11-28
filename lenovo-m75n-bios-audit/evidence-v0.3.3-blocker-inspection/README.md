# inspect_blockers.py — read-only inspection of the run-1 selection blockers

Diagnostic aid for the first real-ROM run of evidence protocol v0.3.3 (branch `run/evidence-v0.3.3-real-rom-1`,
receipt `274913f99db6b3e69a19474fd5fd507ea78e9fb8ed5bdcecad5da28c765e277b.json`). The receipt records two issues per ROM
that block selection of all three targets: `untracked_fv` (stream 0, 0x303488) and `pad_file_data` (stream 0,
0xe99260 / 0xe99240). This tool reads the receipt and both ROMs and describes those two places so that a reviewed
format-specific addition (PROTOCOL.md, root partition section) can be designed. It is not part of the protocol,
produces no verdicts and changes nothing.

* Inputs are checked against the receipt: both ROM SHA-256 must equal `artifacts.<role>.sha256 == expected_sha256`.
* `--meta`: publishable metadata only (offsets, sizes, header fields, GUIDs, SHA-256, byte statistics, signature
  offsets, result of the repository checker on the nested FV). No firmware bytes.
* `--bytes`: byte-exact copies of the enclosing FFS files, for local analysis only. Never commit these.
* Python 3.10+, standard library; imports `checker.py` from the evidence-v0.3 directory given by `--ev`.
* Tested on synthetic images (RAW file carrying an FV with a hidden target copy; pad file with data) and on the
  structure of the real run-1 receipt with erased stand-in images.
