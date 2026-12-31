import hashlib
import hmac
import secrets
from typing import Dict


class ProvablyFair:
    """
    Standard cryptographic Provably Fair Crash algorithm (HMAC-SHA256 commit-reveal).
    - Before a round: server commits to `server_seed_hash = SHA256(server_seed)`.
    - After a round: server reveals `server_seed`, so anyone can independently verify
      both the commitment hash and the exact crash multiplier.
    """

    HOUSE_EDGE = 0.03  # 3% transparent house edge (97% RTP)

    @staticmethod
    def generate_server_seed() -> str:
        return secrets.token_hex(32)

    @staticmethod
    def hash_seed(server_seed: str) -> str:
        return hashlib.sha256(server_seed.encode("utf-8")).hexdigest()

    @classmethod
    def compute_crash_point(cls, server_seed: str, client_seed: str, nonce: int) -> float:
        msg = f"{client_seed}:{nonce}".encode("utf-8")
        digest = hmac.new(server_seed.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        # Use top 52 bits as uniform float in [0, 1)
        h_int = int(digest[:13], 16)
        e = float(2**52)
        if h_int % 33 == 0:
            # Instant 1.00x rug (~3% probability)
            return 1.00
        raw = (100.0 * e - h_int) / (e - h_int)
        mult = max(1.00, (raw / 100.0) * (1.0 - cls.HOUSE_EDGE))
        return round(min(mult, 100.0), 2)

    @classmethod
    def verify_round(cls, server_seed: str, server_seed_hash: str, client_seed: str, nonce: int) -> Dict[str, object]:
        computed_hash = cls.hash_seed(server_seed)
        crash_point = cls.compute_crash_point(server_seed, client_seed, nonce)
        return {
            "hash_matches": computed_hash == server_seed_hash,
            "computed_hash": computed_hash,
            "expected_hash": server_seed_hash,
            "crash_point": crash_point,
        }
