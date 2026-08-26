# Developer guide

For **contributors**, connector authors, and anyone changing core / proof / CI.

## Start here

| Doc | When to read |
|-----|----------------|
| [TESTING.md](TESTING.md) | How to run tests, gates, coverage |
| [COVERAGE-CHECKLIST.md](COVERAGE-CHECKLIST.md) | 100% line targets for core + proof |
| [PROJECT-STATUS.md](PROJECT-STATUS.md) | What is verified vs outstanding |
| [ROADMAP.md](ROADMAP.md) | P4/P5 remaining work |
| [../../CONTRIBUTING.md](../../CONTRIBUTING.md) | PR expectations, hooks, style |

## Architecture (short)

```text
veridata-core     pure reconcile / hash / canon (no I/O)
veridata-proof    VRP build, sign, verify, JCS, CBOR
veridata-spi      SourceConnector / SinkConnector traits
connectors/*      Kafka, Iceberg, cloud connectors
veridata-cli      operator binary
python/           PyO3 bindings -> PyPI veridata-recon
```

Rules of thumb:

- Connectors depend on `spi` + `core`, **not** on `proof`.
- Spec ([VRP-v0.1.md](../spec/VRP-v0.1.md)) wins over code when they diverge - fix code or amend spec deliberately.
- Never emit silent `PASS` when verification is incomplete - use `UNVERIFIED` with a reason.

## Clone and build

```bash
git clone https://github.com/vaquarkhan/veridata.git
cd veridata
cargo build --workspace
cargo test --workspace
python conformance/validate_p0.py
```

Coverage (Ubuntu / WSL recommended on Windows):

```bash
./scripts/run-coverage.sh
# or: powershell -File scripts/run-coverage.ps1
```

## Git hooks

Install before committing (strips Cursor attribution footers):

```bash
./scripts/install-git-hooks.sh
# Windows: powershell -File scripts/install-git-hooks.ps1
```

## Python bindings

```bash
cd python
pip install maturin
maturin develop
pytest
```

Publish is via GitHub Actions on tags `python-v*` (see `.github/workflows/publish.yml`).

## Connectors

- [Connectors overview](../connectors/README.md)
- [Cloud examples](../connectors/CLOUD-EXAMPLES.md)
- ADRs: [ADR-001](../adr/ADR-001-language.md), [ADR-002](../adr/ADR-002-reference-path.md)

## User-facing docs (also useful)

If you change APIs or CLI flags, update:

- [User guide](../users/README.md)
- [Python guide](../users/PYTHON-GUIDE.md)
- [CLI guide](../users/CLI-GUIDE.md)
- [Getting started](../users/GETTING-STARTED.md)

## Full docs index

[Documentation hub](../README.md)
