import database, auth

def test_registration_and_login(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "auth.db")
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "EVIDENCE_DIR", tmp_path / "evidence")
    # auth imported query helpers, so point their globals to database helpers using patched DB path.
    auth.query_one = database.query_one; auth.execute = database.execute; auth.now_iso = database.now_iso
    database.init_db()
    ok, _ = auth.register_user("Alice", "alice@example.com", "password123")
    assert ok
    user = auth.authenticate("alice@example.com", "password123")
    assert user and user["role"] == "user"
    assert auth.authenticate("alice@example.com", "wrong") is None
