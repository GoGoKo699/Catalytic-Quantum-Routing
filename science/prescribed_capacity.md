# Routing with a prescribed capacity profile

The initialized qubits may already occupy fixed hardware locations. Their total number then leaves out a necessary question: how far must a circuit reach from each cut to collect the capacity needed for a shift? This page turns the [local spectral condition](approximate_capacity.md#local-capacity-theorem) into an attained depth law for every prescribed profile.

The data are qubits. Initialized work has a known product-pure state, borrowed qubits have arbitrary unknown states and reference correlations, and accuracy is the [complete joint-output diamond condition](model.md#approximation-includes-return-of-the-work). Every gate acts within a site or across a neighboring bond. A layer may operate on many distinct registers at one physical site; this parallel register bandwidth is part of the model.

## Profile theorem

Fix $`n\ge2`$, $`1\le k\le\lfloor n/2\rfloor`$, and integers $`\mathbf m=(m_0,\ldots,m_{n-1})\ge0`$. The supplied initialized capacity at site $`i`$ is exactly $`m_i`$ qubits. Define

```math
R_k(\mathbf m)
=\max_{x\in\mathbb Z_n}
\min\left\{
r\in\{1,\ldots,n\}:
\sum_{i\in[x-r,x)}m_i\ge k
\right\},
```

with $`R_k=+\infty`$ if $`\sum_i m_i\lt k`$. Thus $`R_k`$ is the shortest window length for which **every** cyclic window contains at least $`k`$ initialized qubits. Put

```math
\Phi(n,k,\mathbf m)
=\min\{n,\max\{k,R_k(\mathbf m)\}\}.
```

Let $`D_{\rm prof}^*(n,k,\mathbf m;\epsilon)`$ minimize depth at this fixed profile, allowing arbitrary finite borrowed work and full joint-return error at most $`0\le\epsilon\lt 1`$. Initialized qubits can start in $`|0\rangle`$; a different known product-pure state is handled by local basis changes.

**Theorem.** Uniformly over the ring, shift and profile,

```math
\boxed{
\frac14\Phi(n,k,\mathbf m)
\le D_{\rm prof}^*(n,k,\mathbf m;\epsilon)
\le25\Phi(n,k,\mathbf m).
}
```

The upper circuit is exact. It restores every borrowed register through the identity channel, including all reference correlations, and returns every initialized qubit to its specified state. In addition to the prescribed initialized work, the explicit construction needs at most $`5nk`$ borrowed qubits and $`15nk`$ two-qubit SWAPs. Local changes of basis for the initialized state add two layers and at most $`2n`$ single-qubit gates on the selected qubits. The safe depth constant includes them.

These are attainable resource bounds, with no claim that the constants, borrowed width or gate count are optimal. The theorem does not give a fixed-error profile law for arbitrary mixed or spatially entangled initialized catalysts. The [exact optimized-placement theorem](model.md#the-attained-frontier) retains that broader initialized-state scope.

## Lower bound from local capacity

Every allowed circuit has $`D\ge k`$ by the [light-cone lemma](approximate_capacity.md#a-light-cone-bound-at-constant-error). Write $`q=\lfloor n/4\rfloor`$.

If $`D\le q`$, then $`k\le q`$ as well. The local spectral theorem applies and requires at least $`k`$ initialized qubits in each backward $`D`$-site window. Therefore $`D\ge R_k`$ and $`D\ge\max(k,R_k)\ge\Phi`$. An infinite radius excludes this branch.

If $`D>q`$, then $`D>n/4\ge\Phi/4`$. This branch also covers $`n=2,3`$, where $`q=0`$. Together the alternatives prove the lower bound, including insufficient total capacity and the largest allowed shift. No new assumption about borrowed dimensions enters this deduction.

## A local endpoint exchange with returned rails

Consider two distinct endpoint registers $`u,v`$ whose physical sites are separated by a chosen nearest-neighbor path of length $`\ell`$. Give this pair its own borrowed rail, with one borrowed qubit at each of the $`\ell+1`$ path sites, including both endpoint sites. In order along that path the registers are

```math
u,\ B_0,\ B_1,\ldots,B_\ell,\ v.
```

Apply the $`\ell+2`$ adjacent-register SWAPs in forward order, then the first $`\ell+1`$ of them in reverse order. The resulting permutation exchanges $`u`$ and $`v`$ and fixes each $`B_j`$. Its resources are

```math
D_{\rm end}=N_{\rm SWAP,end}=2\ell+3,
\qquad
N_{\rm borrowed,end}=\ell+1.
```

The first and last forward gates are on-site gates. At $`\ell=0`$ this particular compiler uses three on-site SWAPs and one borrowed qubit; the endpoint exchange could instead be done by one SWAP. We retain the uniform rail convention in the resource proof and implementation.

For many disjoint endpoint pairs, assign distinct borrowed rails. Run their forward-and-back schedules in parallel, padding shorter schedules with idle wires. Paths may overlap in **physical sites**, while every active register belongs to only one schedule. Consequently every layer is register-disjoint and local. Arbitrary rail states, including correlations between rails and external references, are restored because the complete rail permutation is identity.

## Partition and relocate the available initialized states

Set $`L=\max(k,R_k)`$ when the radius is finite. If $`R_k=+\infty`$ or $`4L\ge n`$, use the existing [ancilla-free path rotation](constructions.md#an-ancilla-free-schedule). It has depth $`n-1`$, uses $`k(n-k)\le nk`$ SWAPs, and leaves all work idle. In this branch $`n-1\le4\Phi`$.

Otherwise $`4L\lt n`$. Let $`a=\lfloor n/L\rfloor`$ and partition the ring into $`a`$ consecutive blocks. Choose balanced block lengths $`g_j`$, differing by at most one and summing to $`n`$. They satisfy

```math
L\le g_j<2L.
```

Every block contains at least $`k`$ initialized qubits, since $`g_j\ge R_k`$. Choose $`k`$ distinct ones in each block and label them $`A_{j,1},\ldots,A_{j,k}`$, even when several occupy the same site. All remaining initialized registers stay idle.

Place $`k`$ dedicated borrowed endpoint registers $`W_{j,1},\ldots,W_{j,k}`$ at the right end of block $`j`$. Use parallel endpoint exchanges within each block to swap $`A_{j,r}`$ with $`W_{j,r}`$. Call the resulting unitary $`R`$. The endpoint registers now hold zeros. Their former arbitrary contents reside temporarily in the selected original initialized locations; these locations are not used by the middle circuit.

Each relocation path has length at most $`g_j-1`$. Distinct rails make simultaneous relocation possible at a multiply occupied site. The inverse $`R^\dagger`$ will later restore the borrowed endpoint contents and their reference correlations.

## Save, rotate, receive

Write the sites of block $`j`$ as $`b_j+1,\ldots,b_j+g_j`$, cyclically, so its right endpoint is $`b_{j+1}=b_j+g_j`$.

1. **Save its outgoing tail.** For $`r=1,\ldots,k`$, exchange data register $`S_{b_{j+1}-k+r}`$ with $`W_{j,r}`$. Use parallel dedicated rails. The saved tail stays in spatial order; the last $`k`$ data slots now hold zeros. The longest save path has length $`k-1`$.
2. **Rotate the block.** Apply the [stable block exchange](constructions.md#an-ancilla-free-schedule) to this block, rotating its data registers right by $`k`$. If $`g_j=k`$, this rotation is identity and uses no layer. Otherwise its depth is $`g_j-1`$ and its SWAP count is $`k(g_j-k)`$. The first $`k`$ slots now hold zeros and every other datum has advanced $`k`$ sites.
3. **Receive the previous tail.** Exchange $`W_{j-1,r}`$ with $`S_{b_j+r}`$, for $`r=1,\ldots,k`$. The longest receive path has length $`k`$, including across the ring's wraparound bond. Each incoming datum moves from $`b_j-k+r`$ to $`b_j+r`$, exactly its desired destination. Every endpoint register receives a zero.

All blocks perform each stage in parallel. Every rail interior returns after its endpoint exchange. Finish with $`R^\dagger`$. The complete circuit is

```math
W_{\rm prof}=R^\dagger W_{\rm middle}R.
```

To prove return without assuming classical inputs, track distinct **register labels** through this unitary. Data labels undergo $`T_k`$. Selected initialized label $`A_{j+1,r}`$ ends at $`A_{j,r}`$, so those labels undergo a known cyclic permutation among blocks. Every borrowed label ends at its original register, and every unused initialized label stays fixed. Thus the full unitary is

```math
W_{\rm prof}=T_k\otimes\Pi_A\otimes I_B.
```

Here $`\Pi_A`$ denotes only that selected initialized permutation. On their zero product state it is invariant. This proves the desired complete output, with arbitrary superpositions and all reference correlations. Known local basis changes before and after the circuit restore a prescribed product-pure state whose factors differ.

## Depth, width and SWAP ledger

Let $`g_{\max}\lt 2L`$. The explicit endpoint-inclusive rail compiler gives:

| Stage | Depth bound | Borrowed qubits allocated |
|---|---:|---:|
| Relocation and its inverse | $`2(2g_{\max}+1)`$ | At most $`nk`$ rail qubits, reused for the inverse |
| Save outgoing tails | $`2k+1`$ | At most $`ak^2\le nk`$ |
| Parallel block rotations | $`g_{\max}-1`$ | $`0`$ |
| Receive previous tails | $`2k+3`$ | At most $`ak(k+1)\le2nk`$ |
| Endpoint registers $`W_{j,r}`$ | No separate layer | $`ak\le n`$ |

The depth sum is $`5g_{\max}+4k+5\le14L`$. Two local basis-change layers still fit within $`25L`$. Borrowed width is at most $`4nk+n\le5nk`$; this counts every dedicated rail and endpoint register. Registers from separate stages may be reused with additional scheduling, but no such reduction is needed here.

Relocation and its inverse use at most $`4nk+2ak`$ SWAPs. The save and receive counts per block are $`k^2+2k`$ and $`k^2+4k`$, respectively. The block rotations use $`nk-ak^2`$. Summing and using $`ak\le n`$ gives

```math
N_{\rm SWAP}\le7nk+8n\le15nk.
```

The inverse relocation uses the same rail qubits and reversed layers, rather than a fresh initialized resource. Together with the fallback path this proves the upper theorem and its ledger.

## Co-located capacity can be used in parallel

Take $`n=s^2`$, $`k=s`$, and put $`s`$ initialized qubits at each of the $`s`$ anchor sites spaced by $`s`$. The total initialized capacity is $`s^2=n`$, and

```math
R_k=s,\qquad \Phi=s,\qquad D_{\rm prof}^*=\Theta(s).
```

Repeating a one-register-per-anchor counterflow circuit $`k`$ times costs $`s(s+1)=\Theta(s^2)`$. The new construction uses all $`s`$ available qubits per anchor in parallel, with the borrowed-width and SWAP costs above. This improvement uses the model's register bandwidth; it does not promise the same depth with one two-qubit gate per physical site per layer.

The theorem therefore makes the local capacity radius sufficient as well as necessary at the level of uniform depth order. A gap between occupied **sites** and a total-capacity average do not describe this parallel schedule.

## Reproduce the compiler checks

[profile_routing.py](../verification/profile_routing.py) builds every actual local SWAP layer, verifies locality and disjointness, and compares the full symbolic permutation with $`T_k\otimes\Pi_A\otimes I_B`$. It independently evaluates the window radius, checks both orientations, handles the path fallback, and checks the resource ledger. See [the verification account](../verification/README.md#prescribed-capacity-compiler) for the finite domains.

These checks detect implementation errors; the argument above proves the arbitrary-size construction. The lower theorem is inherited from the written spectral condition, whose domain and product-pure return assumptions remain essential.
