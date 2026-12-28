import pandas as pd
import plotly.express as px
import streamlit as st
from database import query_all


def render(user):
    st.title("Security Operations Dashboard")
    where, params = ("", ()) if user["role"] == "admin" else (" WHERE i.reported_by = ?", (user["id"],))
    rows = query_all(f"""SELECT i.*, u.name reporter FROM incidents i JOIN users u ON u.id=i.reported_by{where}
                      ORDER BY i.created_at DESC""", params)
    df = pd.DataFrame(rows)
    total = len(df)
    under = int((df["status"] == "Under Investigation").sum()) if total else 0
    critical = int((df["severity"] == "Critical").sum()) if total else 0
    resolved = int((df["status"] == "Resolved").sum()) if total else 0
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Total Incidents", total); c2.metric("Under Investigation", under)
    c3.metric("Critical Incidents", critical); c4.metric("Resolved", resolved)
    if not total:
        st.info("No incidents have been reported yet. Use Report Incident to create the first record.")
        return
    left, right = st.columns(2)
    cat = df["incident_type"].value_counts().rename_axis("Category").reset_index(name="Count")
    sev = df["severity"].value_counts().rename_axis("Severity").reset_index(name="Count")
    status = df["status"].value_counts().rename_axis("Status").reset_index(name="Count")
    left.plotly_chart(px.bar(cat, x="Category", y="Count", title="Incidents by Category"), use_container_width=True)
    right.plotly_chart(px.pie(sev, names="Severity", values="Count", title="Severity Distribution", hole=.45,
                              color="Severity", color_discrete_map={"Low":"#16c784","Medium":"#f0b90b","High":"#ff8c42","Critical":"#ff4b4b"}), use_container_width=True)
    st.plotly_chart(px.bar(status, x="Status", y="Count", title="Incident Status"), use_container_width=True)
    st.subheader("Recent Incidents")
    recent = df[["id","title","incident_type","severity","status","incident_date","reporter"]].head(8).copy()
    recent["id"] = recent["id"].map(lambda x: f"INC-{x:05d}")
    recent.columns = ["Incident ID","Title","Category","Severity","Status","Date","Reporter"]
    st.dataframe(recent, use_container_width=True, hide_index=True)
