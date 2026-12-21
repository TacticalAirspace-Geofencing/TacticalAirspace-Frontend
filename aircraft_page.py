import pandas as pd
import pydeck as pdk
import streamlit as st
import io
import math
import struct
import wave

from api_client import get_airplanes, get_alerts, get_geofences

#SES İÇİN
@st.cache_data
def _generate_alert_beep(critical: bool = False) -> bytes:
    sample_rate = 22050
    tones = (
        [(980.0, 0.14), (0.0, 0.06), (1240.0, 0.18)]  # CRITICAL: çift tiz bip
        if critical
        else [(720.0, 0.18)]                          # Diğer: tek bip
    )
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for freq, duration in tones:
            total_samples = int(sample_rate * duration)
            fade = min(int(sample_rate * 0.01), total_samples // 2)
            for i in range(total_samples):
                if freq == 0.0:
                    sample = 0.0
                else:
                    env = 1.0
                    if i < fade:
                        env = i / fade
                    elif i > total_samples - fade:
                        env = (total_samples - i) / fade
                    sample = math.sin(2.0 * math.pi * freq * (i / sample_rate)) * env * 0.35
                frames.extend(struct.pack("<h", int(sample * 32767)))
        wf.writeframes(bytes(frames))
    return buf.getvalue()

def _zone_colors(clearance_level: int):
    level = int(clearance_level or 0)
    if level >= 3:
        return [220, 38, 38, 70], [239, 68, 68, 220]   # CRITICAL / kırmızı
    if level == 2:
        return [234, 88, 12, 60], [249, 115, 22, 220]   # HIGH / turuncu
    return [202, 138, 4, 55], [250, 204, 21, 220]       # MEDIUM / sarı


def _plane_style(status: str):
    if status == "VIOLATION":
        return [255, 45, 45, 245], 12000
    if status == "RISK":
        return [255, 165, 0, 235], 9000
    return [34, 197, 94, 215], 6000


def _severity_badge(severity: str | None) -> str:
    mapping = {
        "CRITICAL": "🔴 CRITICAL",
        "HIGH": "🟠 HIGH",
        "MEDIUM": "🟡 MEDIUM",
        "WARNING": "⚠️ WARNING",
    }
    return mapping.get(severity or "", "—")


def _status_badge(status: str | None) -> str:
    mapping = {
        "ACTIVE": "🚨 ACTIVE",
        "PASSIVE": "⚪ PASSIVE",
        "VIOLATION": "🔴 VIOLATION",
        "RISK": "🟠 RISK",
        "SAFE": "🟢 SAFE",
    }
    return mapping.get(status or "", status or "—")


def _format_ts(series: pd.Series) -> pd.Series:
    dt = pd.to_datetime(series, errors="coerce")
    return dt.dt.strftime("%Y-%m-%d %H:%M:%S").fillna("—")


def _load_geofences(token: str, force: bool = False):
    cached_token = st.session_state.get("geofences_cache_token")
    if force or cached_token != token or "geofences_cache" not in st.session_state:
        st.session_state["geofences_cache"] = get_geofences(token)
        st.session_state["geofences_cache_token"] = token
    return st.session_state["geofences_cache"]


def _build_map(airplanes: list, geofences: list) -> pdk.Deck:
    polygon_rows = []
    for gf in geofences:
        geom = gf.get("geometry") or {}
        if geom.get("type") != "Polygon":
            continue
        coords = geom.get("coordinates") or []
        if not coords or len(coords[0]) < 3:
            continue

        outer_ring = [[float(pt[0]), float(pt[1])] for pt in coords[0]]
        clearance = int(gf.get("required_clearance_level") or 0)
        fill_color, line_color = _zone_colors(clearance)
        min_alt = int(gf.get("min_altitude") or 0)
        max_alt = int(gf.get("max_altitude") or 0)

        polygon_rows.append({
            "polygon": outer_ring,
            "fill_color": fill_color,
            "line_color": line_color,
            "title": gf.get("name", "Restricted Zone"),
            "line1": f"Type: {gf.get('zone_type', 'N/A')}",
            "line2": f"Altitude: {min_alt}–{max_alt} m",
            "line3": f"Clearance Level: {clearance}",
        })

    plane_rows = []
    label_rows = []
    for ac in airplanes:
        lat = ac.get("latitude")
        lon = ac.get("longitude")
        if lat is None or lon is None:
            continue

        status = ac.get("status") or "SAFE"
        color, radius = _plane_style(status)
        callsign = (ac.get("callsign") or "N/A").strip()
        icao24 = ac.get("icao24") or ""
        alt = float(ac.get("altitude") or 0.0)
        vel = float(ac.get("velocity") or 0.0)
        zone_name = ac.get("violated_zone_name")
        severity = ac.get("severity")

        line3 = f"Severity: {severity}" if severity else "Zone: Clear"
        if zone_name:
            line3 = f"Zone: {zone_name} ({severity or status})"

        plane_rows.append({
            "longitude": float(lon),
            "latitude": float(lat),
            "color": color,
            "radius": radius,
            "title": f"{callsign} ({icao24})",
            "line1": f"Status: {status}",
            "line2": f"Alt: {alt:.0f} m | Vel: {vel:.1f} m/s",
            "line3": line3,
        })

        if status in ("VIOLATION", "RISK"):
            label_rows.append({
                "longitude": float(lon),
                "latitude": float(lat),
                "text": callsign,
                "color": [255, 255, 255, 240],
            })

    layers = []
    if polygon_rows:
        layers.append(
            pdk.Layer(
                "PolygonLayer",
                data=polygon_rows,
                get_polygon="polygon",
                get_fill_color="fill_color",
                get_line_color="line_color",
                line_width_min_pixels=2,
                filled=True,
                stroked=True,
                pickable=True,
                auto_highlight=True,
            )
        )

    if plane_rows:
        layers.append(
            pdk.Layer(
                "ScatterplotLayer",
                data=plane_rows,
                get_position="[longitude, latitude]",
                get_fill_color="color",
                get_line_color="[255, 255, 255, 210]",
                get_radius="radius",
                radius_min_pixels=5,
                radius_max_pixels=14,
                line_width_min_pixels=1,
                stroked=True,
                pickable=True,
            )
        )

    if label_rows:
        layers.append(
            pdk.Layer(
                "TextLayer",
                data=label_rows,
                get_position="[longitude, latitude]",
                get_text="text",
                get_color="color",
                get_size=12,
                get_alignment_baseline="'bottom'",
                get_pixel_offset=[0, -10],
                pickable=False,
            )
        )

    view_state = pdk.ViewState(
        latitude=39.0,
        longitude=35.2,
        zoom=5.1,
        pitch=0,
    )

    tooltip = {
        "html": "<b>{title}</b><br/>{line1}<br/>{line2}<br/>{line3}",
        "style": {
            "backgroundColor": "#111827",
            "color": "#F9FAFB",
            "fontSize": "12px",
            "padding": "8px",
            "borderRadius": "6px",
        },
    }

    return pdk.Deck(
        layers=layers,
        initial_view_state=view_state,
        map_style="https://basemaps.cartocdn.com/gl/dark-matter-gl-style/style.json",
        tooltip=tooltip,
    )


@st.fragment(run_every=10)
def _render_live_dashboard(token: str, mock_mode: bool, sound_enabled: bool):
    geofences = _load_geofences(token)
    airplanes = get_airplanes(token, mock=mock_mode)
    all_alerts = get_alerts(token)

    zone_name_map = {gf.get("id"): gf.get("name", f"Zone #{gf.get('id')}") for gf in geofences}
    active_alerts = [a for a in all_alerts if a.get("status") == "ACTIVE"]
    critical_active = [a for a in active_alerts if a.get("severity") == "CRITICAL"]

    seen_ids = st.session_state.setdefault("seen_alert_ids", set())
    current_active_ids = {a["id"] for a in active_alerts if "id" in a}
    new_alerts = [a for a in active_alerts if a.get("id") not in seen_ids]

    if new_alerts and sound_enabled:
        has_new_critical = any(a.get("severity") == "CRITICAL" for a in new_alerts)
        st.audio(
            _generate_alert_beep(critical=has_new_critical),
            format="audio/wav",
            autoplay=True,
        )
    # Sadece ekranda gördüklerini işaretle; sonradan tekrar ACTIVE düşen yeni ID'ler yeniden öter
    seen_ids.update(current_active_ids)
    # Üst alarm bandı
    if critical_active:
        st.error(
            f"🚨 {len(active_alerts)} ACTIVE violation session(s) — "
            f"{len(critical_active)} CRITICAL!"
        )
    elif active_alerts:
        st.warning(f"⚠️ {len(active_alerts)} ACTIVE violation session(s) detected.")

    tab_radar, tab_alerts, tab_zones = st.tabs(
        ["🗺️ Live Radar", "🚨 Alerts", "🛡️ Restricted Zones"]
    )

    with tab_radar:
        if not airplanes:
            st.warning(
                "Canlı API şu an 0 uçak döndürdü (OpenSky hız sınırı/timeout olabilir). "
                "Test için yukarıdaki Simulation Mode anahtarını açabilirsin."
            )

        violations = sum(1 for a in airplanes if a.get("status") == "VIOLATION")
        risks = sum(1 for a in airplanes if a.get("status") == "RISK")
        safe = sum(1 for a in airplanes if a.get("status") == "SAFE")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Aircraft", len(airplanes))
        c2.metric("Violations", violations)
        c3.metric("Risk (Buffer)", risks)
        c4.metric("Safe / Zones", f"{safe} / {len(geofences)}")

        deck = _build_map(airplanes, geofences)
        st.pydeck_chart(deck, use_container_width=True)
        st.caption(
            "Zones: 🔴 Level 3+  |  🟠 Level 2  |  🟡 Level 1  •  "
            "Aircraft: 🔴 VIOLATION  |  🟠 RISK  |  🟢 SAFE"
        )

        if airplanes:
            df = pd.DataFrame(airplanes)
            df["status"] = df["status"].apply(_status_badge)
            df["severity"] = df["severity"].apply(_severity_badge)
            cols = [
                "callsign",
                "icao24",
                "status",
                "severity",
                "violated_zone_name",
                "altitude",
                "velocity",
                "heading",
                "latitude",
                "longitude",
            ]
            display_cols = [c for c in cols if c in df.columns]
            st.dataframe(df[display_cols], use_container_width=True, hide_index=True)

    with tab_alerts:
        a1, a2, a3 = st.columns(3)
        passive_count = sum(1 for a in all_alerts if a.get("status") == "PASSIVE")
        a1.metric("Active Alerts", len(active_alerts))
        a2.metric("Critical Active", len(critical_active))
        a3.metric("Passive (Resolved)", passive_count)

        filter_choice = st.radio(
            "Alert Status Filter",
            ["ACTIVE", "PASSIVE", "ALL"],
            horizontal=True,
            key="alert_status_filter",
        )

        filtered = (
            all_alerts
            if filter_choice == "ALL"
            else [a for a in all_alerts if a.get("status") == filter_choice]
        )

        if not filtered:
            st.info(f"No {filter_choice.lower()} alert sessions found.")
        else:
            adf = pd.DataFrame(filtered)
            adf["zone"] = adf["geofence_id"].map(
                lambda gid: zone_name_map.get(gid, f"Zone #{gid}")
            )
            adf["status"] = adf["status"].apply(_status_badge)
            adf["severity"] = adf["severity"].apply(_severity_badge)
            for ts_col in ("started_at", "last_seen_at", "ended_at"):
                if ts_col in adf.columns:
                    adf[ts_col] = _format_ts(adf[ts_col])

            show_cols = [
                "id",
                "callsign",
                "icao24",
                "zone",
                "status",
                "severity",
                "started_at",
                "last_seen_at",
                "ended_at",
            ]
            st.dataframe(
                adf[[c for c in show_cols if c in adf.columns]],
                use_container_width=True,
                hide_index=True,
            )

    with tab_zones:
        if not geofences:
            st.info("Bu yetki seviyesinde görüntülenebilen aktif bölge yok.")
        else:
            zdf = pd.DataFrame(geofences)
            show_cols = [
                "id",
                "name",
                "zone_type",
                "required_clearance_level",
                "min_altitude",
                "max_altitude",
                "is_active",
            ]
            st.dataframe(
                zdf[[c for c in show_cols if c in zdf.columns]],
                use_container_width=True,
                hide_index=True,
            )

    st.caption("Live fallback telemetry source: [adsb.fi](https://adsb.fi)")


def aircraft_page():
    token = st.session_state.get("token") or st.session_state.get("access_token")
    if not token:
        st.error("Oturum anahtarı bulunamadı. Lütfen tekrar giriş yap.")
        return

    if "tracking" not in st.session_state:
        st.session_state["tracking"] = False

    st.title("Tactical Airspace - Aircraft Tracking")
    st.caption("Live aircraft tracking, 3D geofencing & alert lifecycle monitoring")

    col_mock, col_sound = st.columns([3, 1])
    with col_mock:
        mock_mode = st.toggle(
            "Simulation Mode (mock=true — Test Uçaklarını Ekle)",
            value=False,
            key="mock_mode_toggle",
        )
    with col_sound:
        sound_enabled = st.toggle(
            "🔊 Sound Alert",
            value=False,
            key="sound_alert_toggle",
        )

    col_start, col_stop, col_refresh = st.columns([2, 2, 1])
    if col_start.button("▶ START", use_container_width=True):
        st.session_state["tracking"] = True
        st.session_state["seen_alert_ids"] = set()
        _load_geofences(token, force=True)
    if col_stop.button("■ STOP", use_container_width=True):
        st.session_state["tracking"] = False
    if col_refresh.button("🔄 Refresh", use_container_width=True):
        _load_geofences(token, force=True)
        st.rerun()

    if st.session_state["tracking"]:
        mode_label = "Simulation + Live" if mock_mode else "Live Only"
        st.success(f"Tracking Active ({mode_label}) - Updating every 10 seconds")
        _render_live_dashboard(token, mock_mode, sound_enabled)
    else:
        st.info("Tracking stopped. Press **▶ START** to begin live monitoring.")
