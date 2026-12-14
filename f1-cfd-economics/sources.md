# Evidence register

As of 2026-12-14. Links below were re-located during migration unless marked pending. Do not treat search leads as verified data.

| ID | Source | Evidence / limitations |
|---|---|---|
| S01 | [Lee, Song, Kim, Computation 14(11), 279 (2026-11-06)](https://doi.org/10.3390/computation14110279), [HTML](https://www.mdpi.com/2079-3197/14/11/279) | §3.2 and tables 7, 10–13; 140M-cell F1 exterior aerodynamics fixed-iteration benchmark. Single recorded timing per configuration, no energy readings, no repeated runs or kernel profiles. Four CPU sockets per node, HT off, four nodes over 200 Gbps IB for 512 cores; GPU PCIe/NVLink. |
| S02 | [FIA 2027 Section F Issue 02, 2026-12-10](https://www.fia.com/system/files/documents/fia_2027_f1_regulations_-_section_f_operational_-_iss_02_-_2026-12-10.pdf) | F4.4 (p13), F4.6 (p17); Appendix F2, 2028 changes, F4.9–F4.11 (p69 TDP table). CPU-only restricted solver through 2027; 2028 X=125 kW, Y=1, use FIA TDPL not necessarily vendor TDP. |
| S03 | [Williams Senior CFD Methodology Engineer](https://careers.williamsf1.com/job/senior-cfd-methodology-engineer-in-grove-jid-258) | OpenFOAM development, numerical solver optimization for ATR efficiency, meshing and turbulence; direct evidence of incentive, not team size or spending. |
| S04 | [AMD 2022 Mercedes announcement](https://ir.amd.com/news-events/press-releases/detail/1060/amd-epyc-processors-deliver-competitive-computing-edge-to-mercedes-amg-petronas-formula-one-racing-team), [case study](https://www.amd.com/en/resources/case-studies/mercedes.html) | Vendor reports 20% CFD performance improvement; halved iterative turnaround also reported, different metrics; not controlled evidence of incremental R&D. |
| S05 | [HPE 2025 Mercedes](https://www.hpe.com/us/en/newsroom/blog-post/2025/10/beyond-the-grid-how-true-partnership-drives-success-for-mercedes-amg-petronas-formula-one-team-and-hpe.html) | Vendor describes up to 50 TB/week and target ~30% design simulation boost; distinguish target from measured outcome. |
| S06 | [NVIDIA H200 specifications](https://www.nvidia.com/en-us/data-center/h200/) | NVL up to 600 W, SXM up to 700 W; configurable. |
| S07 | [Lambda pricing](https://lambda.com/instances) | H100 PCIe $3.79/GPU-h as seen 2026-12-14; other crawl $3.29. Must verify actual 4-GPU availability, NVLink topology, region, minimum billing. |
| S08 | [Sabalcore pricing](https://www.sabalcore.com/hpc-services/pricing/) | CPU core-hour billing; prior $0.10–0.14 range to recheck against actual plan. |
| S09 | [Oracle price list](https://www.oracle.com/cloud/price-list/) | Previous $0.044 physical core-hour scenario not revalidated for matching shape/currency; OCPU/vCPU semantics and CPU performance differ. |
| S10 | [FIA regulations index](https://www.fia.com/regulation/category/110/technical-regulations) | Financial rules and historical editions; exact applicable cost cap and allocation treatment to verify. |
| S11 | [NVIDIA H100 product family](https://www.nvidia.com/en-us/data-center/h100/) | 350 W assumed for benchmark 80 GB PCIe H100; distinguish NVL 94 GB and SXM. Exact SKU datasheet pending. |
| S12 | Intel Xeon Gold 6448H | 250 W/socket from prior discussion; exact Intel spec URL and configured TDP to revalidate. |

## Unresolved sources / leads from previous discussion
- 2023 FIA representative Dominic Harlow on core-hour comparability for accelerators: recover original interview and context; motivation not yet primary-source verified in this migration.
- H200 NVL $3.95/GPU-h median, H200 SXM $3–6/GPU-h; recover marketplace, date, SKU, topology.
- Autosport approximate 100-person aero department, reported Haas below cap and Williams legacy infrastructure burden; verify exact articles and dates.
- Audi/Racing Bulls/Red Bull methodology roles and salary estimates; collect actual vacancy descriptions, archived dates and credible compensation sources. Glassdoor is weak evidence.
- Ansys Volvo (2.5x), DrivAer (2–8x), Honda (34x) vendor benchmarks: recover original cases and cost/accuracy definitions before use.
- Ansys GPU licensing, Red Bull Ford Oracle powertrain cloud example (not aero), AI surrogate example 0.142 vs 280 s: recover primary sources and scope. No numerical conclusions depend on these leads.