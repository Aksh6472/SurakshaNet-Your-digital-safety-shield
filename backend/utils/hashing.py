"""
SurakshaNet — Content Hashing
SHA-256 for exact-match (text/URL) and perceptual hashing for near-duplicate media.
Ref: Phase 16 Steps 16.2, 16.3
"""

import hashlib
import io
from typing import Optional


def sha256_hash(content: str) -> str:
    """
    Compute SHA-256 hash for exact-match content (normalized text or URL).
    Always hash the normalized content, not the raw input.
    """
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def compute_perceptual_hash(image_bytes: bytes) -> Optional[str]:
    """
    Compute perceptual hash (pHash) for image content.
    Tolerates minor re-compression, cropping, and resizing.
    
    Returns hex string of the hash, or None if computation fails.
    """
    try:
        from PIL import Image
        import imagehash

        image = Image.open(io.BytesIO(image_bytes))
        phash = imagehash.phash(image)
        return str(phash)
    except ImportError:
        # imagehash not installed; fall back to content hash
        return sha256_hash(hashlib.md5(image_bytes).hexdigest())
    except Exception:
        return None


def hamming_distance(hash1: str, hash2: str) -> int:
    """
    Compute Hamming distance between two hex hash strings.
    Used for perceptual hash similarity comparison.
    
    Threshold: <=10 bits is considered a near-duplicate.
    """
    if len(hash1) != len(hash2):
        return 999  # Incomparable

    # Convert hex to binary and count differing bits
    try:
        int1 = int(hash1, 16)
        int2 = int(hash2, 16)
        xor = int1 ^ int2
        return bin(xor).count("1")
    except ValueError:
        return 999


# Hamming distance threshold for near-duplicate detection
# Ref: docs/performance.md — 10 bits tolerance
HAMMING_THRESHOLD = 10


def is_near_duplicate(hash1: str, hash2: str) -> bool:
    """Check if two perceptual hashes are within the near-duplicate threshold."""
    return hamming_distance(hash1, hash2) <= HAMMING_THRESHOLD


def compute_audio_hash(audio_bytes: bytes) -> str:
    """
    Compute content hash for audio files.
    Uses SHA-256 on raw bytes for now; could be extended with audio fingerprinting.
    """
    return hashlib.sha256(audio_bytes).hexdigest()
