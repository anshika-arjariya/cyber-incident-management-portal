from utils.hashing import sha256_bytes, sha256_file

def test_hashing(tmp_path):
    data = b"harmless forensic evidence\n"
    p = tmp_path / "evidence.txt"; p.write_bytes(data)
    assert sha256_bytes(data) == sha256_file(p)
    assert len(sha256_file(p)) == 64
