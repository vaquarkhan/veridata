# Concepts

Short glossary for operators and integrators. Normative detail lives in [VRP v0.1](../spec/VRP-v0.1.md).

## Boundary

A **boundary** is the slice of data being compared - not "the whole topic forever".

Examples:

- Kafka **offset range** per partition
- Iceberg / lake **snapshot id** range
- Time window (where supported by connectors)

Proofs are only meaningful for the boundary they declare. Reconcile the same offsets/snapshots on both sides.

## Identity vs content

| Concept | Role |
|---------|------|
| **Identity rule** | Which fields make a business key (`order_id`, or `order_id`+`line_id`) |
| **Content fields** | Which fields must match for a "same record" match |
| **Exclude fields** | Fields ignored for hashing even if present on the row |

Two records **match** when identity hashes equal **and** content hashes equal.

- Same id, different content -> **mutation**
- Source id with no sink match -> **drop** (missing)
- More sink copies than source for an id -> **duplicate**

## Fingerprint

For each record Veridata computes:

1. `id_hash` - salted hash of canonical identity bytes
2. `content_hash` - salted hash of canonical content bytes
3. `fp` - fingerprint combining id + content

Raw values never appear in the VRP - only these hashes (and positions / Merkle proofs).

## Salt

A **32-byte random salt** per proof run.

- Same salt => same id hashes for the same record (needed so source and sink can match)
- Different salts across proofs => id hashes are not trivially correlatable across proofs

Always use a fresh OS-random salt in production (`generate_salt()` or the CLI pipeline).

## Multiset reconcile

Veridata treats source and sink as **multisets** of fingerprints (duplicates count).

High-level algorithm:

1. Group by `id_hash`
2. Pair equal `content_hash` copies as matches
3. Remaining same-id pairs with different content -> mutations
4. Leftover source copies -> missing (drops)
5. Higher sink multiplicity -> duplicates

## Merkle commitments

- Each fingerprint becomes a Merkle leaf
- Leaves are sorted; tree is built bottom-up
- Proof embeds **source**, **sink**, and **matched** commitments (`count` + `merkle_root`)
- Missing records include **inclusion proofs** against the source root

Offline verifiers check signatures, commitment arithmetic, and inclusion proofs without seeing raw rows.

## Verdict

| Verdict | Meaning |
|---------|---------|
| **PASS** | Within policy tolerances; no disallowed faults |
| **FAIL** | Drops / mutations / forbidden duplicates exceed policy |
| **UNVERIFIED** | Cannot honestly claim PASS (e.g. unsupported algorithm) - never a silent pass |

Policy tolerances (`max_drops`, `max_mutations`, duplicate policy) change when FAIL is raised, not whether evidence is recorded.

## Signature and offline verify

- Signing uses Ed25519 over canonical JSON (JCS-style) of the VRP (excluding signature / proof_id / created_at as defined in the spec)
- Anyone with the **public key** can run verify
- Tampering with signature, proof_id, Merkle paths, or commitment fields should yield **FAIL**

## What a VRP is for

| Use | How |
|-----|-----|
| Operator confidence | Reconcile after each batch |
| CI / promote gate | `verify --check` or library assert PASS |
| Auditor / partner | Share `.vrp.json` + public key only |
| Incident evidence | FAIL proof shows drop/dup/mutation hashes |

## What a VRP is not

- Not a full lineage catalog
- Not automatic repair / replay
- Not a guarantee of "exactly-once everywhere" - it is **verifiable reconciliation for a boundary**

## Diagram

<p align="center">
  <img src="../assets/vrp-pipeline-flow.png" alt="Fingerprint, reconcile, sign, verify flow" width="720">
</p>

## See also

- [Getting started](GETTING-STARTED.md)
- [Python guide](PYTHON-GUIDE.md)
- [CLI guide](CLI-GUIDE.md)
- [VRP v0.1 specification](../spec/VRP-v0.1.md)
