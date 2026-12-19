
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

    # Uçak takibinin başlangıç durumunu belirle.
    if "tracking_active" not in st.session_state:
        st.session_state.tracking_active = False

    # En son alınan uçak verilerini sakla.
    if "aircraft_df" not in st.session_state:
        st.session_state.aircraft_df = pd.DataFrame()

    # Son başarılı güncelleme zamanı.
    if "last_update" not in st.session_state:
        st.session_state.last_update = None

    # ======================================
    # START / STOP BUTTONS
    # ======================================

    col1, col2 = st.columns(2)

    with col1:
        if st.button(
            "▶ START",
            type="primary",
            disabled=st.session_state.tracking_active,
            use_container_width=True
        ):
            st.session_state.tracking_active = True
            st.rerun()

    with col2:
        if st.button(
            "■ STOP",
            disabled=not st.session_state.tracking_active,
            use_container_width=True
        ):
            st.session_state.tracking_active = False
            st.rerun()

    # ======================================
    # TRACKING STATUS
    # ======================================

    if st.session_state.tracking_active:
        st.success("Tracking Active - Updating every 5 seconds")
    else:
        st.info("Tracking Stopped")

    # Takip açıksa otomatik yenile.
    refresh_interval = (
        "5s" if st.session_state.tracking_active else None
    )

    # ======================================
    # AIRCRAFT MAP
    # ======================================

    @st.fragment(run_every=refresh_interval)
    def show_aircraft():

        if st.session_state.tracking_active:

            try:
                # Backend'e GET /airplanes/live isteği gönder.
                token = st.session_state.get("access_token")
                airplanes = get_airplanes(token)


                # Gelen verileri tablo formatına dönüştür.
                df = pd.DataFrame(airplanes)

                if not df.empty:

                    df["latitude"] = pd.to_numeric(
                        df["latitude"], errors="coerce"
                    )

                    df["longitude"] = pd.to_numeric(
                        df["longitude"], errors="coerce"
                    )

                    # Geçersiz koordinatları temizle.
                    df = df.dropna(
                        subset=["latitude", "longitude"]
                    )

                    df = df[
                        df["latitude"].between(-90, 90)
                        & df["longitude"].between(-180, 180)
                    ].copy()

                # Son konumları sakla.
                st.session_state.aircraft_df = df

                # Son güncelleme zamanını kaydet.
                st.session_state.last_update = (
                    datetime.now().strftime("%H:%M:%S")
                )

            except (
                requests.RequestException,
                ValueError,
                KeyError,
                TypeError
            ) as error:
                st.warning(f"API Error: {error}")

        # STOP durumunda son kaydedilen konumları kullan.
        df = st.session_state.aircraft_df

        if df.empty:
            st.info("No aircraft data available.")
            return

        # Uçak sayısı.
        st.metric("Aircraft Count", len(df))

        # Son güncelleme.
        if st.session_state.last_update:
            st.caption(
                "Last update: " + st.session_state.last_update
            )

        # Harita.
        st.map(
            df,
            latitude="latitude",
            longitude="longitude",
            zoom=5,
            size=30
        )

        # Uçak bilgileri.
        st.subheader("Aircraft Data")

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    # Harita fonksiyonunu çağır.
    show_aircraft()
