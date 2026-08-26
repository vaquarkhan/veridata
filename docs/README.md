# Veridata documentation

Guides for **users** (operators, data engineers, auditors) and **developers** (contributors, connector authors).

| Audience | Start here |
|----------|------------|
| **Users** | [User guide](users/README.md) · [Why / when / who](users/WHY-WHEN-WHO.md) |
| **Developers** | [Developer guide](developer/README.md) |
| **Everyone** | [Problem and positioning](POSITIONING.md) |

## Quick links

### Users
- [Why, when, and who](users/WHY-WHEN-WHO.md) - decision guide for adopters
- [Getting started](users/GETTING-STARTED.md) - install, first reconcile, first verify
- [Examples](../examples/README.md) - runnable Python scripts (pass/fail, mutations, policy)
- [Python guide](users/PYTHON-GUIDE.md) - `veridata-recon` API
- [CLI guide](users/CLI-GUIDE.md) - `veridata` binary commands
- [Concepts](users/CONCEPTS.md) - boundaries, fingerprints, VRP, verdicts
- [Cloud examples](connectors/CLOUD-EXAMPLES.md) - AWS / GCP / Azure / Databricks configs

### Developers
- [Testing and CI gates](developer/TESTING.md)
- [Coverage checklist](developer/COVERAGE-CHECKLIST.md)
- [Project status](developer/PROJECT-STATUS.md)
- [Roadmap](developer/ROADMAP.md)
- [Connectors / SPI](connectors/README.md)
- [Contributing](../CONTRIBUTING.md)

### Spec and design
- [VRP v0.1 specification](spec/VRP-v0.1.md) (normative)
- [ADR-001 Language](adr/ADR-001-language.md)
- [ADR-002 Reference path](adr/ADR-002-reference-path.md)
- [Conformance vectors](../conformance/)

### Packages
- [Python package README](../python/README.md) - PyPI `veridata-recon`
- [Changelog](../CHANGELOG.md)
- [Benchmarks](../BENCHMARKS.md)
- [Security](../SECURITY.md)
