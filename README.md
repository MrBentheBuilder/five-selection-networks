# Selecting five with an additive gap of two

MrBentheBuilder, Independent Researcher • 29 December 2026

The manuscript is [Five.pdf](Five.pdf). Theorem 1 gives explicit bounds on the number of comparisons needed to place the five largest values on five fixed wires in any order. The bounds differ by at most two for every n ≥ 12. They imply U₅(n) = 3n + log₂ n + O(1).

| Inputs | 23 | 24 | 25 | 26 | 47 | 48 |
|---|---:|---:|---:|---:|---:|---:|
| Exact size | 60 | 63 | 66 | 69 | 133 | 136 |

The size lower proof invokes [SiliconRaven, TopK.lower](https://github.com/SiliconRaven/top-k-networks/blob/305a6eb98a9571ee44e6eddb5c26d8996b05fc14/TopK.lean) with the [four-output definition](https://github.com/SiliconRaven/top-k-networks/blob/305a6eb98a9571ee44e6eddb5c26d8996b05fc14/TopK/Basic.lean). The replay checks the constructions. It does not mechanically prove the mathematical arguments or rebuild the cited Lean theorem. The paper describes the role of AI assistance and distinguishes the results from earlier work. No priority or peer-review claim is made.

## Verify

Use Python 3.10 or later with assertions enabled. No Python dependencies outside the standard library are needed. From the extracted directory run

    python -B verify.py
    python -B verify.py --full

The first command checks SHA-256 hashes when the supplied manifest is present. It compares the two circuit lists printed in the typesetting source with the data files, then checks every five-element subset at widths 12 through 26, 47 and 48. It tests both 47-input restrictions and the anchor condition used in Theorem 1. It also checks sizes and samples the generator. Sampled tests are diagnostics. The induction in the paper proves the unbounded construction.

The full replay also needs rustc with edition 2021 support on a 64-bit platform. It writes temporary executables and runs the following additional checks.

* binary.py and project.rs independently test all 67,108,864 binary assignments at 26. The latter also tests the 52 single-input projections and the effect of deleting or reversing each gate.
* audit.rs reconstructs the tournament and the times at which the losses enter the previous circuit. It tests each pair of doubled leaves with all choices of the fifth occupied position. It checks the expansion to 47 and the five steps through 708.
* direct.rs checks the five main expansion steps independently, starting immediately after the initial pairs and replaying the tournament. The last step checks 21,931,184 cases. When no loss is lit, the structure alone reduces correctness to the preceding network.

The two lists at 26 and 48 suffice for the exact results and the uniform gap. Theorem 4 uses the extra lists through 708. The other 47-input restriction in the tests is obtained by deleting wire 26 in n48.txt and renaming 47 to 26. The distributed n47.txt instead deletes 47.

## Generate

    python -B family.py 26
    python -B family.py 708
    python -B family.py 1410

Any integer width at least 12 is accepted. Standard output is the comparator sequence. The width and number of gates go to standard error. Each token a:b places the smaller entry on a and the larger on b. Number from zero and select wires 4 through 8 inclusive. At intermediate widths the program prunes the larger stored tournament. Above 708 it uses the anchor at 707. The generator targets size and makes no depth guarantee. It does not guarantee an optimal network at unlisted widths.

## Files and reuse

The networks folder contains one plain-text list per stored width. Five.tex is the source for the paper and can be compiled with Tectonic. See LICENSE-DATA.md for the CC BY 4.0 terms covering the paper and data, and LICENSE-CODE.txt for the MIT terms covering code.
