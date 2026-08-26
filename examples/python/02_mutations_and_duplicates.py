#!/usr/bin/env python3
"""Detect silent amount mutation and an extra sink copy of the same identity."""

from __future__ import annotations

import copy

import veridata_recon as vr

ID_RULE = "composite:[order_id]"
FIELDS = ["order_id", "amount", "status"]


def main() -> None:
    salt = vr.generate_salt()
    source = [
        {"order_id": "1001", "amount": "100.00", "status": "paid"},
        {"order_id": "1002", "amount": "50.00", "status": "paid"},
    ]

    # Mutation: same order_id, different amount
    mutated_sink = copy.deepcopy(source)
    mutated_sink[0]["amount"] = "999.99"
    mutation = vr.reconcile(
        source=source,
        sink=mutated_sink,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
    )
    print("=== mutation (amount changed in sink) ===")
    print(f"verdict:  {mutation['verdict']}")
    print(f"mutated:  {len(mutation['mutated'])}")
    assert mutation["verdict"] == "FAIL"
    assert len(mutation["mutated"]) == 1

    # Duplicate: sink has two copies of order 1001
    dup_sink = source + [copy.deepcopy(source[0])]
    duplicate = vr.reconcile(
        source=source,
        sink=dup_sink,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
        allow_duplicates=False,
    )
    print("\n=== duplicate (extra sink row for same id) ===")
    print(f"verdict:     {duplicate['verdict']}")
    print(f"duplicated:  {len(duplicate['duplicated'])}")
    assert duplicate["verdict"] == "FAIL"
    assert len(duplicate["duplicated"]) >= 1

    print("\nOK - mutation/duplicate example finished.")


if __name__ == "__main__":
    main()
