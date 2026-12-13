import hashlib

import pytest

from .preflight import verify_inventory


def test_changed_and_unlisted_files_block_local_verification(tmp_path):
    file = tmp_path / "weights"
    file.write_bytes(b"one")
    value = hashlib.sha256(file.read_bytes()).hexdigest()
    (tmp_path / "SHA256SUMS").write_text(value + "  weights\n")
    assert verify_inventory(tmp_path) == 1
    file.write_bytes(b"two")
    with pytest.raises(ValueError, match="Changed file"):
        verify_inventory(tmp_path)
    (tmp_path / "unexpected").touch()
    with pytest.raises(ValueError, match="inventory"):
        verify_inventory(tmp_path)
