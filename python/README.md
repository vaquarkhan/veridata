# veridata-recon

[![PyPI](https://img.shields.io/pypi/v/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![PyPI downloads](https://img.shields.io/pypi/dm/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![Python versions](https://img.shields.io/pypi/pyversions/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](../LICENSE)

**Verifiable Reconciliation Proofs for Python** - powered by Rust.

> This is *not* the `veridata` pandas-cleaning package. This library provides
> **cryptographic data pipeline reconciliation** using Merkle trees, Ed25519
> signatures, and the VRP (Verifiable Reconciliation Proof) format.

## What It Does

`veridata-recon` lets you mathematically prove that data made it from a source
system to a sink system without:

- **Drops** - records lost in transit
- **Mutations** - records altered during transfer
- **Duplicates** - records replicated unexpectedly

It generates cryptographic proofs (VRP documents) that can be verified offline by
any party with the public key - no access to the original data required.

<p align="center">
  <img src="../docs/assets/vrp-pipeline-flow.png" alt="VRP pipeline flow" width="720">
</p>

## Installation

```bash
pip install veridata-recon
```

Current version on PyPI: **0.1.0**.

## Quick Start

```python
import veridata_recon as vr

# Generate a random salt for this reconciliation run
salt = vr.generate_salt()

# Your source and sink records (e.g., from Kafka topic and Iceberg table)
source = [
    {"order_id": "1001", "item": "widget", "qty": "5", "status": "shipped"},
    {"order_id": "1002", "item": "gadget", "qty": "3", "status": "pending"},
    {"order_id": "1003", "item": "gizmo",  "qty": "1", "status": "shipped"},
]

sink = [
    {"order_id": "1001", "item": "widget", "qty": "5", "status": "shipped"},
    {"order_id": "1002", "item": "gadget", "qty": "3", "status": "pending"},
    {"order_id": "1003", "item": "gizmo",  "qty": "1", "status": "shipped"},
]

# Reconcile with cryptographic proof
result = vr.reconcile(
    source=source,
    sink=sink,
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "item", "qty", "status"],
    salt=salt,
)

print(result["verdict"])        # "PASS"
print(result["matched_count"])  # 3
```

## Detecting Issues

```python
# Source has 3 records, sink is missing one
sink_missing = source[:2]

result = vr.reconcile(
    source=source,
    sink=sink_missing,
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "item", "qty", "status"],
    salt=salt,
)

print(result["verdict"])      # "FAIL"
print(len(result["missing"])) # 1 - order_id 1003 dropped
```

## Key Features

### Hashing

```python
# SHA-256 (default) or BLAKE3
digest = vr.hash_bytes(b"hello world")
digest_b3 = vr.hash_bytes(b"hello world", algorithm="blake3")
```

### Fingerprinting

```python
fp = vr.fingerprint(
    record={"order_id": "1001", "amount": "99.99"},
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount"],
    salt=salt,
)
# Returns: {"id_hash": "ab12...", "content_hash": "cd34...", "fingerprint": "ef56..."}
```

### Key Management

```python
# Generate a new Ed25519 key pair
keys = vr.generate_keypair()
print(keys["public_key"])   # base64-encoded
print(keys["private_key"])  # base64-encoded - keep secret!

# Reload from private key
keys2 = vr.keypair_from_private(keys["private_key"])
assert keys2["public_key"] == keys["public_key"]
```

### Proof Verification

```python
# Verify a .vrp.json proof file offline
outcome = vr.verify_proof("path/to/proof.vrp.json", public_key_b64)
# Returns: "PASS", "FAIL", or "UNVERIFIED"
```

## Use Cases

- **Data Pipeline Integrity**: Prove Kafka->Iceberg pipelines don't lose data
- **Regulatory Compliance**: Cryptographic evidence of data completeness
- **CI/CD Gates**: Fail builds if reconciliation doesn't pass
- **Cross-Team Trust**: Share proofs without sharing raw data
- **Audit Trails**: Chain proofs for continuous monitoring

## How It Works

1. **Fingerprint** each record using salted, domain-separated hashing
2. **Reconcile** source vs sink fingerprint sets
3. **Produce a verdict**: PASS, FAIL, or UNVERIFIED
4. **Generate Merkle proofs** for missing records (offline verifiable)
5. **Sign** the entire proof with Ed25519

## Performance

Built on Rust with zero-copy where possible. Handles millions of records
efficiently thanks to the underlying `veridata-core` engine.

## License

Apache-2.0
