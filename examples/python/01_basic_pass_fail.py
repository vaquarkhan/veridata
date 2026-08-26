#!/usr/bin/env python3
"""Basic reconcile: PASS when sides match, FAIL when the sink drops a row."""

from __future__ import annotations

import json
from pathlib import Path

import veridata_recon as vr

DATA = Path(__file__).resolve().parent / "data"
FIELDS = ["order_id", "line_id", "amount", "status"]
ID_RULE = "composite:[order_id,line_id]"


def load(name: str) -> list[dict]:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def summarize(label: str, result: dict) -> None:
    print(f"\n=== {label} ===")
    print(f"verdict:       {result['verdict']}")
    print(f"matched_count: {result['matched_count']}")
    print(f"missing:       {len(result['missing'])}")
    print(f"duplicated:    {len(result['duplicated'])}")
    print(f"mutated:       {len(result['mutated'])}")


def main() -> None:
    salt = vr.generate_salt()
    source = load("orders_source.json")

    # Clean copy - expect PASS
    pass_result = vr.reconcile(
        source=source,
        sink=source,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
    )
    summarize("identical source and sink", pass_result)
    assert pass_result["verdict"] == "PASS"

    # Sink missing order 1003 line 1 - expect FAIL (drop)
    fail_result = vr.reconcile(
        source=source,
        sink=load("orders_sink_drop.json"),
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
    )
    summarize("sink missing one line", fail_result)
    assert fail_result["verdict"] == "FAIL"
    assert len(fail_result["missing"]) == 1

    print("\nOK - basic pass/fail example finished.")


if __name__ == "__main__":
    main()
