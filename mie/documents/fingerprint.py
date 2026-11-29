import hashlib


def content_sha256(content: bytes) -> str:
    """Stable content identifier used for cache keys and change detection."""
    return hashlib.sha256(content).hexdigest()
