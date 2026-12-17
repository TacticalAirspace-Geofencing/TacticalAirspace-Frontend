import streamlit as st
import pandas as pd
from api_client import get_alerts


def show_alerts_page():
    st.subheader("🚨 Alert Sessions (İhlal Oturumları)")

    token = st.session_state.get("access_token")
    if not token:
        st.warning("Alarmları görüntülemek için lütfen önce giriş yapın.")
        return

    col1, col2 = st.columns([3, 1])
    with col1:
        filter_choice = st.radio(
            "Duruma göre filtrele:",
            options=["ALL", "ACTIVE", "PASSIVE"],
            horizontal=True,
            key="alerts_status_filter"
        )
    with col2:
        st.write("")
        if st.button("🔄 Yenile", use_container_width=True):
            st.rerun()

    status_param = None if filter_choice == "ALL" else filter_choice
    success, result = get_alerts(token, status=status_param)

    if not success:
        st.error(f"Hata: {result}")
        return

    if not result:
        st.info("Seçili filtreye uygun herhangi bir alert oturumu bulunamadı.")
        return

    total_count = len(result)
    active_count = sum(1 for a in result if a.get("status") == "ACTIVE")
    passive_count = sum(1 for a in result if a.get("status") == "PASSIVE")

    m1, m2, m3 = st.columns(3)
    m1.metric("Toplam Oturum", total_count)
    m2.metric("Aktif (ACTIVE)", active_count)
    m3.metric("Pasif (PASSIVE)", passive_count)

    df = pd.DataFrame(result)

    for col in ["started_at", "last_seen_at", "ended_at"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
            df[col] = df[col].fillna("-")

    st.dataframe(df, use_container_width=True, hide_index=True)
