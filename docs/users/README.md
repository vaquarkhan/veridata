# User guide

This section is for **data engineers, platform operators, and auditors** who want to *use* Veridata - not necessarily contribute to the Rust codebase.

## What you get

Veridata proves that data moved correctly from a **source** to a **sink** over a defined **boundary**. It detects:

- **Drops** - records present in source but missing in sink
- **Duplicates** - extra copies in the sink
- **Mutations** - same identity, different content

It produces a signed **VRP** (Verifiable Reconciliation Proof) that a third party can verify offline with only a public key. Proofs contain **salted hashes**, not raw field values.

Start with **[Why, when, and who](WHY-WHEN-WHO.md)** if you are deciding whether Veridata fits your team.

## Choose your path

| Goal | Guide |
|------|-------|
| Why / when / who should use it | [Why, when, and who](WHY-WHEN-WHO.md) |
| First install and a working example in 10 minutes | [Getting started](GETTING-STARTED.md) |
| Runnable sample scripts | [examples/](../../examples/README.md) |
| Call reconcile / verify from Python | [Python guide](PYTHON-GUIDE.md) |
| Run the Rust CLI (`init`, `reconcile`, `verify`) | [CLI guide](CLI-GUIDE.md) |
| Understand fingerprints, boundaries, verdicts | [Concepts](CONCEPTS.md) |
| Wire AWS / GCP / Azure / Databricks | [Cloud examples](../connectors/CLOUD-EXAMPLES.md) |
| Integrate verify into CI | [Getting started - CI gate](GETTING-STARTED.md#ci-gate) |

## Install options

### Python (recommended for most users)

```bash
pip install veridata-recon
```

Package page: https://pypi.org/project/veridata-recon/

> Do **not** install PyPI package `veridata` - that is an unrelated pandas cleaner.

### Rust CLI (from source)

```bash
git clone https://github.com/vaquarkhan/veridata.git
cd veridata
cargo build -p veridata-cli --release
./target/release/veridata --help
```

## Diagrams

<p align="center">
  <img src="../assets/problem-silent-corruption.png" alt="Silent corruption problem" width="720">
</p>

<p align="center">
  <img src="../assets/solution-vrp-fix.png" alt="VRP solution flow" width="720">
</p>

## Support materials

- [Positioning](../POSITIONING.md) - honest claims (what is shipped vs not)
- [VRP v0.1 spec](../spec/VRP-v0.1.md) - normative proof format
- [Security policy](../../SECURITY.md)
