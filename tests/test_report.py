import database
from modules import report_generator
from werkzeug.security import generate_password_hash

def test_pdf_generation(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "report.db")
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "EVIDENCE_DIR", tmp_path / "evidence")
    database.init_db()
    uid = database.execute("INSERT INTO users(name,email,password_hash,role,created_at) VALUES(?,?,?,?,?)", ("Admin","admin@test.com",generate_password_hash("password123"),"admin",database.now_iso()))
    iid = database.execute("""INSERT INTO incidents(title,incident_type,description,incident_date,affected_system,likelihood,impact,risk_score,severity,status,reported_by,resolution_notes,created_at,updated_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", ("PDF Test","Malware","Safe test record","2026-01-01","PC",4,4,16,"Critical","Reported",uid,"",database.now_iso(),database.now_iso()))
    report_generator.query_one = database.query_one; report_generator.query_all = database.query_all
    pdf = report_generator.generate_incident_pdf(iid, {"id":uid,"role":"admin"})
    assert pdf.startswith(b"%PDF") and len(pdf) > 1000
