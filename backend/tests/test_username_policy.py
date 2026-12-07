import pytest
from app.core.username_policy import validate_username_policy


def test_validate_username_policy_rejects_reserved_and_invalid_names():
    assert validate_username_policy("Elena_Vance") == "elena_vance"
    with pytest.raises(ValueError):
        validate_username_policy("admin")
    with pytest.raises(ValueError):
        validate_username_policy("ab")
