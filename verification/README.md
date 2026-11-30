# Finite verification

The executable checks verify the explicit circuits and the interval identities used in the capacity proofs. The universal lower bounds are analytical results. Exhaustive finite checks do not replace those proofs, establish a sharp constant, or certify originality.

## Reproduce the checks

From the repository root, use Python 3.10 or later:

```bash
python verification/run_all.py
```

Only the Python standard library is required. To record the printed output in a file:

```bash
python verification/run_all.py --output verification/results.json
```

The [recorded result](results.json) was obtained by this command. It reports the Python version, finite domains, and actual case counts. A check failure raises an exception and gives a nonzero process exit status.

The programs can also be run individually:

```bash
python verification/routing.py
python verification/check_geometry.py
python verification/profile_routing.py
```

## What the routing checks cover

[routing.py](routing.py) generates every SWAP layer in the [constructions](../science/constructions.md). Its legality check rejects a repeated register within a layer, an unknown register, a self-SWAP, or a gate spanning more than one ring edge. Four deliberately invalid circuits check these failure paths.

Each data and ancillary register starts with a distinct symbolic input label. The program composes all SWAPs and compares the resulting complete permutation with the required data translation and opposite ancillary permutation. A SWAP circuit implements the same register permutation on arbitrary quantum states and references, so this is an exact check of each generated unitary, without a restriction to computational-basis input states. Restoration of an initialized state follows separately from its invariance under the verified ancillary permutation.

The checks also count depth and gates directly and compare them with the formulas. Balanced cases verify both the ancillary budget and the uniform upper bound $`D\le6F(n,k,m)`$.

| Domain | Cases |
|---|---:|
| Every nonempty anchor subset for $`2\le n\le9`$, every $`1\le k\lt n`$ | 7,136 |
| Every path rotation for $`2\le n\le64`$ | 2,016 |
| Balanced circuits for $`2\le n\le32`$, $`0\le m\le2n`$, $`1\le k\le\lfloor n/2\rfloor`$ | 11,440 |
| Balanced maximum-gap identities | 527 |
| Deliberately invalid layers rejected | 4 |

Across the generated circuits, **408,047 layers** and **3,652,359 SWAPs** are checked. The finite domains include one anchor, dense anchors, wraparound segments, unequal gaps, more allocated work than sites, and the ancilla-free branch.

Optional command-line limits change the routing domains:

```bash
python verification/routing.py --max-n 9 --path-max-n 64 --balanced-max-n 32
```

The arbitrary-subset enumeration is exponential in its first limit.

## Prescribed-capacity compiler

[profile_routing.py](profile_routing.py) generates every local SWAP layer of the [prescribed-profile construction](../science/prescribed_capacity.md). The program computes the radius with a sliding-window algorithm and compares it with an independent direct backward-window oracle.

Each data, initialized, borrowed endpoint and rail qubit has a distinct input label. The expected output is the **complete** permutation $`T_k\otimes\Pi_A\otimes I_B`$: data shift, selected initialized labels cycle among blocks, and every borrowed label returns to its original register. Thus the check tests more than return of zero values. Invariance of the selected identical zero product supplies initialized-state return; arbitrary superpositions and reference correlations follow from the register-permutation identity.

The default run covers:

| Domain or check | Actual coverage |
|---|---|
| Exhaustive profiles | Every site capacity in $`\{0,1,2\}`$ for $`2\le n\le7`$, every $`1\le k\le\lfloor n/2\rfloor`$, both shift orientations |
| Reproducible random profiles | 12 profiles for each $`8\le n\le80`$, capacities in $`\{0,1,2,3\}`$, both orientations; seed 271828 |
| Co-located capacity family | $`n=s^2,k=s`$, $`s`$ qubits at each of $`s`$ anchors, for $`5\le s\le12`$, both orientations |
| Complete generated circuits | 20,632, including 1,170 profile circuits and 19,462 path fallbacks |
| Legal layers and SWAPs | 201,130 layers and 2,057,592 SWAPs |
| Resource checks | Depth at most $`25\Phi`$, borrowed width at most $`5nk`$, SWAPs at most $`15nk`$ |
| Return failure detection | Removing the final relocation-return layer is rejected |

The cases include insufficient total initialized capacity, multiply occupied sites, a block of length exactly $`k`$ with no internal rotation, and rails crossing the wraparound bond. The maximum observed depth divided by $`\Phi`$ is 14. These finite values do not establish an optimal constant.

The uniform rail compiler includes a borrowed qubit at each endpoint site as well as every intermediate path site. A physical path of length $`\ell`$ therefore uses $`2\ell+3`$ SWAPs, including on-site endpoint gates. The code and written ledger use this same convention.

Optional limits and a separate result file are supported:

```bash
python verification/profile_routing.py --max-n 7 --random-max-n 80 --samples 12 --output profile-results.json
```

These are finite implementation and resource checks. The general proof of the profile construction and the analytical arbitrary-circuit lower bound have their separate roles.

## What the geometry checks cover

[check_geometry.py](check_geometry.py) checks every ring size $`4\le n\le100`$ and every pair $`1\le D,k\le\lfloor n/4\rfloor`$. It verifies the exact proof's decrease of mixed data factors and the approximate proof's increase of the target rank exponent. It also verifies patch homogeneity, disjointness, the charged one-sided window, and the multiplicity with which every site appears after translating the cut.

| Identity or boundary | Cases |
|---|---:|
| Ring sizes | 97 |
| $`(n,D,k)`$ entropy-count and rank-count identities | 20,225 |
| Cut-patch geometries | 1,225 |
| Translated-window multiplicity identities | 1,225 |
| Rank cases with $`D=\lfloor n/4\rfloor`$ | 1,225 |
| Rank cases with $`k=\lfloor n/4\rfloor`$ | 1,225 |
| Both equalities at once | 97 |
| Touching disjoint patches with $`n=4D`$ | 25 |
| Injective causal neighborhoods with $`4D\lt n`$ | 1,200 |

The equality $`D=\lfloor n/4\rfloor`$ is permitted by the capacity proofs. The index-based gap proof uses the different, strict condition $`4D\lt n`$ to leave an injective neighborhood and a seam. The program checks both conventions explicitly.

## Proof dependencies that are not numerical checks

The [exact proof](../science/exact_capacity.md) uses an exact circuit factorization, data processing for mutual information, and finite-dimensional entropy inequalities. Its allowance for arbitrary mixed and correlated initialized work follows from the written patch lemma.

The [approximate proof](../science/approximate_capacity.md) uses a flat input rank, a bound on the target's largest eigenvalue, and a rank-projector measurement. Its error threshold and cancellation of arbitrary borrowed dimensions follow from those analytical comparisons.

The [placement proof](../science/placement.md) uses the local QCA-index stability theorem of Ranard, Walter, and Witteveen. The geometry program checks the finite interval used in the lift; it does not numerically verify the external theorem.

The [related-work account](../references/RELATED_WORK.md) identifies the primary sources and separates inherited ingredients from the capacity statement. Literature comparison, proof checking, and executable finite validation supply different kinds of evidence.
