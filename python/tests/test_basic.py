"""Basic smoke tests for veridata-recon."""

import veridata_recon as vr


def test_version():
    assert vr.__version__ == "0.1.0"


def test_generate_salt():
    salt = vr.generate_salt()
    assert len(salt) == 64  # 32 bytes in hex


def test_hash_bytes_sha256():
    h = vr.hash_bytes(b"hello")
    assert len(h) == 64
    assert h == "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"


def test_hash_bytes_blake3():
    h = vr.hash_bytes(b"hello", algorithm="blake3")
    assert len(h) == 64


def test_fingerprint():
    salt = vr.generate_salt()
    fp = vr.fingerprint(
        record={"order_id": "1001", "amount": "99.99"},
        identity_rule="composite:[order_id]",
        content_fields=["order_id", "amount"],
        salt=salt,
    )
    assert "id_hash" in fp
    assert "content_hash" in fp
    assert "fingerprint" in fp
    assert len(fp["id_hash"]) == 64


def test_reconcile_pass():
    salt = vr.generate_salt()
    source = [
        {"order_id": "1001", "item": "widget", "qty": "5"},
        {"order_id": "1002", "item": "gadget", "qty": "3"},
    ]
    sink = [
        {"order_id": "1001", "item": "widget", "qty": "5"},
        {"order_id": "1002", "item": "gadget", "qty": "3"},
    ]
    result = vr.reconcile(
        source=source,
        sink=sink,
        identity_rule="composite:[order_id]",
        content_fields=["order_id", "item", "qty"],
        salt=salt,
    )
    assert result["verdict"] == "PASS"
    assert result["matched_count"] == 2
    assert result["missing"] == []
    assert result["duplicated"] == []
    assert result["mutated"] == []


def test_reconcile_missing():
    salt = vr.generate_salt()
    source = [
        {"order_id": "1001", "item": "widget"},
        {"order_id": "1002", "item": "gadget"},
        {"order_id": "1003", "item": "gizmo"},
    ]
    sink = [
        {"order_id": "1001", "item": "widget"},
        {"order_id": "1002", "item": "gadget"},
    ]
    result = vr.reconcile(
        source=source,
        sink=sink,
        identity_rule="composite:[order_id]",
        content_fields=["order_id", "item"],
        salt=salt,
    )
    assert result["verdict"] == "FAIL"
    assert len(result["missing"]) == 1


def test_reconcile_mutation():
    salt = vr.generate_salt()
    source = [
        {"order_id": "1001", "amount": "100.00"},
    ]
    sink = [
        {"order_id": "1001", "amount": "999.99"},  # mutated!
    ]
    result = vr.reconcile(
        source=source,
        sink=sink,
        identity_rule="composite:[order_id]",
        content_fields=["order_id", "amount"],
        salt=salt,
    )
    assert result["verdict"] == "FAIL"
    assert len(result["mutated"]) == 1


def test_generate_keypair():
    keys = vr.generate_keypair()
    assert "private_key" in keys
    assert "public_key" in keys
    # base64 of 32 bytes = 44 chars
    assert len(keys["public_key"]) == 44


def test_keypair_roundtrip():
    keys = vr.generate_keypair()
    keys2 = vr.keypair_from_private(keys["private_key"])
    assert keys2["public_key"] == keys["public_key"]


if __name__ == "__main__":
    test_version()
    test_generate_salt()
    test_hash_bytes_sha256()
    test_hash_bytes_blake3()
    test_fingerprint()
    test_reconcile_pass()
    test_reconcile_missing()
    test_reconcile_mutation()
    test_generate_keypair()
    test_keypair_roundtrip()
    print("All tests passed!")
