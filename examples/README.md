# Examples

Runnable samples for **users** of Veridata. Prefer the Python package unless you already build the Rust CLI.

## Quick start

```bash
pip install veridata-recon
python examples/python/01_basic_pass_fail.py
```

## Python examples

| Script | What it shows |
|--------|----------------|
| [python/01_basic_pass_fail.py](python/01_basic_pass_fail.py) | Clean PASS vs a drop (FAIL) |
| [python/02_mutations_and_duplicates.py](python/02_mutations_and_duplicates.py) | Silent mutation and sink duplicate |
| [python/03_policy_tolerances.py](python/03_policy_tolerances.py) | `max_drops` and `allow_duplicates` |
| [python/04_composite_keys_and_fingerprint.py](python/04_composite_keys_and_fingerprint.py) | Multi-field identity, fingerprint, keys |

Sample JSON inputs live under [python/data/](python/data/).

## Cloud / CLI configs

Operator-style `recon.yaml` fragments (MSK, Pub/Sub, Azure, Databricks):

- [docs/connectors/CLOUD-EXAMPLES.md](../docs/connectors/CLOUD-EXAMPLES.md)

## Guides

- [Why, when, and who](../docs/users/WHY-WHEN-WHO.md)
- [Getting started](../docs/users/GETTING-STARTED.md)
- [Python guide](../docs/users/PYTHON-GUIDE.md)
- [User guide](../docs/users/README.md)
