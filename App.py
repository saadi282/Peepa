import streamlit as st
import sqlite3
import hashlib
import pandas as pd
import numpy as np

# --- PAGE CONFIGURATION ---
st.set_page_config(page_title="Analytics Dashboard", page_icon="📊", layout="wide")

# --- DATABASE SETUP (SQLite) ---
def init_db():
    conn = sqlite3.connect("users.db", check_same_thread=False)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            username TEXT PRIMARY KEY,
            full_name TEXT,
            password TEXT
        )
    """)
    conn.commit()
    return conn

conn = init_db()

def hash_password(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

def register_user(username, full_name, password):
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (username, full_name, password) VALUES (?, ?, ?)",
            (username, full_name, hash_password(password)),
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def login_user(username, password):
    c = conn.cursor()
    c.execute(
        "SELECT full_name FROM users WHERE username = ? AND password = ?",
        (username, hash_password(password)),
    )
    return c.fetchone()

# --- SESSION STATE ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.full_name = ""

# --- AUTHENTICATION VIEW (LOGIN & SIGN UP) ---
def auth_page():
    st.title("🔐 Welcome to the Portal")
    st.write("Please log in or create an account to access the dashboard.")

    tab1, tab2 = st.tabs(["Login", "Sign Up"])

    with tab1:
        st.subheader("Login to Your Account")
        login_user_input = st.text_input("Username", key="login_user")
        login_pass_input = st.text_input("Password", type="password", key="login_pass")

        if st.button("Login", use_container_width=True):
            result = login_user(login_user_input, login_pass_input)
            if result:
                st.session_state.logged_in = True
                st.session_state.username = login_user_input
                st.session_state.full_name = result[0]
                st.rerun()
            else:
                st.error("Invalid username or password.")

    with tab2:
        st.subheader("Create a New Account")
        new_name = st.text_input("Full Name", key="reg_name")
        new_user = st.text_input("Choose a Username", key="reg_user")
        new_pass = st.text_input("Choose a Password", type="password", key="reg_pass")
        confirm_pass = st.text_input("Confirm Password", type="password", key="reg_confirm")

        if st.button("Sign Up", use_container_width=True):
            if not new_name or not new_user or not new_pass:
                st.warning("Please fill in all fields.")
            elif new_pass != confirm_pass:
                st.error("Passwords do not match.")
            else:
                if register_user(new_user, new_name, new_pass):
                    st.success("Account created successfully! Switch to the Login tab.")
                else:
                    st.error("Username already exists. Please choose another.")

# --- MAIN DASHBOARD VIEW ---
def dashboard_page():
    # Sidebar
    with st.sidebar:
        st.header(f"👋 Hello, {st.session_state.full_name}")
        st.caption(f"Logged in as: @{st.session_state.username}")
        st.divider()
        category = st.selectbox("Filter Department", ["All", "Engineering", "Marketing", "Sales"])
        if st.button("Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.full_name = ""
            st.rerun()

    st.title("📊 Performance & Analytics Dashboard")
    st.markdown("Overview of key metrics and operational data.")

    # KPI Metrics Row
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Revenue", "$48,250", "+12.5%")
    col2.metric("Active Users", "1,420", "+8.1%")
    col3.metric("Conversion Rate", "4.6%", "+0.4%")
    col4.metric("Pending Tasks", "18", "-3")

    st.divider()

    # Sample Dataset
    np.random.seed(42)
    df = pd.DataFrame({
        "Month": ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
        "Sales": [12000, 15000, 14500, 18000, 21000, 24500],
        "Expenses": [8000, 9200, 8900, 10500, 11200, 12000],
        "Users": [300, 420, 510, 680, 890, 1120]
    })

    # Charts Row
    chart_col1, chart_col2 = st.columns(2)
    with chart_col1:
        st.subheader("Monthly Sales vs Expenses")
        st.bar_chart(df.set_index("Month")[["Sales", "Expenses"]])

    with chart_col2:
        st.subheader("User Growth Trend")
        st.line_chart(df.set_index("Month")["Users"])

    # Data Table
    st.subheader("Recent Records")
    st.dataframe(df, use_container_width=True)

# --- APP ROUTER ---
if st.session_state.logged_in:
    dashboard_page()
else:
    auth_page()
      
