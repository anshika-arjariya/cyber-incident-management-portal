import uuid
from pathlib import Path
import streamlit as st
from config import EVIDENCE_DIR, MAX_EVIDENCE_SIZE_MB
from database import query_all, query_one, execute, now_iso
from utils.hashing import sha256_bytes, sha256_file
from utils.security import allowed_evidence, safe_evidence_path, can_access_incident


def _authorized_incidents(user):
    if user["role"] == "admin":
        return query_all("SELECT id,title,reported_by FROM incidents ORDER BY id DESC")
    return query_all("SELECT id,title,reported_by FROM incidents WHERE reported_by=? ORDER BY id DESC", (user["id"],))


def render(user):
    st.title("Digital Evidence")
    st.caption(f"Accepted: PNG, JPG, PDF, TXT, EML. Maximum {MAX_EVIDENCE_SIZE_MB} MB. Uploaded evidence is stored, never executed.")
    incidents = _authorized_incidents(user)
    if not incidents:
        st.info("No authorized incidents are available for evidence upload.")
        return
    labels = {f"INC-{x['id']:05d} — {x['title']}": x for x in incidents}
    selected = labels[st.selectbox("Incident", list(labels))]
    upload = st.file_uploader("Choose evidence file", type=["png","jpg","jpeg","pdf","txt","eml"])
    if upload and st.button("Securely Store Evidence", type="primary"):
        data = upload.getvalue()
        ok, message = allowed_evidence(upload.name, len(data))
        if not ok:
            st.error(message)
        else:
            suffix = Path(upload.name).suffix.lower()
            stored = f"{uuid.uuid4().hex}{suffix}"
            path = safe_evidence_path(stored)
            EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
            digest = sha256_bytes(data)
            execute("""INSERT INTO evidence(incident_id,original_filename,stored_filename,file_size,sha256_hash,uploaded_by,uploaded_at)
                       VALUES(?,?,?,?,?,?,?)""",
                    (selected["id"], upload.name, stored, len(data), digest, user["id"], now_iso()))
            st.success(f"Evidence stored. SHA-256: {digest}")
            st.rerun()
    st.subheader("Stored Evidence")
    evidence = query_all("""SELECT e.*,u.name uploader FROM evidence e JOIN users u ON u.id=e.uploaded_by
                            WHERE e.incident_id=? ORDER BY e.uploaded_at DESC""", (selected["id"],))
    if not evidence:
        st.info("No evidence attached to this incident.")
        return
    for item in evidence:
        with st.expander(f"EVD-{item['id']:05d} · {item['original_filename']}"):
            st.write(f"**Size:** {item['file_size']:,} bytes  |  **Uploaded by:** {item['uploader']}  |  **Time:** {item['uploaded_at']}")
            st.code(item["sha256_hash"], language=None)
            c1, c2 = st.columns(2)
            if c1.button("Verify Integrity", key=f"verify_{item['id']}"):
                fresh_incident = query_one("SELECT * FROM incidents WHERE id=?", (item["incident_id"],))
                if not can_access_incident(user, fresh_incident):
                    st.error("Not authorized.")
                else:
                    path = safe_evidence_path(item["stored_filename"])
                    if not path.exists(): st.error("File Missing")
                    elif sha256_file(path) == item["sha256_hash"]: st.success("Verified — SHA-256 matches the stored hash.")
                    else: st.error("Integrity Failed — the current file hash does not match.")
            path = safe_evidence_path(item["stored_filename"])
            if path.exists() and can_access_incident(user, query_one("SELECT * FROM incidents WHERE id=?", (item["incident_id"],))):
                c2.download_button("Download Evidence", data=path.read_bytes(), file_name=item["original_filename"],
                                   mime="application/octet-stream", key=f"dl_{item['id']}")
