<p align="center">
  <img src="docs/assets/veridata-banner.png" alt="Veridata - Verifiable Reconciliation Proofs" width="720">
</p>

# veridata

[![PyPI](https://img.shields.io/pypi/v/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![PyPI downloads](https://img.shields.io/pypi/dm/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![Python versions](https://img.shields.io/pypi/pyversions/veridata-recon.svg)](https://pypi.org/project/veridata-recon/)
[![CI](https://github.com/vaquarkhan/veridata/actions/workflows/ci.yml/badge.svg)](https://github.com/vaquarkhan/veridata/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)

**Author:** [Vaquar Khan](https://github.com/vaquarkhan)

**Verifiable Reconciliation Proofs (VRPs)** for data pipelines: cryptographically prove that a sink faithfully reflects a source over a defined boundary, with explicit evidence of drops, duplicates, and silent mutations.

**Docs:** [Documentation hub](docs/README.md) · [Why / when / who](docs/users/WHY-WHEN-WHO.md) · [Users](docs/users/README.md) · [Developers](docs/developer/README.md) · [Getting started](docs/users/GETTING-STARTED.md) · [Examples](examples/README.md)

---

## The problem this library fixes

Most data pipelines only tell you whether the **job crashed**. They do **not** tell you whether the **data** is correct.

When a Kafka topic, CDC stream, or batch export lands in Iceberg, BigQuery, or a warehouse:

| Failure mode | What happens | Typical monitoring |
|--------------|--------------|--------------------|
| **Drop** | Rows never arrive | Often invisible if counts are approximate |
| **Duplicate** | Rows appear twice | May look like "more data" / success |
| **Mutation** | A field changes quietly (amount, status, key) | Schema still valid; job still green |

Those faults flow into **dashboards, risk reports, and ML features**. By the time someone notices, the blast radius is already large - especially in regulated or financial systems.

<p align="center">
  <img src="docs/assets/problem-silent-corruption.png" alt="Silent corruption: green pipeline job still delivers dropped, duplicated, or mutated rows into dashboards" width="820">
</p>

### Why row counts and "green jobs" are not enough

- A **green Spark/Flink job** only means the process exited successfully.
- A **row-count check** can pass when 100 rows left the source and 100 *different* rows arrived in the sink.
- A **schema check** can pass when `amount` changed from `10.00` to `10.01`.
- Teams across source and sink often **cannot share raw records** (PII, contracts, network boundaries), so they cannot eyeball equality.

**The missing piece:** an independently verifiable receipt that says "over this boundary, source and sink match under this policy" - or exactly *how* they do not.

---

## What Veridata does

Veridata produces a **signed VRP** (Verifiable Reconciliation Proof):

1. **Fingerprint** each record with salted hashes (raw values never appear in the proof).
2. **Reconcile** source vs sink as a multiset (match / drop / dup / mutation).
3. **Commit** to Merkle roots + counts for source, sink, and matched sets.
4. **Sign** the proof (Ed25519) so a third party can verify it offline with only the public key.
5. Emit a clear **verdict**: `PASS`, `FAIL`, or `UNVERIFIED`.

<p align="center">
  <img src="docs/assets/solution-vrp-fix.png" alt="Veridata reconciles source and sink fingerprints into a signed VRP, then offline verify PASS or FAIL" width="820">
</p>

### Problems this library is built to solve

| You need to... | Veridata helps by... |
|----------------|----------------------|
| Catch **silent** pipeline corruption | Detecting drops, duplicates, and content mutations over a boundary |
| Prove integrity to **auditors / other teams** | Shipping a signed proof anyone can verify offline |
| Avoid sharing **raw PII** | Putting only salted hashes and positions in the VRP |
| Gate **CI / promote-to-prod** | `verify --check` / library verify returning FAIL on tamper or mismatch |
| Compare **different systems** (e.g. Kafka vs Iceberg) | Using the same fingerprint + reconcile engine behind connectors |

### What it does *not* do

- It does **not** auto-replay missing data or write to a DLQ (your orchestrator does that).
- It does **not** replace monitoring tools; it adds a **cryptographic integrity gate**.

<p align="center">
  <img src="docs/assets/silent-corruption-vs-vrp.png" alt="Without VRP corrupted data reaches dashboards; with Veridata a verification gate blocks bad promotes" width="820">
</p>

---

## Install (PyPI)

Published package: **[`veridata-recon`](https://pypi.org/project/veridata-recon/)** (current: **0.1.1**).

> Name note: `veridata` on PyPI is an unrelated pandas cleaner. Use **`veridata-recon`**.

```bash
pip install veridata-recon
```

```python
import veridata_recon as vr

salt = vr.generate_salt()
result = vr.reconcile(
    source=[{"order_id": "1", "amount": "10"}],
    sink=[{"order_id": "1", "amount": "10"}],
    identity_rule="composite:[order_id]",
    content_fields=["order_id", "amount"],
    salt=salt,
)
print(result["verdict"])  # PASS
```

## How a VRP works (end-to-end)

<p align="center">
  <img src="docs/assets/vrp-pipeline-flow.png" alt="Source and sink fingerprints feed reconcile, produce a signed VRP, then offline verify PASS or FAIL" width="820">
</p>

Given a **boundary** (offset range, time window, or batch id), a VRP commits to:

1. **Source commitment** - count + Merkle root of source fingerprints
2. **Sink commitment** - count + Merkle root of sink fingerprints
3. **Reconciliation evidence** - matched multiset, missing (drops), duplicated, mutated records
4. **Policy verdict** - PASS, FAIL, or UNVERIFIED
5. **Signature** - Ed25519 over canonical document bytes

Proofs contain **only salted hashes** - never raw field values or identities.

## Features

### Proof engine
- Normative **VRP v0.1** spec + conformance suite (5 vectors, JSON Schema, Python reference verifier)
- Deterministic reconcile: **drop**, **duplicate**, and **mutation** detection with multiset evidence
- **Sorted Merkle** commitments + **Ed25519** signatures over canonical JSON (JCS)
- Offline verifier: signature, commitments, Merkle inclusion proofs, policy verdict recompute
- Property tests, architecture gates, and **100% line-coverage** CI on `core` + `proof`

### CLI and integration
- `veridata` binary: `init` -> `reconcile` -> `verify` -> `report` -> `doctor`
- CI gate: `veridata verify --check` (exit code + `CHECK=OK|FAIL`)
- Prometheus-style metrics export
- Pluggable **SPI**: `SourceConnector` / `SinkConnector`

### Reference path (demo)
- **Memory Kafka** -> **filesystem Iceberg** with fault-injected E2E tests
- Demo scripts: `scripts/demo.sh`, `scripts/demo.ps1`

### Cloud (P4) - `cargo build -p veridata-cli --features cloud`
| Platform | Source | Sink | Proof store | Signing |
|----------|--------|------|-------------|---------|
| **AWS** | MSK (IAM) | Iceberg on S3 | S3 | AWS KMS |
| **GCP** | Pub/Sub | BigQuery SQL pushdown | GCS | Cloud KMS |
| **Azure** | Event Hubs | Delta on ADLS | ADLS | Key Vault |
| **Databricks** | (via lake) | Delta / Unity Catalog | S3 / ADLS | Cloud KMS |

See [cloud examples](docs/connectors/CLOUD-EXAMPLES.md).

### Supply chain
- Dependabot for Cargo, Python, and GitHub Actions
- PyPI publish workflow (Trusted Publishing) on `python-v*` tags

## What we do not ship

- Automated remediation, DLQ routing, or idempotent replay (detect + prove only)
- Inline zero-trust gate inside your runtime (you call reconcile/verify)

## Quick start (Rust CLI)

```bash
cargo build -p veridata-cli
cargo run -p veridata-cli -- init
cargo run -p veridata-cli -- reconcile --demo
cargo run -p veridata-cli -- verify
cargo run -p veridata-cli -- report
```

Cloud connectors:

```bash
cargo build -p veridata-cli --features cloud
```

## Documentation

**Hub:** [docs/README.md](docs/README.md)

### For users (operators, data engineers, auditors)

| Guide | Description |
|-------|-------------|
| [User guide](docs/users/README.md) | Overview and path picker |
| [Why, when, and who](docs/users/WHY-WHEN-WHO.md) | Decision guide for adopters |
| [Getting started](docs/users/GETTING-STARTED.md) | Install, first reconcile, CI gate |
| [Examples](examples/README.md) | Runnable Python scripts + sample JSON |
| [Python guide](docs/users/PYTHON-GUIDE.md) | `veridata-recon` API in depth |
| [CLI guide](docs/users/CLI-GUIDE.md) | `init` / `reconcile` / `verify` / `report` / `doctor` |
| [Concepts](docs/users/CONCEPTS.md) | Boundaries, fingerprints, salt, verdicts |
| [Cloud examples](docs/connectors/CLOUD-EXAMPLES.md) | AWS / GCP / Azure / Databricks configs |
| [Python package README](python/README.md) | PyPI package summary |

### For developers (contributors, connector authors)

| Guide | Description |
|-------|-------------|
| [Developer guide](docs/developer/README.md) | Architecture, build, hooks, bindings |
| [Testing and CI](docs/developer/TESTING.md) | Gates, coverage, Windows notes |
| [Coverage checklist](docs/developer/COVERAGE-CHECKLIST.md) | 100% core + proof targets |
| [Project status](docs/developer/PROJECT-STATUS.md) | Verified vs outstanding |
| [Roadmap](docs/developer/ROADMAP.md) | P4/P5 backlog |
| [Connectors / SPI](docs/connectors/README.md) | Connector layout |
| [Contributing](CONTRIBUTING.md) | PR and commit rules |

### Spec and design

| Doc | Description |
|-----|-------------|
| [VRP v0.1 specification](docs/spec/VRP-v0.1.md) | Normative proof format |
| [Positioning](docs/POSITIONING.md) | Honest claims vs oversell |
| [Conformance vectors](conformance/) | Canonical PASS/FAIL fixtures |
| [Changelog](CHANGELOG.md) | Release history |
| [Benchmarks](BENCHMARKS.md) | Performance notes |
| [Security](SECURITY.md) | Reporting and policy |

## License

Apache-2.0 - see [LICENSE](LICENSE).
