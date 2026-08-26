# Python guide (`veridata-recon`)

PyPI package: https://pypi.org/project/veridata-recon/

```bash
pip install veridata-recon
```

Import:

```python
import veridata_recon as vr
```

## API overview

| Function | Purpose |
|----------|---------|
| `generate_salt()` | 32-byte random salt (hex string) for one reconcile run |
| `reconcile(...)` | Compare source vs sink; return verdict + evidence |
| `fingerprint(...)` | Hash one record (identity + content) |
| `hash_bytes(data, algorithm=...)` | Low-level hash helper |
| `generate_keypair()` | New Ed25519 key pair (base64) |
| `keypair_from_private(b64)` | Reload keys from private key |
| `verify_proof(path, public_key_b64)` | Offline-verify a `.vrp.json` file |
| `__version__` | Package version string |

## `generate_salt`

```python
salt = vr.generate_salt()  # hex string; use a new salt per proof / run
```

**Important:** Reusing a fixed salt across proofs weakens privacy (id hashes become correlatable). Always generate a fresh salt for production runs.

## `reconcile`

```python
result = vr.reconcile(
    source=[{"order_id": "1", "amount": "10"}],
    sink=[{"order_id": "1", "amount": "10"}],
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount"],
    salt=salt,
    algorithm="sha256",       # or "blake3"
    max_drops=0,
    max_mutations=0,
    allow_duplicates=False,
)
```

### Identity rules

| Rule | Example | Meaning |
|------|---------|---------|
| Composite | `composite:[order_id,line_id]` | Business key from listed fields (order matters in the rule string) |
| Single field | `composite:[order_id]` | One-field key |

Identity fields define **which record is which**. Content fields define **whether the payload matches**.

### Content fields

Only listed fields enter the content hash. Extra columns (e.g. `_ingest_ts`) are ignored unless included.

### Return value (dict)

Typical keys:

- `verdict` - `PASS` / `FAIL` / `UNVERIFIED`
- `matched_count` - integer
- `missing` - list of drop evidence (hashes / positions as provided by the binding)
- `duplicated` - list of multiplicity mismatches
- `mutated` - list of content mismatches for the same id

Exact nested shapes may evolve; treat missing/duplicated/mutated as evidence lists and always check `verdict` first.

## Detecting each fault type

### Drop

```python
sink = source[:-1]
r = vr.reconcile(source=source, sink=sink, identity_rule="composite:[order_id]",
                 content_fields=["order_id", "amount"], salt=salt)
assert r["verdict"] == "FAIL"
assert len(r["missing"]) >= 1
```

### Mutation

```python
sink = [dict(source[0])]
sink[0]["amount"] = "999.99"
r = vr.reconcile(source=source[:1], sink=sink, identity_rule="composite:[order_id]",
                 content_fields=["order_id", "amount"], salt=salt)
assert r["verdict"] == "FAIL"
assert len(r["mutated"]) >= 1
```

### Duplicate

```python
sink = source + [source[0]]
r = vr.reconcile(source=source, sink=sink, identity_rule="composite:[order_id]",
                 content_fields=["order_id", "amount"], salt=salt,
                 allow_duplicates=False)
assert r["verdict"] == "FAIL"
```

## Fingerprint a single record

```python
fp = vr.fingerprint(
    record={"order_id": "1001", "amount": "99.99"},
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount"],
    salt=salt,
)
# fp["id_hash"], fp["content_hash"], fp["fingerprint"]
```

## Keys

```python
keys = vr.generate_keypair()
pub = keys["public_key"]
priv = keys["private_key"]

keys2 = vr.keypair_from_private(priv)
assert keys2["public_key"] == pub
```

Store private keys like any signing secret (file permissions, KMS, vault). Auditors only need `public_key`.

## Verify a CLI proof file

After `veridata reconcile` writes `.veridata/proofs/<proof_id>.vrp.json`:

```python
outcome = vr.verify_proof(
    ".veridata/proofs/abcdef....vrp.json",
    open(".veridata/keys/signing.pub.b64").read().strip(),
)
print(outcome)  # PASS / FAIL / UNVERIFIED
```

## Hash algorithms

```python
vr.hash_bytes(b"hello")                       # sha256 default
vr.hash_bytes(b"hello", algorithm="blake3")
```

Use the same algorithm in `reconcile(..., algorithm=...)` that you expect verifiers to use.

## Production checklist

1. Fresh `generate_salt()` per reconcile / proof.
2. Stable `identity_rule` and `content_fields` across source and sink extractors.
3. Persist public key for auditors; protect private key.
4. Gate deploys on `verdict == "PASS"` or `verify_proof(...) == "PASS"`.
5. Do not log raw records next to proof IDs in shared channels if privacy matters.

## See also

- [Examples](../../examples/README.md) - runnable scripts under `examples/python/`
- [Getting started](GETTING-STARTED.md)
- [Concepts](CONCEPTS.md)
- [Package README](../../python/README.md)
- [VRP specification](../spec/VRP-v0.1.md)
