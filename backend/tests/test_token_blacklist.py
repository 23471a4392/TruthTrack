import time
from app.core.token_blacklist import TokenBlacklist


def test_token_blacklist_revokes_and_prunes_expired_entries():
    bl = TokenBlacklist()
    future = time.time() + 120
    past = time.time() - 10

    bl.revoke("jti-active", future)
    bl.revoke("jti-expired", past)

    assert bl.is_revoked("jti-active") is True
    assert bl.is_revoked("jti-expired") is False
    assert bl.is_revoked("jti-unknown") is False
