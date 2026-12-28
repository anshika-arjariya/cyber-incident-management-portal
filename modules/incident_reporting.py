import streamlit as st
from datetime import date
from config import INCIDENT_TYPES
from database import execute, now_iso
from modules.risk_assessment import calculate_risk, severity_badge


def render(user):
    st.title("Report Cyber Incident")
    st.caption("Create a permanent incident record for investigation and evidence tracking.")
    with st.form("incident_form", clear_on_submit=True):
        title = st.text_input("Incident Title", max_chars=120)
        incident_type = st.selectbox("Incident Type", INCIDENT_TYPES)
        description = st.text_area("Incident Description", height=140, max_chars=4000)
        incident_date = st.date_input("Incident Date", value=date.today(), max_value=date.today())
        affected_system = st.text_input("Affected System", max_chars=200)
        c1, c2 = st.columns(2)
        likelihood = c1.slider("Likelihood", 1, 5, 3)
        impact = c2.slider("Impact", 1, 5, 3)
        score, severity = calculate_risk(likelihood, impact)
        st.markdown(f"**Calculated Risk:** {score}/25 &nbsp; {severity_badge(severity)}", unsafe_allow_html=True)
        submitted = st.form_submit_button("Submit Incident", use_container_width=True)
    if submitted:
        if not title.strip() or not description.strip() or not affected_system.strip():
            st.error("Title, description, and affected system are required.")
            return
        incident_id = execute("""INSERT INTO incidents
            (title,incident_type,description,incident_date,affected_system,likelihood,impact,risk_score,severity,status,reported_by,resolution_notes,created_at,updated_at)
            VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (title.strip(), incident_type, description.strip(), incident_date.isoformat(), affected_system.strip(),
             likelihood, impact, score, severity, "Reported", user["id"], "", now_iso(), now_iso()))
        st.success(f"Incident INC-{incident_id:05d} reported successfully with {severity} severity.")
