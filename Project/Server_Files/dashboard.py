import streamlit as st
import paho.mqtt.client as mqtt
import json
import threading
import time

st.set_page_config(page_title="Smart Traffic Dashboard", page_icon="🚦", layout="wide")

# Seuil d'alerte : au-delà, la densité est considérée comme critique.
# À ajuster selon la taille réelle de votre zone (16m x 36m ≈ 576 m² dans main.py) :
# ex. 5 véhicules dans cette zone => 5/576 ≈ 0.0087, donc 0.012 correspond à ~7 véhicules.
DENSITY_ALERT_THRESHOLD = 0.012  # véhicules / m²

# ============================================================
# STYLE — fond bleu marine, accents mauve / bleu
# ============================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(180deg, #0A1128 0%, #131A3A 100%);
    color: #E4E6F5;
}
h1 { color: #FFFFFF !important; font-weight: 800 !important; }
h1 span.accent { color: #B084F5; }
h3, .stSubheader { color: #B084F5 !important; }
p, label, .stMarkdown { color: #C9CCE8 !important; }

[data-testid="stMetric"] {
    background: linear-gradient(145deg, #16204A, #1B2554);
    border: 1px solid #3A3E7A;
    border-radius: 14px;
    padding: 18px 20px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.35);
}
[data-testid="stMetricValue"] { color: #6FA8FF !important; font-weight: 700 !important; }
[data-testid="stMetricLabel"] { color: #B084F5 !important; font-weight: 600 !important; }

.vehicle-table { width: 100%; border-collapse: collapse; margin-top: 8px; }
.vehicle-table th {
    text-align: left; color: #B084F5; font-size: 13px; text-transform: uppercase;
    letter-spacing: 1px; padding: 10px 14px; border-bottom: 2px solid #3A3E7A;
}
.vehicle-table td { padding: 10px 14px; border-bottom: 1px solid #262C5C; color: #E4E6F5; }
.vehicle-table tr:nth-child(even) { background-color: rgba(176, 132, 245, 0.06); }
.speed-badge {
    background: linear-gradient(90deg, #4F6BFF, #B084F5); color: white;
    padding: 3px 10px; border-radius: 20px; font-weight: 600; font-size: 13px;
}
.empty-msg { color: #6C72A8; font-style: italic; padding: 20px 0; }

.density-card {
    border-radius: 14px; padding: 18px 20px; box-shadow: 0 4px 14px rgba(0,0,0,0.35);
    transition: background 0.4s ease, border-color 0.4s ease;
}
.density-label { font-weight: 600; font-size: 14px; text-transform: uppercase; letter-spacing: 0.5px; }
.density-value { font-weight: 700; font-size: 2rem; margin-top: 4px; }

.alert-banner {
    border-radius: 10px; padding: 12px 18px; margin-bottom: 18px;
    font-weight: 600; font-size: 15px;
    background: rgba(255, 92, 92, 0.12);
    border: 1px solid #FF5C5C;
    color: #FFB3B3;
    animation: pulse 1.6s infinite;
}
@keyframes pulse {
    0% { box-shadow: 0 0 0 0 rgba(255,92,92,0.35); }
    70% { box-shadow: 0 0 0 10px rgba(255,92,92,0); }
    100% { box-shadow: 0 0 0 0 rgba(255,92,92,0); }
}
</style>
""", unsafe_allow_html=True)

st.markdown("<h1>🚦 Smart Traffic Edge AI — <span class='accent'>Dashboard en direct</span></h1>", unsafe_allow_html=True)

alert_banner = st.empty()

# --- Variable GLOBALE (pas st.session_state) ---
latest_data = {"vehicle_count": 0, "density_veh_m2": 0, "avg_speed_kmh": 0, "vehicles": {}}
data_lock = threading.Lock()


def on_message(client, userdata, msg):
    global latest_data
    with data_lock:
        latest_data = json.loads(msg.payload.decode())


def start_mqtt():
    client = mqtt.Client()
    client.on_message = on_message
    client.connect("localhost", 1883, 60)
    client.subscribe("trafic/carrefour1/stats")
    client.loop_forever()


if "mqtt_started" not in st.session_state:
    threading.Thread(target=start_mqtt, daemon=True).start()
    st.session_state["mqtt_started"] = True

col1, col2, col3 = st.columns(3)
count_box = col1.empty()
density_box = col2.empty()
speed_box = col3.empty()

st.markdown("<h3>Détail par véhicule</h3>", unsafe_allow_html=True)
table_box = st.empty()


def render_density_card(density, threshold):
    alert = density > threshold
    bg = "linear-gradient(145deg, #4A1620, #5C1B25)" if alert else "linear-gradient(145deg, #16204A, #1B2554)"
    border = "#FF5C5C" if alert else "#3A3E7A"
    label_color = "#FFB3B3" if alert else "#B084F5"
    value_color = "#FF8A8A" if alert else "#6FA8FF"
    icon = "⚠️ " if alert else ""
    return f"""
    <div class="density-card" style="background:{bg}; border:1px solid {border};">
        <div class="density-label" style="color:{label_color};">{icon}Densité (véh/m²)</div>
        <div class="density-value" style="color:{value_color};">{round(density, 4)}</div>
    </div>
    """


def render_vehicle_table(vehicles: dict) -> str:
    if not vehicles:
        return "<div class='empty-msg'>Aucun véhicule détecté pour l'instant...</div>"
    rows = "".join(
        f"<tr><td>#{tid}</td><td><span class='speed-badge'>{speed} km/h</span></td></tr>"
        for tid, speed in vehicles.items()
    )
    return f"<table class='vehicle-table'><tr><th>ID véhicule</th><th>Vitesse</th></tr>{rows}</table>"


while True:
    with data_lock:
        data = dict(latest_data)

    density = data.get("density_veh_m2", 0)
    is_alert = density > DENSITY_ALERT_THRESHOLD

    if is_alert:
        alert_banner.markdown(
            "<div class='alert-banner'>⚠️ Densité de trafic élevée — risque de congestion sur la voie surveillée</div>",
            unsafe_allow_html=True
        )
    else:
        alert_banner.empty()

    count_box.metric("Véhicules détectés", data.get("vehicle_count", 0))
    density_box.markdown(render_density_card(density, DENSITY_ALERT_THRESHOLD), unsafe_allow_html=True)
    speed_box.metric("Vitesse moyenne (km/h)", data.get("avg_speed_kmh", 0))
    table_box.markdown(render_vehicle_table(data.get("vehicles", {})), unsafe_allow_html=True)

    time.sleep(1)
