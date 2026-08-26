# CLI guide

The `veridata` binary reconciles configured source/sink boundaries, writes signed VRP files, and verifies them offline.

## Build

```bash
git clone https://github.com/vaquarkhan/veridata.git
cd veridata
cargo build -p veridata-cli --release
```

Binary: `target/release/veridata` (Windows: `target\release\veridata.exe`).

Optional cloud connectors:

```bash
cargo build -p veridata-cli --release --features cloud
```

## Commands

| Command | Purpose |
|---------|---------|
| `veridata init` | Create `recon.yaml`, keys, warehouse, proof store dirs |
| `veridata reconcile [--demo]` | Fingerprint, reconcile, sign, save VRP |
| `veridata verify [--check]` | Offline-verify a proof (`latest` or path/id) |
| `veridata report` | Human-readable summary (no raw field values) |
| `veridata doctor` | Check config, keys, warehouse, proof store |

All commands accept `--config path/to/recon.yaml` (default `recon.yaml`).

## First demo

```bash
mkdir /tmp/veridata-demo && cd /tmp/veridata-demo
# point PATH at the built binary, or use cargo run -p veridata-cli --

veridata init
veridata reconcile --demo
veridata verify
veridata verify --check
veridata report
veridata doctor
```

`--demo` seeds in-memory Kafka-style messages and a local Iceberg warehouse under `.veridata/`.

## Layout after `init`

```text
recon.yaml
.veridata/
  keys/
    signing.key.b64
    signing.pub.b64
  proofs/
    <proof_id>.vrp.json
  warehouse/
  metrics.prom          # written after reconcile/verify
```

## `recon.yaml` (essentials)

Typical fields (see repo templates and [cloud examples](../connectors/CLOUD-EXAMPLES.md)):

- `source` - connector type, topic, offset boundary
- `sink` - warehouse path/table or cloud sink, snapshot boundary
- `policy` - `identity_rule`, `content_fields`, `exclude_fields`, tolerances
- `crypto` - key file paths; optional `kms_provider` / `kms_key_id` with `--features cloud`
- `store` - proofs directory; optional object-store kind for cloud

### Policy tips

- `content_fields` - business columns that must match
- `exclude_fields` - columns to ignore even if present
- `tolerances.max_drops` / `max_mutations` - allow small fault budgets
- `tolerances.duplicates` - `FORBID` or `ALLOW_IF_SINK_IDEMPOTENT`

## Verify options

```bash
veridata verify                 # latest proof
veridata verify <proof_id>      # by id
veridata verify --pubkey path   # override public key file
veridata verify --check         # CI-friendly: CHECK=OK|FAIL, exit 1 on fail
```

## Report

```bash
veridata report
```

Prints verdict, counts, and proof metadata without dumping raw business values.

## Doctor

```bash
veridata doctor
```

Validates YAML parse, key load, warehouse path, and proof store. Exit non-zero if any check fails.

## Metrics

After reconcile/verify, Prometheus text may be written next to the data dir (e.g. `.veridata/metrics.prom`):

- `veridata_reconcile_total`
- `veridata_verify_outcome_total{result="pass|fail"}`

## Cloud builds

```bash
cargo build -p veridata-cli --features cloud
```

Then set `source.type` / `sink.type` / `crypto.kms_provider` / `store.kind` as in [CLOUD-EXAMPLES.md](../connectors/CLOUD-EXAMPLES.md).

Default without the feature remains **memory Kafka + filesystem Iceberg**.

## Exit codes

| Situation | Exit |
|-----------|------|
| Success | 0 |
| `verify` / `verify --check` failure | 1 |
| `doctor` with failed checks | 1 |

## See also

- [Getting started](GETTING-STARTED.md)
- [Concepts](CONCEPTS.md)
- [Cloud examples](../connectors/CLOUD-EXAMPLES.md)
- [Benchmarks](../../BENCHMARKS.md)
