# Catalytic Quantum Routing

## How much reusable workspace makes a quantum shift fast?

Translating every quantum register around a ring by one site is a local target operation, yet a circuit without initialized work needs depth proportional to the ring size. A second set of registers can carry an opposite flow and make the translation shallow. This project quantifies the intermediate regime: the optimal depth when the amount of initialized work and the translation distance both vary.

The data occupy an $`n`$-site ring and move by $`k`$ sites, where $`1\le k\le\lfloor n/2\rfloor`$. Gates are unitary and geometrically nearest-neighbor. Initialized work must return to its specified state; borrowed work must undergo the identity channel, including preservation of its reference correlations. Two depth laws address complementary hardware choices: optimize the locations of $`m`$ initialized qubits, or keep the complete site-by-site capacity profile fixed.

## Main result

Define

```math
F(n,k,m)=
\min\!\left\{n,\;
k\max\!\left(1,\frac{n}{m+1}\right)\right\}.
```

The optimal exact depth satisfies

```math
\frac{F(n,k,m)}{12}
\le D_{\mathrm{ex}}^*(n,k,m)
\le 6F(n,k,m).
```

This converse permits arbitrary fixed mixed and spatially entangled initialized states, as well as arbitrary borrowed work. The upper bound uses a pure product state and explicit SWAP circuits.

For product-pure initialized work, the same scaling survives any joint output diamond error $`\epsilon<1`$, with the sharper lower bound

```math
\frac{F(n,k,m)}4
\le D_{\mathrm p}^*(n,k,m;\epsilon)
\le6F(n,k,m).
```

The diamond norm is unhalved, so its maximum channel distance is two. The error includes initialized-work return and all output correlations. The constants are safe finite-size bounds, not claimed optimal constants.

### The capacity mechanism

In the shallow regime $`D,k\le\lfloor n/4\rfloor`$, the exact converse gives

```math
12Dm\ge nk.
```

For product-pure work at error below one, every backward interval of $`D`$ sites must contain at least $`k`$ initialized qubits, giving $`Dm\ge nk`$. This condition counts capacity, rather than only the distance to the nearest initialized site.

For example, take $`n=L^2`$ and $`k=m=L`$. With evenly placed work, both the travel distance and the largest spacing between initialized sites are of order $`L`$. The capacity bound still forces depth of order $`L^2`$. This is the intermediate regime that the total-workspace theorem resolves.

## Circuits and physical resources

### Prescribed capacity at every site

Let $`m_i`$ initialized qubits occupy site $`i`$. Let $`R_k(\mathbf m)`$ be the shortest length for which every cyclic window contains at least $`k`$ initialized qubits, with $`R_k=+\infty`$ if the total is below $`k`$. For known product-pure initialized work and full joint-output diamond error $`0\le\epsilon<1`$,

```math
\Phi=\min\{n,\max\{k,R_k(\mathbf m)\}\},
\qquad
\frac{\Phi}{4}\le D_{\rm prof}^*\le25\Phi.
```

The [profile theorem and compiler](science/prescribed_capacity.md) attain this order with exact local SWAP circuits. They collect $`k`$ initialized qubits within short blocks, save each block's outgoing data, rotate the remaining data, receive the previous block's tail, and undo the temporary relocation. All borrowed quantum information returns to its original register. The construction pays at most $`5nk`$ borrowed qubits and $`15nk`$ SWAPs; distinct registers at one site can operate in parallel.

For example, put $`s`$ initialized qubits at each of $`s`$ anchors spaced by $`s`$ sites, with $`n=s^2`$ and $`k=s`$. Then $`R_k=s`$ and optimal depth is $`\Theta(s)`$. Repeating one-register-per-anchor counterflow would cost $`\Theta(s^2)`$. The difference uses both the available co-located capacity and the charged borrowed rails.

### Circuits when placement can be chosen

Two exact constructions give the upper bound:

| Construction | Initialized qubits used | Depth | SWAP gates |
|---|---:|---:|---:|
| Stable block exchange on a path | $`0`$ | $`n-1`$ | $`k(n-k)`$ |
| Counterflow through balanced anchors ($`m\ge1`$) | $`a=\min(m,n)`$ | $`k(\lceil n/a\rceil+1)`$ | $`k(n+a)`$ |

The implementation uses the shallower circuit. For an arbitrary anchor pattern with largest cyclic spacing $`g`$, the counterflow schedule has depth $`k(g+1)`$. Its complete action is a data translation and the opposite permutation of the anchor registers. Any initialized state invariant under that ancillary permutation is returned, including identical mixed product states.

### Run the right shift

1. **Choose the schedule.** Compare the depths in the table. For [counterflow](science/constructions.md#one-step-with-arbitrary-anchors), place up to one initialized qubit per site at the balanced anchors given in the [placement rule](science/constructions.md#balanced-placement-and-the-frontier). Initialize them in the same pure state, independently of the data and borrowed registers. Leave extra work registers idle.
2. **Run a counterflow step.** First swap each anchor qubit with the data register at its site, all in parallel. Each segment runs from the data site just right of one anchor through the next anchor's data site. In parallel across segments, sweep adjacent SWAPs from each segment's right end to its left end, advancing one edge per round and stopping finished segments. In the last layer, swap each anchor qubit with the data register one site to its right. Reduce site indices around the ring and repeat the step `k` times.
3. **Run the path alternative when chosen.** Label the first `n − k` input registers `A₁` through `Aᵤ`, with `u = n − k`, and the last `k` registers `B₁` through `Bₖ`. For each `Aᵢ` and `Bⱼ`, schedule the adjacent SWAP on the zero-based edge `(i+j−2, i+j−1)` in round `u−i+j`. Apply each round's disjoint SWAPs together. The [path schedule](science/constructions.md#an-ancilla-free-schedule) leaves all workspace idle.

The outputs stay on the ring. Data move right by the requested distance, the prepared anchor state returns, and borrowed registers remain untouched. There is no measurement or classical outcome to decode. The table counts online gates and depth; charge one parallel preparation layer if initialization is included.

Layers contain gates on disjoint registers; different registers at one physical site may participate simultaneously. On-site gates count toward depth. The model has no intermediate measurements, resets, teleportation, or long-range gates. The [construction account](science/constructions.md) also explains the constant overhead for ancillas attached as side leaves.

## Read the scientific account

The connected account is organized by scientific topic:

| Page | What it establishes |
|---|---|
| [Model and optimal depth](science/model.md) | Complete channel contracts, optimization variables, and finite bounds |
| [Exact initialized capacity](science/exact_capacity.md) | Cut factorization and an entropy bound valid for arbitrary fixed catalysts |
| [Capacity at nonzero error](science/approximate_capacity.md) | A local rank obstruction for product-pure work with joint return |
| [Constructions](science/constructions.md) | Explicit schedules, ancillary permutations, depth, and gate counts |
| [Spatial placement](science/placement.md) | A dimension-independent empty-interval obstruction and local capacity conditions |
| [Prescribed capacity profiles](science/prescribed_capacity.md) | Matching depth for every fixed product-pure profile, an exact local compiler, and its borrowed-width ledger |
| [Interpretation and boundaries](science/interpretation.md) | Resource regimes, borrowed work, mixed-state return, and excluded extensions |
| [Related work](references/RELATED_WORK.md) | Closest primary sources, inherited mechanisms, and the precise comparison |
| [Verification](verification/README.md) | Runnable finite checks, recorded outputs, and their evidential limits |

[Science overview](science/README.md) provides a continuous reading route. [llms.txt](llms.txt) identifies the authoritative statements and assumptions for automated readers.

## Learn the project

The selected educational anchor is Terry Farrelly's [*A review of Quantum Cellular Automata*](https://quantum-journal.org/papers/q-2020-11-30-368/), *Quantum* **4**, 368 (2020), using [arXiv version 2](https://arxiv.org/html/1904.13318v2).

Start with the [Farrelly-to-routing bridge](learning/farrelly_bridge.md), which connects the review's circuits, shifts, and index theory to the return contracts and capacity proofs here. A complete eight-site example shows how the data move and the initialized registers carry the opposite flow.

The [30-milestone map](learning/milestones.md) organizes understanding into **14 background/preliminary milestones** and **16 narrative/innovation milestones**. Each phase moves from local objects and mechanisms toward the global contribution. The targets are defined by the science and apply to any reader. [Learning overview](learning/README.md) explains how to use the bridge, map, and canonical proofs together.

## Scope and attribution

The shift obstruction, the pure/mixed domain-wall method, and the dense inverse-copy construction have established predecessors. The contribution developed here is their capacity accounting for variable $`n,k,m`$, with explicit return contracts, a matching sparse construction, and an attained local-capacity radius law for prescribed product-pure layouts. The [source comparison](references/RELATED_WORK.md) attributes those ingredients and records the bounded literature check.

Exact return of a mixed catalyst means restoration of its complete physical state. It does not require preservation of an inaccessible external purification. Arbitrary borrowed work has that stronger reference-preserving identity contract. The general fixed-error capacity theorem is restricted to product-pure initialized work; a separate small-error gap theorem permits arbitrary initialized states without requiring their return.

The $`F(n,k,m)`$ frontier optimizes placement. The separate $`\Phi(n,k,\mathbf m)`$ theorem fixes the complete profile and assumes product-pure initialized work. Its shallow compiler uses $`O(nk)`$ borrowed width and parallel local register bandwidth. The numerical checks verify finite schedules and witness geometry; the general lower bounds rest on the written proofs.

## Reproduce the finite checks

Python 3.10 or later and its standard library are sufficient:

```bash
python verification/run_all.py
```

The checks exhaust small anchor patterns, verify larger path and balanced circuits, and test the finite-ring geometry used in the lower bounds. See [verification details](verification/README.md) for the exact domains and recorded results.

## Purpose

This repository serves as a record of the work and a guide for the author’s self-directed learning. For discussion or potential collaboration, please contact Ruge Lin at [gogoko699@gmail.com](mailto:gogoko699@gmail.com).

## License

See [LICENSE](LICENSE).
