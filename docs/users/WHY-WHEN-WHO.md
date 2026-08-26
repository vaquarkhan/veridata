# Why, when, and who should use Veridata

Short decision guide for adopters. For honest shipping claims, see also [Positioning](../POSITIONING.md).

## Why use Veridata

Pipelines usually report **job success**, not **content correctness**. A green exit code can still mean:

- rows never arrived (**drops**)
- the same identity landed twice (**duplicates**)
- fields changed without a schema error (**mutations**)

Those faults often reach dashboards, models, and regulated reports before anyone notices.

**Veridata** adds a cryptographic **Verifiable Reconciliation Proof (VRP)** over a defined source-to-sink **boundary**:

| You get | Why it matters |
|---------|----------------|
| Explicit PASS / FAIL / UNVERIFIED | Gate CI, deploys, or publish steps on math, not hope |
| Evidence of drops, dups, mutations | Debug the fault class instead of re-running blind |
| Salted hashes in the proof | Auditors verify without seeing raw PII in the VRP |
| Offline verify with a public key | Third parties check integrity without your private key or warehouse access |

**Why not only row counts or SQL spot-checks?** Counts miss same-count swaps and many mutations. Ad-hoc SQL audits are policy, not a signed, replayable proof. Veridata is built to **detect and prove**; it does not auto-replay or DLQ for you.

## When to use Veridata

Use it when a **wrong-but-committed** sink is expensive and you can define a clear boundary.

### Good fit

- Kafka / CDC / batch export into Iceberg, BigQuery, or a warehouse table
- Medallion or mesh handoffs (e.g. silver → gold) where consumers trust the snapshot
- Regulated or audited pipelines that need a third-party-verifiable receipt
- CI/CD gates: fail the pipeline if `verdict != PASS` or `verify` fails
- Post-migration or replay windows where silent loss is hard to spot in monitoring alone

### Wait or use something else when

| Situation | Prefer |
|-----------|--------|
| You only need schema or null checks | Great Expectations, dbt tests, warehouse constraints |
| You need automatic fix / DLQ / replay | Your orchestrator; Veridata proves the fault |
| Boundary is undefined (no stable identity or content fields) | Define identity + content policy first |
| You need a full proof-gated Iceberg publish protocol (Physical → Verify → Durable → Metadata) | That is **PVDM / Vaquar Pattern**; Veridata covers the **Verify / VRP** piece |

Typical first step: one critical boundary (e.g. `orders` topic → lake table), emit a VRP each batch, verify in CI.

## Who will use Veridata

| Role | How they use it |
|------|-----------------|
| **Data engineers** | Reconcile source vs sink in jobs or notebooks (`veridata-recon` or CLI); fix extractors when FAIL |
| **Platform / SRE** | Wire `reconcile` / `verify --check` into Airflow, GitHub Actions, or deploy gates; store proofs in object storage |
| **Analytics / ML owners** | Require a PASS proof before promoting a table or training set that depends on a boundary |
| **Security / compliance / auditors** | Offline-verify `.vrp.json` with the public key; review salted evidence without full raw dumps |
| **Connector / library authors** | Extend SPI connectors; follow [developer docs](../developer/README.md) |

You do **not** need to be a Rust contributor to use Veridata day to day. Most users start with:

```bash
pip install veridata-recon
```

or the CLI from this repo. See [Getting started](GETTING-STARTED.md) and [Examples](../../examples/README.md).

## Quick decision

| Question | If yes |
|----------|--------|
| Can a green job still ship wrong rows? | Veridata is relevant |
| Do you care enough to gate on a proof? | Integrate reconcile + verify |
| Do you need auto-remediation? | Pair with your own replay/DLQ; do not expect Veridata to heal |
| Do you need the full PVDM publish contract? | Use PVDM + Veridata for VRP, not Veridata alone as PVDM |

## Next steps

1. [Getting started](GETTING-STARTED.md)
2. [Examples](../../examples/README.md)
3. [Concepts](CONCEPTS.md) - boundaries, fingerprints, verdicts
4. [Positioning](../POSITIONING.md) - what is shipped vs oversold
