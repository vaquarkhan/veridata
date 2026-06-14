"""
veridata-recon — Verifiable Reconciliation Proofs for Python

High-performance Rust-powered library for data pipeline reconciliation
with cryptographic proof generation and verification.

Unlike the pandas-cleaning `veridata` package on PyPI, this library provides
*cryptographic reconciliation proofs* (VRP) that let you mathematically verify
data made it from source to sink without drops, mutations, or duplicates.

Quick Start:
    >>> import veridata_recon as vr
    >>> salt = vr.generate_salt()
    >>> result = vr.reconcile(
    ...     source=[{"order_id": "1001", "amount": "99.99"}],
    ...     sink=[{"order_id": "1001", "amount": "99.99"}],
    ...     identity_rule="composite:[order_id]",
    ...     content_fields=["order_id", "amount"],
    ...     salt=salt,
    ... )
    >>> result["verdict"]
    'PASS'
"""

from veridata_recon._native import (
    hash_bytes,
    fingerprint,
    reconcile_records,
    generate_keypair,
    keypair_from_private,
    verify_proof,
    generate_salt,
    __version__,
)

__all__ = [
    "hash_bytes",
    "fingerprint",
    "reconcile",
    "reconcile_records",
    "generate_keypair",
    "keypair_from_private",
    "verify_proof",
    "generate_salt",
    "__version__",
]


def reconcile(
    source: list,
    sink: list,
    identity_rule: str,
    content_fields: list,
    salt: str,
    *,
    algorithm: str = "sha256",
    max_drops: int = 0,
    max_mutations: int = 0,
    allow_duplicates: bool = False,
) -> dict:
    """Reconcile source and sink record sets with cryptographic proofs.

    Compares two sets of records (source and sink) and produces a verdict
    indicating whether data flowed correctly through the pipeline.

    Args:
        source: List of dicts representing source records.
        sink: List of dicts representing sink records.
        identity_rule: Identity rule, e.g. "composite:[order_id,line_id]".
        content_fields: Field names to include in the content hash.
        salt: 32-byte random salt as hex (use generate_salt()).
        algorithm: Hash algorithm — "sha256" (default) or "blake3".
        max_drops: Number of tolerable missing records before FAIL.
        max_mutations: Number of tolerable mutated records before FAIL.
        allow_duplicates: If True, sink duplicates don't cause FAIL.

    Returns:
        dict with keys:
            - verdict: "PASS", "FAIL", or "UNVERIFIED"
            - matched_count: Number of records that match perfectly
            - matched_merkle_root: Hex Merkle root of matched set
            - missing: List of missing record details
            - duplicated: List of duplicated record details
            - mutated: List of mutated record details

    Example:
        >>> import veridata_recon as vr
        >>> salt = vr.generate_salt()
        >>> source = [
        ...     {"order_id": "1001", "item": "widget", "qty": "5"},
        ...     {"order_id": "1002", "item": "gadget", "qty": "3"},
        ... ]
        >>> sink = source.copy()
        >>> result = vr.reconcile(
        ...     source=source, sink=sink,
        ...     identity_rule="composite:[order_id]",
        ...     content_fields=["order_id", "item", "qty"],
        ...     salt=salt,
        ... )
        >>> result["verdict"]
        'PASS'
    """
    return reconcile_records(
        source,
        sink,
        identity_rule,
        content_fields,
        salt,
        algorithm,
        max_drops,
        max_mutations,
        allow_duplicates,
    )
