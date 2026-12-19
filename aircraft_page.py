import streamlit as st
import pandas as pd
import requests
from datetime import datetime

from api_client import get_airplanes


# ==========================================
# AIRCRAFT TRACKING PAGE
# ==========================================

def aircraft_page():
    st.title("Tactical Airspace - Aircraft Tracking")
    st.write("Live aircraft tracking system")

    if "tracking_active" not in st.session_state:
        st.session_state.tracking_active = False

    if "aircraft_df" not in st.session_state:
        st.session_state.aircraft_df = pd.DataFrame()

    if "last_update" not in st.session_state:
        st.session_state.last_update = None

    if "mock_mode" not in st.session_state:
        st.session_state.mock_mode = False

    # ======================================
    # SIMULATION TOGGLE & START / STOP
    # ======================================

    st.toggle(
        "Simulation Mode (mock=true — Test Uçaklarını Ekle)",
        key="mock_mode",
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "▶ START",
            type="primary",
            disabled=st.session_state.tracking_active,
            use_container_width=True,
        ):
            st.session_state.tracking_active = True
            st.rerun()

    with col2:
        if st.button(
            "■ STOP",
            disabled=not st.session_state.tracking_active,
            use_container_width=True,
        ):
            st.session_state.tracking_active = False
            st.rerun()

    if st.session_state.tracking_active:
        mode_label = "Simulation + Live" if st.session_state.mock_mode else "Live Only"
        st.success(f"Tracking Active ({mode_label}) - Updating every 10 seconds")
    else:
        st.info("Tracking Stopped")

    refresh_interval = "10s" if st.session_state.tracking_active else None

    # ======================================
    # AIRCRAFT MAP
    # ======================================

    @st.fragment(run_every=refresh_interval)
    def show_aircraft():
        if st.session_state.tracking_active:
            try:
                token = st.session_state.get("access_token")
                airplanes = get_airplanes(token, mock=st.session_state.mock_mode)

                df = pd.DataFrame(airplanes)

                if not df.empty and {"latitude", "longitude"}.issubset(df.columns):
                    df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
                    df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")
                    df = df.dropna(subset=["latitude", "longitude"])
                    df = df[
                        df["latitude"].between(-90, 90)
                        & df["longitude"].between(-180, 180)
                    ].copy()
                else:
                    df = pd.DataFrame()

                st.session_state.aircraft_df = df
                st.session_state.last_update = datetime.now().strftime("%H:%M:%S")

            except requests.exceptions.HTTPError as error:
                status_code = error.response.status_code if error.response is not None else None
                if status_code == 401:
                    st.error("Session expired. Redirecting to login...")
                    st.session_state.tracking_active = False
                    st.session_state.access_token = None
                    st.session_state.user_info = None
                    for key in ("aircraft_df", "last_update", "mock_mode"):
                        st.session_state.pop(key, None)
                    st.session_state.page = "login"
                    st.rerun(scope="app")
                st.warning(f"API HTTP Error ({status_code}): {error}")

            except requests.exceptions.ReadTimeout:
                st.warning(
                    "Backend zaman aşımına uğradı (25 sn). Railway uyandırılıyor veya OpenSky yanıt vermiyor olabilir."
                )

            except (requests.RequestException, ValueError, KeyError, TypeError) as error:
                st.warning(f"API Error: {error}")

        df = st.session_state.aircraft_df

        if df.empty:
            if st.session_state.tracking_active and not st.session_state.mock_mode:
                st.warning(
                    "Canlı API şu an 0 uçak döndürdü (OpenSky hız sınırı/timeout olabilir). "
                    "Test için yukarıdaki Simulation Mode anahtarını açabilirsin."
                )
            else:
                st.info("No aircraft data available.")
            return

        # Metrikler
        m1, m2, m3 = st.columns(3)
        m1.metric("Aircraft Count", len(df))
        if "status" in df.columns:
            m2.metric("Violations", int((df["status"] == "VIOLATION").sum()))
            m3.metric("Risk (Buffer)", int((df["status"] == "RISK").sum()))

        if st.session_state.last_update:
            st.caption("Last update: " + st.session_state.last_update)

        # Harita (orijinal df tablosunu bozmamak için kopya üzerinden renklendirme)
        map_df = df.copy()
        if "status" in map_df.columns:
            color_map = {
                "VIOLATION": "#FF2B2B",
                "RISK": "#FFA500",
                "SAFE": "#00C853",
            }
            map_df["color"] = map_df["status"].map(color_map).fillna("#00C853")
            st.map(
                map_df,
                latitude="latitude",
                longitude="longitude",
                color="color",
                zoom=5,
                size=30,
            )
        else:
            st.map(
                map_df,
                latitude="latitude",
                longitude="longitude",
                zoom=5,
                size=30,
            )

        st.subheader("Aircraft Data")
        st.dataframe(df, use_container_width=True, hide_index=True)

    show_aircraft()
