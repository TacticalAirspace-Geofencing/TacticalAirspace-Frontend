# -*- coding: utf-8 -*-

import streamlit as st
import requests
from aircraft_page import aircraft_page
from api_client import register_user, login_user, get_current_user

st.set_page_config(
    page_title="TacticalAirspace-Geofencing",
    page_icon="✈️",
    layout="wide",
)


def get_error_detail(response: requests.Response, fallback: str) -> str:
    try:
        data = response.json()
        if isinstance(data, dict):
            return str(data.get("detail", fallback))
    except ValueError:
        pass
    return f"{fallback} (HTTP {response.status_code})"


# ============================================================
# SESSION STATE YÖNETİMİ
# ============================================================

if "page" not in st.session_state:
    st.session_state.page = "login"

if "access_token" not in st.session_state:
    st.session_state.access_token = None

if "user_info" not in st.session_state:
    st.session_state.user_info = None


# ============================================================
# LOGIN PAGE (GİRİŞ EKRANI)
# ============================================================

def login_page():
    st.title("Welcome Back!")
    st.write("Login to your account.")

    with st.form("login_form"):
        username_or_email = st.text_input("Email Address or Username")
        password = st.text_input("Password", type="password")
        login_button = st.form_submit_button("Login", type="primary", use_container_width=True)

    if login_button:
        if username_or_email.strip() == "" or password == "":
            st.warning("Please fill in all fields.")
        else:
            try:
                response = login_user(username_or_email.strip(), password)
                if response.status_code == 200:
                    token_data = response.json()
                    token = token_data["access_token"]
                    st.session_state.access_token = token

                    try:
                        me_res = get_current_user(token)
                        if me_res.status_code == 200:
                            st.session_state.user_info = me_res.json()
                    except requests.RequestException:
                        st.session_state.user_info = None

                    st.success("Login successful! Redirecting...")
                    st.session_state.page = "aircraft"
                    st.rerun()
                else:
                    st.error(get_error_detail(response, "Login failed."))
            except requests.exceptions.ReadTimeout:
                st.error("Backend zaman aşımına uğradı. Birkaç saniye sonra tekrar dene.")
            except requests.exceptions.ConnectionError:
                st.error("Railway backend sunucusuna bağlanılamıyor. Servis durumunu ve BASE_URL adresini kontrol et.")
            except Exception as e:
                st.error(f"An error occurred: {e}")

    st.divider()

    if st.button("Don't have an account? Register", use_container_width=True):
        st.session_state.page = "register"
        st.rerun()


# ============================================================
# REGISTER PAGE (KAYIT EKRANI)
# ============================================================

def register_page():
    st.title("Create Account")
    st.write("Register to get started.")

    with st.form("register_form"):
        user_name = st.text_input("Username")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm Password", type="password")
        register_button = st.form_submit_button("Register", type="primary", use_container_width=True)

    if register_button:
        if not user_name.strip() or not email.strip() or not password or not confirm_password:
            st.warning("Please fill in all fields.")
        elif len(password) < 8:
            st.error("Password must have at least 8 characters.")
        elif password != confirm_password:
            st.error("Passwords do not match.")
        else:
            try:
                response = register_user(user_name.strip(), email.strip(), password)
                if response.status_code == 201:
                    st.success("Account created successfully! Please login.")
                    st.session_state.page = "login"
                    st.rerun()
                else:
                    st.error(f"Registration error: {get_error_detail(response, 'Registration failed.')}")
            except requests.exceptions.ReadTimeout:
                st.error("Backend zaman aşımına uğradı. Birkaç saniye sonra tekrar dene.")
            except requests.exceptions.ConnectionError:
                st.error("Railway backend sunucusuna bağlanılamıyor. Servis durumunu ve BASE_URL adresini kontrol et.")
            except Exception as e:
                st.error(f"An error occurred: {e}")

    st.divider()

    if st.button("Already have an account? Login", use_container_width=True):
        st.session_state.page = "login"
        st.rerun()


# ============================================================
# MAIN APPLICATION ROUTER
# ============================================================

if st.session_state.page == "login":
    login_page()

elif st.session_state.page == "register":
    register_page()

elif st.session_state.page == "aircraft":
    if not st.session_state.access_token:
        st.session_state.page = "login"
        st.rerun()

    col1, col2 = st.columns([4, 1])
    with col1:
        if st.session_state.user_info:
            uname = st.session_state.user_info.get("user_name", "User")
            uemail = st.session_state.user_info.get("email", "")
            st.success(f"Logged in as: **{uname}** ({uemail})")
    with col2:
        if st.button("Logout", use_container_width=True):
            st.session_state.tracking_active = False
            st.session_state.access_token = None
            st.session_state.user_info = None
            for key in ("aircraft_df", "last_update", "mock_mode"):
                st.session_state.pop(key, None)
            st.session_state.page = "login"
            st.rerun()

    aircraft_page()
