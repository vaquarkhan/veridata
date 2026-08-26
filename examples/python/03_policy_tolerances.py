#!/usr/bin/env python3
"""Show how max_drops and allow_duplicates change the verdict."""

from __future__ import annotations

import copy

import veridata_recon as vr

ID_RULE = "composite:[order_id]"
FIELDS = ["order_id", "sku"]


def main() -> None:
    salt = vr.generate_salt()
    source = [
        {"order_id": "1", "sku": "A"},
        {"order_id": "2", "sku": "B"},
        {"order_id": "3", "sku": "C"},
    ]
    # One drop
    sink_one_drop = source[:2]

    strict = vr.reconcile(
        source=source,
        sink=sink_one_drop,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
        max_drops=0,
    )
    tolerant = vr.reconcile(
        source=source,
        sink=sink_one_drop,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
        max_drops=1,
    )
    print("=== one drop ===")
    print(f"max_drops=0 -> {strict['verdict']} (missing={len(strict['missing'])})")
    print(f"max_drops=1 -> {tolerant['verdict']} (missing={len(tolerant['missing'])})")
    assert strict["verdict"] == "FAIL"
    assert tolerant["verdict"] == "PASS"

    # One duplicate in sink
    sink_dup = source + [copy.deepcopy(source[0])]
    forbid = vr.reconcile(
        source=source,
        sink=sink_dup,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
        allow_duplicates=False,
    )
    allow = vr.reconcile(
        source=source,
        sink=sink_dup,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
        allow_duplicates=True,
    )
    print("\n=== one sink duplicate ===")
    print(f"allow_duplicates=False -> {forbid['verdict']}")
    print(f"allow_duplicates=True  -> {allow['verdict']}")
    assert forbid["verdict"] == "FAIL"
    assert allow["verdict"] == "PASS"

    print("\nOK - policy tolerances example finished.")
    print("Note: evidence lists still report the faults; only the verdict softens.")


if __name__ == "__main__":
    main()
