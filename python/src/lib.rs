use pyo3::prelude::*;
use pyo3::exceptions::{PyValueError, PyIOError};
use std::collections::BTreeMap;
use std::path::Path;

use veridata_core::canon::{CanonValue, Record};
use veridata_core::hash::hasher_for;
use veridata_core::model::{
    CanonSpec, DuplicatePolicy, Fingerprint, Policy, Tolerances,
};
use veridata_core::recon::{build_fingerprint_with_hasher, kafka_pos, reconcile};
use veridata_proof::sign::KeyPair;
use veridata_proof::Signer;
use veridata_proof::verify::{verify_file, VerifyOutcome};

// ─── Hashing ────────────────────────────────────────────────────────────────

/// Compute a SHA-256 or BLAKE3 hash of arbitrary bytes.
///
/// Args:
///     data: bytes to hash
///     algorithm: "sha256" (default) or "blake3"
///
/// Returns:
///     hex-encoded 32-byte hash string
#[pyfunction]
#[pyo3(signature = (data, algorithm = "sha256"))]
fn hash_bytes(data: &[u8], algorithm: &str) -> PyResult<String> {
    let hasher = hasher_for(algorithm)
        .map_err(|e| PyValueError::new_err(format!("{e}")))?;
    Ok(hex::encode(hasher.hash(data)))
}

// ─── Fingerprinting ─────────────────────────────────────────────────────────

/// Build a fingerprint for a single record.
///
/// Args:
///     record: dict mapping field names to string values
///     identity_rule: e.g. "composite:[order_id,line_id]"
///     content_fields: list of field names included in content hash
///     salt: 32-byte salt as hex string
///     position: integer offset (Kafka-style position)
///     algorithm: "sha256" (default) or "blake3"
///
/// Returns:
///     dict with keys: id_hash, content_hash, fingerprint (all hex)
#[pyfunction]
#[pyo3(signature = (record, identity_rule, content_fields, salt, position = 0, algorithm = "sha256"))]
fn fingerprint(
    record: BTreeMap<String, String>,
    identity_rule: &str,
    content_fields: Vec<String>,
    salt: &str,
    position: u64,
    algorithm: &str,
) -> PyResult<PyObject> {
    let salt_bytes = hex::decode(salt)
        .map_err(|e| PyValueError::new_err(format!("invalid salt hex: {e}")))?;

    let rec: Record = record
        .into_iter()
        .map(|(k, v)| (k, CanonValue::String(v)))
        .collect();

    let policy = Policy {
        identity_rule: identity_rule.to_string(),
        canon: CanonSpec::default(),
        hash_algorithm: algorithm.to_string(),
        content_fields: content_fields.clone(),
        exclude_fields: vec![],
        tolerances: Tolerances::default(),
        late_arrival_window: "900s".into(),
    };

    let hasher = hasher_for(algorithm)
        .map_err(|e| PyValueError::new_err(format!("{e}")))?;

    let fp = build_fingerprint_with_hasher(
        &rec,
        &content_fields,
        &salt_bytes,
        kafka_pos(position),
        &policy,
        hasher.as_ref(),
    )
    .map_err(|e| PyValueError::new_err(format!("{e}")))?;

    Python::with_gil(|py| {
        let dict = pyo3::types::PyDict::new_bound(py);
        dict.set_item("id_hash", hex::encode(fp.id_hash))?;
        dict.set_item("content_hash", hex::encode(fp.content_hash))?;
        dict.set_item("fingerprint", hex::encode(fp.fp))?;
        Ok(dict.into())
    })
}

// ─── Reconciliation ─────────────────────────────────────────────────────────

/// Reconcile source and sink fingerprint sets.
///
/// Args:
///     source_records: list of dicts (field_name -> string_value)
///     sink_records: list of dicts (field_name -> string_value)
///     identity_rule: e.g. "composite:[order_id,line_id]"
///     content_fields: list of field names included in content hash
///     salt: 32-byte salt as hex string
///     algorithm: "sha256" (default) or "blake3"
///     max_drops: tolerance for missing records (default 0)
///     max_mutations: tolerance for mutated records (default 0)
///     allow_duplicates: whether sink duplicates are allowed (default False)
///
/// Returns:
///     dict with keys: verdict, matched_count, missing, duplicated, mutated
#[pyfunction]
#[pyo3(signature = (
    source_records,
    sink_records,
    identity_rule,
    content_fields,
    salt,
    algorithm = "sha256",
    max_drops = 0,
    max_mutations = 0,
    allow_duplicates = false
))]
fn reconcile_records(
    source_records: Vec<BTreeMap<String, String>>,
    sink_records: Vec<BTreeMap<String, String>>,
    identity_rule: &str,
    content_fields: Vec<String>,
    salt: &str,
    algorithm: &str,
    max_drops: u64,
    max_mutations: u64,
    allow_duplicates: bool,
) -> PyResult<PyObject> {
    let salt_bytes = hex::decode(salt)
        .map_err(|e| PyValueError::new_err(format!("invalid salt hex: {e}")))?;

    let policy = Policy {
        identity_rule: identity_rule.to_string(),
        canon: CanonSpec::default(),
        hash_algorithm: algorithm.to_string(),
        content_fields: content_fields.clone(),
        exclude_fields: vec![],
        tolerances: Tolerances {
            max_drops,
            duplicates: if allow_duplicates {
                DuplicatePolicy::AllowIfSinkIdempotent
            } else {
                DuplicatePolicy::Forbid
            },
            max_mutations,
        },
        late_arrival_window: "900s".into(),
    };

    let hasher = hasher_for(algorithm)
        .map_err(|e| PyValueError::new_err(format!("{e}")))?;

    let build_fps = |records: &[BTreeMap<String, String>]| -> PyResult<Vec<Fingerprint>> {
        records
            .iter()
            .enumerate()
            .map(|(i, r)| {
                let rec: Record = r
                    .iter()
                    .map(|(k, v)| (k.clone(), CanonValue::String(v.clone())))
                    .collect();
                build_fingerprint_with_hasher(
                    &rec,
                    &content_fields,
                    &salt_bytes,
                    kafka_pos(i as u64),
                    &policy,
                    hasher.as_ref(),
                )
                .map_err(|e| PyValueError::new_err(format!("{e}")))
            })
            .collect()
    };

    let src_fps = build_fps(&source_records)?;
    let snk_fps = build_fps(&sink_records)?;

    let output = reconcile(&src_fps, &snk_fps, &policy, hasher.as_ref())
        .map_err(|e| PyValueError::new_err(format!("{e}")))?;

    Python::with_gil(|py| {
        let result = pyo3::types::PyDict::new_bound(py);

        let verdict = match output.result.verdict {
            veridata_core::model::Verdict::Pass => "PASS",
            veridata_core::model::Verdict::Fail => "FAIL",
            veridata_core::model::Verdict::Unverified => "UNVERIFIED",
        };
        result.set_item("verdict", verdict)?;
        result.set_item("matched_count", output.result.matched.count)?;
        result.set_item("matched_merkle_root", hex::encode(output.result.matched.merkle_root))?;

        // Missing records
        let missing_list: Vec<PyObject> = output.result.missing.iter().map(|m| {
            let d = pyo3::types::PyDict::new_bound(py);
            d.set_item("id_hash", hex::encode(m.id_hash)).unwrap();
            d.into_any().unbind()
        }).collect();
        result.set_item("missing", missing_list)?;

        // Duplicated records
        let dup_list: Vec<PyObject> = output.result.duplicated.iter().map(|d_rec| {
            let d = pyo3::types::PyDict::new_bound(py);
            d.set_item("id_hash", hex::encode(d_rec.id_hash)).unwrap();
            d.set_item("source_multiplicity", d_rec.source_multiplicity).unwrap();
            d.set_item("sink_multiplicity", d_rec.sink_multiplicity).unwrap();
            d.into_any().unbind()
        }).collect();
        result.set_item("duplicated", dup_list)?;

        // Mutated records
        let mut_list: Vec<PyObject> = output.result.mutated.iter().map(|m_rec| {
            let d = pyo3::types::PyDict::new_bound(py);
            d.set_item("id_hash", hex::encode(m_rec.id_hash)).unwrap();
            d.set_item("source_content_hash", hex::encode(m_rec.source_content_hash)).unwrap();
            d.set_item("sink_content_hash", hex::encode(m_rec.sink_content_hash)).unwrap();
            d.into_any().unbind()
        }).collect();
        result.set_item("mutated", mut_list)?;

        Ok(result.into())
    })
}

// ─── Key Management ─────────────────────────────────────────────────────────

/// Generate a new Ed25519 signing key pair.
///
/// Returns:
///     dict with keys: private_key (base64), public_key (base64)
#[pyfunction]
fn generate_keypair() -> PyResult<PyObject> {
    let pair = KeyPair::generate();
    Python::with_gil(|py| {
        let dict = pyo3::types::PyDict::new_bound(py);
        dict.set_item("private_key", pair.private_key_b64())?;
        dict.set_item("public_key", pair.public_key_b64())?;
        Ok(dict.into())
    })
}

/// Load a key pair from a base64-encoded private key.
///
/// Args:
///     private_key_b64: base64-encoded 32-byte Ed25519 seed
///
/// Returns:
///     dict with keys: private_key (base64), public_key (base64)
#[pyfunction]
fn keypair_from_private(private_key_b64: &str) -> PyResult<PyObject> {
    let pair = KeyPair::from_private_key_b64(private_key_b64)
        .map_err(|e| PyValueError::new_err(format!("{e}")))?;
    Python::with_gil(|py| {
        let dict = pyo3::types::PyDict::new_bound(py);
        dict.set_item("private_key", pair.private_key_b64())?;
        dict.set_item("public_key", pair.public_key_b64())?;
        Ok(dict.into())
    })
}

// ─── Proof Verification ─────────────────────────────────────────────────────

/// Verify a VRP proof file offline.
///
/// Args:
///     proof_path: path to the .vrp.json file
///     public_key_b64: base64-encoded Ed25519 public key
///
/// Returns:
///     str: "PASS", "FAIL", or "UNVERIFIED"
#[pyfunction]
fn verify_proof(proof_path: &str, public_key_b64: &str) -> PyResult<String> {
    let path = Path::new(proof_path);
    let outcome = verify_file(path, public_key_b64)
        .map_err(|e| PyIOError::new_err(format!("{e}")))?;
    Ok(match outcome {
        VerifyOutcome::Pass => "PASS".to_string(),
        VerifyOutcome::Fail => "FAIL".to_string(),
        VerifyOutcome::Unverified => "UNVERIFIED".to_string(),
    })
}

/// Generate a random 32-byte salt and return it as hex.
#[pyfunction]
fn generate_salt() -> PyResult<String> {
    let salt = veridata_core::generate_proof_salt();
    Ok(hex::encode(salt))
}

// ─── Module ─────────────────────────────────────────────────────────────────

/// veridata_recon - Verifiable Reconciliation Proofs for Python
///
/// High-performance Rust-powered library for data pipeline reconciliation
/// with cryptographic proof generation and verification.
#[pymodule]
fn _native(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(hash_bytes, m)?)?;
    m.add_function(wrap_pyfunction!(fingerprint, m)?)?;
    m.add_function(wrap_pyfunction!(reconcile_records, m)?)?;
    m.add_function(wrap_pyfunction!(generate_keypair, m)?)?;
    m.add_function(wrap_pyfunction!(keypair_from_private, m)?)?;
    m.add_function(wrap_pyfunction!(verify_proof, m)?)?;
    m.add_function(wrap_pyfunction!(generate_salt, m)?)?;
    m.add("__version__", "0.1.0")?;
    Ok(())
}
