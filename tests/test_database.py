import database
from werkzeug.security import generate_password_hash

def test_database_persistence_and_foreign_keys(tmp_path, monkeypatch):
    db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DB_PATH", db)
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "EVIDENCE_DIR", tmp_path / "evidence")
    database.init_db()
    uid = database.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)",
        ("Test User","test@example.com",generate_password_hash("password123"),"user",database.now_iso()))
    iid = database.execute("""INSERT INTO incidents(title,incident_type,description,incident_date,affected_system,likelihood,impact,risk_score,severity,status,reported_by,resolution_notes,created_at,updated_at)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", ("Test","Phishing","Harmless test","2026-01-01","Lab PC",2,3,6,"Medium","Reported",uid,"",database.now_iso(),database.now_iso()))
    row = database.query_one("SELECT * FROM incidents WHERE id=?", (iid,))
    assert row["title"] == "Test" and row["reported_by"] == uid
