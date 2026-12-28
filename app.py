import streamlit as st
from database import init_db
from auth import register_user, authenticate, login_user, logout_user, current_user
from modules import dashboard, incident_reporting, incident_management, evidence_management
from config import APP_TITLE

st.set_page_config(page_title=APP_TITLE, page_icon="🛡️", layout="wide", initial_sidebar_state="expanded")
init_db()

st.markdown("""
<style>
.stApp {background: radial-gradient(circle at 20% 0%, #10263b 0, #07111f 38%, #03070d 100%); color:#e8f4ff;}
[data-testid="stSidebar"] {background:#050c14; border-right:1px solid #12334b;}
[data-testid="stMetric"] {background:linear-gradient(145deg,#0b1d2b,#07121d); border:1px solid #164a68; padding:16px; border-radius:14px; box-shadow:0 0 20px #00d9ff0c;}
div[data-testid="stForm"], div[data-testid="stExpander"] {border-color:#164a68; border-radius:14px;}
.stButton>button, .stDownloadButton>button {border:1px solid #00c8ff; border-radius:9px;}
h1,h2,h3 {color:#dff8ff;} a {color:#36d7ff;}
</style>
""", unsafe_allow_html=True)


def auth_screen():
    st.markdown("<div style='text-align:center;padding-top:3vh'><h1>🛡️ Cyber Incident & Forensics Portal</h1><p style='color:#8fbad1'>Secure incident reporting · risk assessment · evidence integrity</p></div>", unsafe_allow_html=True)
    left, center, right = st.columns([1,1.35,1])
    with center:
        login_tab, register_tab = st.tabs(["Login", "Register"])
        with login_tab:
            with st.form("login"):
                email = st.text_input("Email")
                password = st.text_input("Password", type="password")
                submit = st.form_submit_button("Login", use_container_width=True)
            if submit:
                user = authenticate(email, password)
                if user:
                    login_user(user); st.success("Login successful."); st.rerun()
                else: st.error("Invalid email or password.")
        with register_tab:
            st.caption("New accounts are created with the User role. Admin accounts use create_admin.py.")
            with st.form("register"):
                name = st.text_input("Full Name")
                email = st.text_input("Email", key="reg_email")
                password = st.text_input("Password", type="password", key="reg_password")
                confirm = st.text_input("Confirm Password", type="password")
                submit_reg = st.form_submit_button("Create Account", use_container_width=True)
            if submit_reg:
                if password != confirm: st.error("Passwords do not match.")
                else:
                    ok, msg = register_user(name,email,password)
                    (st.success if ok else st.error)(msg)
    st.info("Local demonstration authentication: passwords are hashed, but Streamlit session_state is not a production-grade identity/session system.")


def main():
    user = current_user()
    if not user:
        auth_screen(); return
    with st.sidebar:
        st.markdown("## 🛡️ CYBER SOC")
        st.write(f"**{user['name']}**")
        st.caption(f"{user['email']} · {user['role'].upper()}")
        st.divider()
        pages = ["Dashboard", "Report Incident", "Manage Incidents", "Digital Evidence"]
        page = st.radio("Navigation", pages, label_visibility="collapsed")
        st.divider()
        if st.button("Logout", use_container_width=True):
            logout_user(); st.rerun()
    if page == "Dashboard": dashboard.render(user)
    elif page == "Report Incident": incident_reporting.render(user)
    elif page == "Manage Incidents": incident_management.render(user)
    elif page == "Digital Evidence": evidence_management.render(user)

if __name__ == "__main__":
    main()
