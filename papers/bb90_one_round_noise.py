"""Compare uniform BB90 schedules under the one-round noise model of bb6_depth7.

For each memory basis return the count of weight-nine undetected logical column
sets and the exact coefficient of p**9 in the probability of an undetected
logical change. Use --all to screen every uniform schedule for distance nine.
Output is JSON Lines, one object per schedule.
"""
import argparse
import json
from math import prod
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import bb6_depth7 as bb
from cdist import lift, problem, search
from run_parallel import sym_of


EXAMPLES = [
    ((1, 3, 5, 6, 0, 2), (0, 6, 4, 3, 5, 1)),
    ((2, 1, 4, 6, 0, 3), (0, 6, 3, 4, 5, 2)),
]

# Rates of individual physical Pauli outcomes in units of p/15.
UNITS = {"X_ERROR": 15, "Z_ERROR": 15, "DEPOLARIZE1": 5, "DEPOLARIZE2": 1}


def physical_columns(circuit):
    """Obtain each syndrome/logical mask and its first-order rate from Stim."""
    weights = {}
    for explanation in circuit.explain_detector_error_model_errors():
        h = logical = 0
        for item in explanation.dem_error_terms:
            target = item.dem_target
            if target.is_relative_detector_id():
                h ^= 1 << target.val
            elif target.is_logical_observable_id():
                logical ^= 1 << target.val
            else:
                raise ValueError(f"Unexpected detector error model target {target}")
        if (h, logical) in weights:
            raise ValueError("Duplicate explained column")
        weights[h, logical] = sum(
            UNITS[location.instruction_targets.gate]
            for location in explanation.circuit_error_locations
        )
    columns = sorted(weights)
    h, logical = zip(*columns)
    coords = circuit.get_detector_coordinates()
    row_meta = [tuple(coords[i]) for i in range(circuit.num_detectors)]
    model = problem.Problem("bb90_one_round", len(row_meta), circuit.num_observables,
                            list(h), list(logical), row_meta)
    return model, [weights[column] for column in columns]


def score_basis(schedule, basis):
    circuit = bb.build("bb90", basis, 1, schedule=schedule)
    model, rates = physical_columns(circuit)
    # The BB90 torus has three columns. The first three nonidentity shifts
    # returned by translations are (0, 1), (0, 2), (1, 0).
    translations = bb.translations("bb90")
    sym, options = sym_of(model, [translations[0], translations[2]])
    assert sym["ok"]
    engine = search.Searcher(model, **options)
    table = search.Table(model, 2)
    engine.add_table(table, exact=True)
    try:
        early = engine.search(8, exclusions=False, cover=True)
    finally:
        table.free()
    if early["best"] is not None:
        assert any(search.verify(model, solution) for solution in early["solutions"])
        return {"witness_weight": early["best"]}
    assert early["status"] == "exhausted"
    solutions, _ = lift.enumerate_solutions(
        model, 9, k_table=2, colmaps=sym["colmaps"], cover=True, **options
    )
    if not solutions:
        return {"distance_at_least": 10}
    assert all(len(solution) == 9 for solution in solutions)
    # Two columns of a minimum set cannot share a physical noise location:
    # the product of those Paulis would give a shorter logical fault.
    numerator = sum(prod(rates[j] for j in solution) for solution in solutions)
    return {"distance": 9, "count": len(solutions), "numerator_over_15_pow_9": numerator}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="screen all 8,496 uniform schedules")
    args = parser.parse_args()
    for px, pz in (bb.all_valid() if args.all else EXAMPLES):
        schedule = bb.to_dicts(px, pz)
        row = {"px": px, "pz": pz}
        for basis in "XZ":
            row[basis] = score_basis(schedule, basis)
            if "witness_weight" in row[basis]:
                break
        print(json.dumps(row), flush=True)


if __name__ == "__main__":
    main()
