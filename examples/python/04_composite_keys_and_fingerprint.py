#!/usr/bin/env python3
"""Composite identity keys, per-record fingerprint, and Ed25519 keypair helpers."""

from __future__ import annotations

import json
from pathlib import Path

import veridata_recon as vr

DATA = Path(__file__).resolve().parent / "data"
ID_RULE = "composite:[order_id,line_id]"
FIELDS = ["order_id", "line_id", "amount", "status"]


def main() -> None:
    salt = vr.generate_salt()
    source = json.loads((DATA / "orders_source.json").read_text(encoding="utf-8"))

    # Two lines share order_id 1001; composite key keeps them distinct
    result = vr.reconcile(
        source=source,
        sink=source,
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
    )
    print("=== composite identity [order_id, line_id] ===")
    print(f"verdict:       {result['verdict']}")
    print(f"matched_count: {result['matched_count']} (expect 4 lines)")
    assert result["verdict"] == "PASS"
    assert result["matched_count"] == 4

    fp = vr.fingerprint(
        record=source[0],
        identity_rule=ID_RULE,
        content_fields=FIELDS,
        salt=salt,
    )
    print("\n=== fingerprint (salted hashes, not raw values) ===")
    print(f"id_hash:      {fp['id_hash'][:16]}...")
    print(f"content_hash: {fp['content_hash'][:16]}...")
    print(f"fingerprint:  {fp['fingerprint'][:16]}...")

    keys = vr.generate_keypair()
    again = vr.keypair_from_private(keys["private_key"])
    print("\n=== Ed25519 keypair ===")
    print(f"public_key:  {keys['public_key']}")
    print(f"round-trip:  {again['public_key'] == keys['public_key']}")
    assert again["public_key"] == keys["public_key"]

    digest = vr.hash_bytes(b"veridata-example", algorithm="sha256")
    print(f"\nhash_bytes('veridata-example'): {digest[:16]}...")

    print("\nOK - composite key / fingerprint example finished.")
    print("Tip: use CLI `veridata reconcile` to write .vrp.json, then vr.verify_proof(...).")


if __name__ == "__main__":
    main()
