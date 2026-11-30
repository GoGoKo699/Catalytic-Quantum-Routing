#!/usr/bin/env python3
"""Compile prescribed-capacity routing into legal local SWAP layers.

Every input register receives a distinct symbolic label. The check verifies the
complete data/initialized/borrowed permutation, rather than testing a selected
quantum input. Python's standard library is sufficient.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from itertools import product
import json
from random import Random

from routing import Gate, Layer, Register, path_rotation, validate_layers


def validate_profile(profile, steps, direction=1):
    values = tuple(profile)
    if len(values) < 2:
        raise ValueError("a ring needs at least two sites")
    if any(type(x) is not int or x < 0 for x in values):
        raise ValueError("capacities must be nonnegative integers")
    if type(steps) is not int or not 1 <= steps <= len(values) // 2:
        raise ValueError("steps must lie between 1 and floor(n/2)")
    if type(direction) is not int or direction not in (-1, 1):
        raise ValueError("direction must be +1 or -1")
    return values


def capacity_radius(profile, steps):
    """Smallest length for which every cyclic window contains steps qubits.

    Sliding shortest forward windows give the same maximum as shortest backward
    windows: both characterize the requirement on every window of a given length.
    None denotes the infinite radius when the total capacity is insufficient.
    """
    values = validate_profile(profile, steps)
    n = len(values)
    if sum(values) < steps:
        return None
    end = 0
    amount = 0
    radius = 0
    for start in range(n):
        while amount < steps:
            amount += values[end % n]
            end += 1
        radius = max(radius, end - start)
        amount -= values[start]
    return radius


def radius_oracle(profile, steps):
    """Independent direct implementation of the backward-window definition."""
    n = len(profile)
    if sum(profile) < steps:
        return None
    return max(
        next(
            length for length in range(1, n + 1)
            if sum(profile[(cut - j) % n] for j in range(1, length + 1)) >= steps
        )
        for cut in range(n)
    )


@dataclass(frozen=True)
class ProfilePlan:
    n: int
    steps: int
    direction: int
    profile: tuple[int, ...]
    radius: int | None
    kind: str
    blocks: tuple[tuple[int, ...], ...]
    selected: tuple[tuple[Register, ...], ...]
    layout: dict[Register, int]
    layers: tuple[Layer, ...]

    @property
    def depth(self):
        return len(self.layers)

    @property
    def swaps(self):
        return sum(map(len, self.layers))

    @property
    def borrowed(self):
        return sum(reg[0] in ("B", "W") for reg in self.layout)

    @property
    def scale(self):
        return self.n if self.radius is None else min(
            self.n, max(self.steps, self.radius)
        )


def compile_profile(profile, steps, direction=1):
    """Return a complete circuit; no measurement or nonlocal gate is inserted."""
    physical = validate_profile(profile, steps, direction)
    n = len(physical)
    # Work in an oriented coordinate system, then reflect the complete layout.
    values = physical if direction == 1 else tuple(physical[(-i) % n] for i in range(n))
    radius = capacity_radius(values, steps)
    layout = {("S", i): i for i in range(n)}
    allocated = []
    serial = 0
    for site, capacity in enumerate(values):
        here = []
        for _ in range(capacity):
            wire = ("A", serial)
            serial += 1
            layout[wire] = site
            here.append(wire)
        allocated.append(here)

    blocks = []
    selected = []
    if radius is None or 4 * max(steps, radius) >= n:
        kind = "path"
        layers = path_rotation(n, steps).layers
    else:
        kind = "profile"
        length = max(steps, radius)
        count = n // length
        sizes = [n // count + (j < n % count) for j in range(count)]
        start = 0
        work = []
        for number, size in enumerate(sizes):
            sites = tuple(range(start, start + size))
            blocks.append(sites)
            start += size
            chosen = tuple(wire for site in sites for wire in allocated[site])[:steps]
            if len(chosen) != steps:
                raise AssertionError("capacity radius did not supply a block")
            selected.append(chosen)
            row = tuple(("W", number * steps + j) for j in range(steps))
            for wire in row:
                layout[wire] = sites[-1]
            work.append(row)

        rail_serial = 0

        def endpoint_layer(pairs):
            # Keep separate borrowed rails, including both endpoint sites.
            # A physical distance ell uses ell+1 borrowed rail qubits and
            # 2*ell+3 local SWAPs/layers; ell=0 therefore uses three on-site gates.
            nonlocal rail_serial
            sequences = []
            for left, right, path in pairs:
                if path[0] != layout[left] or path[-1] != layout[right]:
                    raise AssertionError("endpoint path does not match the layout")
                registers = [left]
                for site in path:
                    wire = ("B", rail_serial)
                    rail_serial += 1
                    layout[wire] = site
                    registers.append(wire)
                registers.append(right)
                edges = list(zip(registers[:-1], registers[1:]))
                sequences.append(edges + edges[-2::-1])
            return tuple(
                tuple(sequence[t] for sequence in sequences if t < len(sequence))
                for t in range(max(map(len, sequences), default=0))
            )

        relocation_pairs = []
        save_pairs = []
        receive_pairs = []
        for number, sites in enumerate(blocks):
            for j in range(steps):
                chosen = selected[number][j]
                endpoint = work[number][j]
                relocation_pairs.append((
                    chosen, endpoint, tuple(range(layout[chosen], sites[-1] + 1))
                ))
                save_pairs.append((
                    ("S", sites[-steps + j]), endpoint,
                    tuple(range(sites[-steps + j], sites[-1] + 1))
                ))
                previous = work[(number - 1) % count][j]
                source = layout[previous]
                distance = (sites[j] - source) % n
                receive_pairs.append((
                    previous, ("S", sites[j]),
                    tuple((source + t) % n for t in range(distance + 1))
                ))
        relocation = endpoint_layer(relocation_pairs)
        save = endpoint_layer(save_pairs)
        receive = endpoint_layer(receive_pairs)
        rotation = defaultdict(list)
        for sites in blocks:
            first = len(sites) - steps
            for i in range(1, first + 1):
                for j in range(1, steps + 1):
                    rotation[first - i + j].append((
                        ("S", sites[i + j - 2]), ("S", sites[i + j - 1])
                    ))
        rotate = tuple(tuple(rotation[t]) for t in sorted(rotation))
        layers = (*relocation, *save, *rotate, *receive, *reversed(relocation))

    if direction == -1:
        def reflected(wire):
            return ("S", (-wire[1]) % n) if wire[0] == "S" else wire
        layout = {reflected(wire): (-site) % n for wire, site in layout.items()}
        layers = tuple(
            tuple((reflected(left), reflected(right)) for left, right in layer)
            for layer in layers
        )
        blocks = [tuple((-site) % n for site in sites) for sites in blocks]
    return ProfilePlan(
        n, steps, direction, physical, radius, kind, tuple(blocks),
        tuple(selected), layout, tuple(layers),
    )


def check_plan(plan):
    validate_layers(plan.n, plan.layout, plan.layers)
    observed = {wire: wire for wire in plan.layout}
    for layer in plan.layers:
        for left, right in layer:
            observed[left], observed[right] = observed[right], observed[left]
    expected = {wire: wire for wire in plan.layout}
    for site in range(plan.n):
        expected[("S", site)] = (
            "S", (site - plan.direction * plan.steps) % plan.n
        )
    # The selected initialized inputs cycle one block opposite to the data.
    # This stronger identity implies return of their identical zero product.
    if plan.kind == "profile":
        for number, row in enumerate(plan.selected):
            for j, wire in enumerate(row):
                expected[wire] = plan.selected[(number + 1) % len(plan.selected)][j]
    if observed != expected:
        wrong = next(wire for wire in expected if observed[wire] != expected[wire])
        raise AssertionError(
            f"incorrect complete permutation at {wrong}: "
            f"{observed[wrong]} != {expected[wrong]}"
        )
    if plan.radius != radius_oracle(plan.profile, plan.steps):
        raise AssertionError("sliding radius disagrees with the window oracle")
    if plan.depth > 25 * plan.scale:
        raise AssertionError("depth exceeds the safe profile bound")
    if plan.borrowed > 5 * plan.n * plan.steps:
        raise AssertionError("borrowed width exceeds the proved ledger")
    if plan.swaps > 15 * plan.n * plan.steps:
        raise AssertionError("SWAP count exceeds the proved ledger")
    if plan.kind == "profile":
        length = max(plan.steps, plan.radius)
        if any(not length <= len(block) < 2 * length for block in plan.blocks):
            raise AssertionError("incorrect block lengths")
    return observed


def run_checks(max_n=7, random_max_n=80, samples=12):
    stats = {"cases": 0, "profile_circuits": 0, "path_circuits": 0,
             "layers": 0, "swaps": 0, "max_depth_over_scale": 0.0}
    features = set()

    def check(values, steps, direction):
        plan = compile_profile(values, steps, direction)
        check_plan(plan)
        stats["cases"] += 1
        stats[plan.kind + "_circuits" if plan.kind == "path" else "profile_circuits"] += 1
        stats["layers"] += plan.depth
        stats["swaps"] += plan.swaps
        stats["max_depth_over_scale"] = max(stats["max_depth_over_scale"], plan.depth / plan.scale)
        if direction == -1:
            features.add("left_shift")
        if sum(values) < steps:
            features.add("insufficient_total_capacity")
        if plan.kind == "profile":
            if any(len(block) == steps for block in plan.blocks):
                features.add("block_length_equals_shift")
            if any(x > 1 for x in values):
                features.add("colocated_initialized_qubits")
            if any(left[0] == "B" and right[0] == "B"
                   and abs(plan.layout[left] - plan.layout[right]) == plan.n - 1
                   for layer in plan.layers for left, right in layer):
                features.add("wraparound_rail")
        return plan

    for n in range(2, max_n + 1):
        for values in product(range(3), repeat=n):
            for steps in range(1, n // 2 + 1):
                for direction in (1, -1):
                    check(values, steps, direction)
    rng = Random(271828)
    for n in range(8, random_max_n + 1):
        for _ in range(samples):
            values = tuple(rng.randrange(4) for _ in range(n))
            steps = rng.randrange(1, n // 2 + 1)
            for direction in (1, -1):
                check(values, steps, direction)
    examples = []
    for side in range(5, 13):
        values = tuple(side if i % side == 0 else 0 for i in range(side * side))
        for direction in (1, -1):
            plan = check(values, side, direction)
            if plan.radius != side or plan.kind != "profile":
                raise AssertionError("co-located capacity example used the wrong branch")
            examples.append({"n": plan.n, "k": side, "direction": direction,
                             "radius": plan.radius, "depth": plan.depth,
                             "borrowed": plan.borrowed, "swaps": plan.swaps})

    # A deliberately incomplete relocation must fail the complete-label check.
    valid = compile_profile((2,) * 12, 2)
    broken = ProfilePlan(
        valid.n, valid.steps, valid.direction, valid.profile, valid.radius,
        valid.kind, valid.blocks, valid.selected, valid.layout, valid.layers[:-1],
    )
    try:
        check_plan(broken)
    except AssertionError:
        features.add("missing_return_layer_rejected")
    else:
        raise AssertionError("an incomplete return circuit was accepted")
    required = {"left_shift", "insufficient_total_capacity",
                "block_length_equals_shift", "colocated_initialized_qubits",
                "wraparound_rail", "missing_return_layer_rejected"}
    if features != required:
        raise AssertionError(f"uncovered boundary cases: {required - features}")
    return {
        "status": "passed",
        "exhaustive": {"n_min": 2, "n_max": max_n, "site_capacities": [0, 1, 2]},
        "random": {"n_min": 8, "n_max": random_max_n, "samples_per_n": samples, "seed": 271828},
        "counts": stats,
        "boundary_checks": sorted(features),
        "colocated_examples": examples,
        "scope": "Exact symbolic permutations, local register-disjoint layers, and finite resource counts; no arbitrary-circuit lower-bound or priority certification.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-n", type=int, default=7)
    parser.add_argument("--random-max-n", type=int, default=80)
    parser.add_argument("--samples", type=int, default=12)
    parser.add_argument("--output")
    args = parser.parse_args()
    if not 5 <= args.max_n <= 9 or args.random_max_n < 12 or args.samples < 1:
        parser.error("require 5<=max-n<=9, random-max-n>=12 and samples>=1")
    report = json.dumps(run_checks(args.max_n, args.random_max_n, args.samples), indent=2, sort_keys=True) + "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(report)
    print(report, end="")


if __name__ == "__main__":
    main()
