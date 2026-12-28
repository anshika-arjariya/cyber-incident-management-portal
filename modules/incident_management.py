import pandas as pd
import streamlit as st
from config import INCIDENT_TYPES, INCIDENT_STATUSES, SEVERITIES
from database import query_all, query_one, execute, now_iso
from modules.risk_assessment import severity_badge
from modules.report_generator import generate_incident_pdf
from utils.security import can_access_incident


def _load(user):
    base = """SELECT i.*,u.name reporter,u.email reporter_email FROM incidents i JOIN users u ON u.id=i.reported_by"""
    if user["role"] == "admin":
        return query_all(base + " ORDER BY i.created_at DESC")
    return query_all(base + " WHERE i.reported_by=? ORDER BY i.created_at DESC", (user["id"],))


def render(user):
    st.title("Incident Management")
    rows = _load(user)
    if not rows:
        st.info("No incidents available.")
        return
    c1,c2,c3,c4 = st.columns(4)
    search = c1.text_input("Search", placeholder="ID, title, system...")
    category = c2.selectbox("Category", ["All"] + INCIDENT_TYPES)
    severity = c3.selectbox("Severity", ["All"] + SEVERITIES)
    status = c4.selectbox("Status", ["All"] + INCIDENT_STATUSES)
    filtered = []
    for r in rows:
        hay = f"INC-{r['id']:05d} {r['title']} {r['affected_system']} {r['reporter']}".lower()
        if search and search.lower() not in hay: continue
        if category != "All" and r["incident_type"] != category: continue
        if severity != "All" and r["severity"] != severity: continue
        if status != "All" and r["status"] != status: continue
        filtered.append(r)
    if not filtered:
        st.warning("No incidents match the selected filters.")
        return
    df = pd.DataFrame([{ "Incident ID":f"INC-{r['id']:05d}", "Title":r["title"], "Category":r["incident_type"],
                         "Severity":r["severity"], "Status":r["status"], "Date":r["incident_date"], "Reporter":r["reporter"]} for r in filtered])
    st.dataframe(df, use_container_width=True, hide_index=True)
    options = {f"INC-{r['id']:05d} — {r['title']}": r["id"] for r in filtered}
    incident_id = options[st.selectbox("View incident details", list(options))]
    incident = query_one("""SELECT i.*,u.name reporter,u.email reporter_email FROM incidents i JOIN users u ON u.id=i.reported_by WHERE i.id=?""", (incident_id,))
    if not can_access_incident(user, incident):
        st.error("Not authorized."); return
    st.markdown(f"### INC-{incident_id:05d}: {incident['title']}")
    st.markdown(f"{severity_badge(incident['severity'])} &nbsp; **Risk:** {incident['risk_score']}/25 &nbsp; **Status:** {incident['status']}", unsafe_allow_html=True)
    a,b = st.columns(2)
    a.write(f"**Category:** {incident['incident_type']}  \n**Incident date:** {incident['incident_date']}  \n**Affected system:** {incident['affected_system']}")
    b.write(f"**Reporter:** {incident['reporter']}  \n**Likelihood:** {incident['likelihood']}/5  \n**Impact:** {incident['impact']}/5")
    st.write("**Description**"); st.write(incident["description"])
    st.write("**Resolution Notes**"); st.write(incident["resolution_notes"] or "No resolution notes yet.")
    if user["role"] == "admin":
        st.divider(); st.subheader("Admin Investigation Update")
        current = INCIDENT_STATUSES.index(incident["status"])
        with st.form(f"status_{incident_id}"):
            new_status = st.selectbox("Status", INCIDENT_STATUSES, index=current)
            notes = st.text_area("Resolution / Investigation Notes", value=incident["resolution_notes"] or "", max_chars=5000)
            save = st.form_submit_button("Save Update")
        if save:
            # Prevent moving backwards in the defined workflow.
            if INCIDENT_STATUSES.index(new_status) < current:
                st.error("Status cannot move backwards in the workflow.")
            elif new_status in ("Resolved","Closed") and not notes.strip():
                st.error("Resolution notes are required before resolving or closing an incident.")
            else:
                execute("UPDATE incidents SET status=?,resolution_notes=?,updated_at=? WHERE id=?",
                        (new_status, notes.strip(), now_iso(), incident_id))
                st.success("Incident updated successfully."); st.rerun()
    pdf = generate_incident_pdf(incident_id, user)
    st.download_button("Download PDF Incident Report", data=pdf, file_name=f"INC-{incident_id:05d}_report.pdf",
                       mime="application/pdf", use_container_width=True)
