from mie.documents.fingerprint import content_sha256


def test_fingerprint_is_stable():
    assert content_sha256(b"mie") == content_sha256(b"mie")
    assert content_sha256(b"mie") != content_sha256(b"MIE")
