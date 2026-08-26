# Getting started

End-to-end path for new users: install, reconcile sample data, interpret the verdict, and verify a proof.

## 1. Install

```bash
pip install veridata-recon
python -c "import veridata_recon as vr; print(vr.__version__)"
```

You should see a version such as `0.1.1`.

Runnable scripts (clone the repo, then):

```bash
python examples/python/01_basic_pass_fail.py
python examples/python/02_mutations_and_duplicates.py
```

See [examples/README.md](../../examples/README.md) for the full set.

## 2. Reconcile two small datasets

```python
import veridata_recon as vr

salt = vr.generate_salt()

source = [
    {"order_id": "1001", "amount": "10.00", "status": "shipped"},
    {"order_id": "1002", "amount": "20.00", "status": "pending"},
    {"order_id": "1003", "amount": "30.00", "status": "shipped"},
]

# Sink missing order 1003 (a drop)
sink = source[:2]

result = vr.reconcile(
    source=source,
    sink=sink,
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount", "status"],
    salt=salt,
)

print(result["verdict"])       # FAIL
print(result["matched_count"]) # 2
print(len(result["missing"]))  # 1
```

### Clean run (PASS)

```python
result = vr.reconcile(
    source=source,
    sink=source,  # identical
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount", "status"],
    salt=salt,
)
assert result["verdict"] == "PASS"
```

## 3. Understand the result

| Field | Meaning |
|-------|---------|
| `verdict` | `PASS`, `FAIL`, or `UNVERIFIED` |
| `matched_count` | Records with same identity **and** content in both sides |
| `missing` | Source records with no matching sink copy (drops) |
| `duplicated` | Identity with higher sink multiplicity |
| `mutated` | Same identity, different content hash |

Policy knobs:

- `max_drops` / `max_mutations` - tolerate small faults before FAIL
- `allow_duplicates=True` - sink duplicates do not force FAIL

See [Concepts](CONCEPTS.md) for details.

## 4. Keys and offline verify

```python
keys = vr.generate_keypair()
# keys["public_key"], keys["private_key"] are base64 strings
# Keep the private key secret. Share only the public key with auditors.
```

To verify a saved `.vrp.json` proof file produced by the CLI:

```python
outcome = vr.verify_proof("path/to/proof.vrp.json", keys["public_key"])
# "PASS" | "FAIL" | "UNVERIFIED"
```

## 5. CLI demo (optional)

If you have a Rust toolchain:

```bash
cargo build -p veridata-cli
cargo run -p veridata-cli -- init
cargo run -p veridata-cli -- reconcile --demo
cargo run -p veridata-cli -- verify
cargo run -p veridata-cli -- report
```

Full command reference: [CLI guide](CLI-GUIDE.md).

## CI gate

Fail a pipeline when a proof does not verify:

```bash
# After reconcile has written a proof under .veridata/proofs
veridata verify --check
# prints CHECK=OK or CHECK=FAIL and exits non-zero on failure
```

Or in Python CI:

```python
assert vr.verify_proof(path, pubkey) == "PASS"
```

## Next steps

- [Python API reference](PYTHON-GUIDE.md)
- [CLI guide](CLI-GUIDE.md)
- [Cloud connector configs](../connectors/CLOUD-EXAMPLES.md)
- [Conformance vectors](../../conformance/) - known PASS/FAIL fixtures
