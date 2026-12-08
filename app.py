import streamlit as st
import pandas as pd
import plotly.express as px
import os
import psutil
from prediction import predict_attack
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Intelligent IDS - SOC",
    page_icon="🛡️",
    layout="wide"
)
# Compact SOC Dashboard Layout
st.markdown("""
<style>
.block-container {
    padding-top: 1rem;
    padding-bottom: 0.5rem;
    padding-left: 1.5rem;
    padding-right: 1.5rem;
}

div[data-testid="stVerticalBlock"] {
    gap: 0.5rem;
}

div[data-testid="element-container"] {
    margin-bottom: 0.2rem;
}

h1, h2, h3 {
    margin-top: 0.3rem !important;
    margin-bottom: 0.3rem !important;
}

hr {
    margin-top: 0.4rem;
    margin-bottom: 0.4rem;
}
</style>
""", unsafe_allow_html=True)
# SOC Dashboard Auto Refresh
st_autorefresh(
    interval=30000,
    key="soc_dashboard_refresh"
)

# Session State
if "results" not in st.session_state:
    st.session_state.results = None

if "history" not in st.session_state:
    if os.path.exists("detection_history.csv"):
        st.session_state.history = pd.read_csv(
            "detection_history.csv"
        ).to_dict("records")
    else:
        st.session_state.history = []

# Dark SOC Theme
st.markdown("""
<style>
.stApp {
    background-color: #111827;
    color: white;
}
[data-testid="stSidebar"] {[data-testid="stMetric"] {
    background-color: #263449 !important;
    padding: 22px !important;
    border-radius: 14px !important;
    border: 1px solid #38bdf8 !important;
    min-height: 120px;
}

[data-testid="stMetricLabel"] {
    color: #ffffff !important;
    font-size: 17px !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: #38bdf8 !important;
    font-size: 35px !important;
    font-weight: bold !important;
}
    background-color: #1e293b;
}
[data-testid="stMetric"] {
    background: #263449;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #475569;
}
h1, h2, h3 {
    color: #38bdf8 !important;
}
.stButton > button {
    background-color: #f97316;
    color: white;
    border-radius: 8px;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("# 🛡️ INTELLIGENT IDS")
st.caption("SECURITY OPERATIONS CENTER | CNN-LSTM + NEXT CONCEPT MODEL")
st.divider()

# Current Results
results = st.session_state.results or []

total = len(results)
known = sum(x["status"] == "Known Attack Detected" for x in results)
normal = sum(x["status"] == "Normal Traffic" for x in results)
unknown = sum(x["status"] == "Unknown / Suspicious" for x in results)
blocked = sum("Blocked (Simulated)" in x["action"] for x in results)

# Top Metrics
st.subheader("🔍 Security Monitoring")


c1, c2, c3, c4 = st.columns(4)

cards = [
    ("TOTAL RECORDS", total, "#38bdf8"),
    ("KNOWN ATTACKS", known, "#ef4444"),
    ("NORMAL TRAFFIC", normal, "#22c55e"),
    ("UNKNOWN TRAFFIC", unknown, "#f59e0b")
]

for col, (label, value, color) in zip(
    [c1, c2, c3, c4], cards
):
    with col:
        st.markdown(
            f"""
            <div style="
                background:#263449;
                border:1px solid {color};
                border-radius:14px;
                padding:22px;
                min-height:120px;
                text-align:center;
            ">
                <div style="
                    color:#ffffff;
                    font-size:15px;
                    font-weight:bold;
                ">{label}</div>
                <div style="
                    color:{color};
                    font-size:38px;
                    font-weight:bold;
                    margin-top:12px;
                ">{value}</div>
            </div>
            """,
            unsafe_allow_html=True
        )


# Security Events and System Health
st.divider()
left, middle, right = st.columns([1, 1, 1])


with left:
    st.markdown(
        f"""
        <div style="
            background:#263449;
            border:2px solid #ef4444;
            border-radius:14px;
            padding:22px;
            min-height:130px;
            text-align:center;
        ">
            <div style="color:white;font-size:18px;font-weight:bold;">
                🚨 THREAT DETECTION
            </div>
            <div style="color:#ff5555;font-size:42px;font-weight:bold;margin-top:12px;">
                {known + unknown}
            </div>
            <div style="color:white;font-size:14px;">
                Detected Attacks
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

with middle:
    st.markdown(
        f"""
        <div style="
            background:#263449;
            border:2px solid #22c55e;
            border-radius:14px;
            padding:22px;
            min-height:130px;
            text-align:center;
        ">
            <div style="color:white;font-size:18px;font-weight:bold;">
                🛡️ THREAT RESPONSE
            </div>
            <div style="color:#22e68a;font-size:42px;font-weight:bold;margin-top:12px;">
                {blocked}
            </div>
            <div style="color:white;font-size:14px;">
                Blocked (Simulated)
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


with right:
    st.subheader("⚙️ System Components")
    st.write("CNN-LSTM: Integrated")
    st.write("NCM: Integrated")
    st.write("Detection: Ready")

# Compact System Monitoring
st.divider()

left_col, right_col = st.columns([2, 1])

with left_col:

    st.subheader("🖥️ System Health Monitoring")

    cpu_usage = psutil.cpu_percent(interval=1)
    memory_usage = psutil.virtual_memory().percent
    disk_usage = psutil.disk_usage('/').percent

    col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(f"""
    <div style="background:#172554;padding:12px;border-radius:12px;text-align:center;">
        <h4 style="color:#93c5fd;">CPU Usage</h4>
        <h2 style="color:white;">{cpu_usage}%</h2>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown(f"""
    <div style="background:#172554;padding:12px;border-radius:12px;text-align:center;">
        <h4 style="color:#93c5fd;">Memory Usage</h4>
        <h2 style="color:white;">{memory_usage}%</h2>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown(f"""
    <div style="background:#172554;padding:12px;border-radius:12px;text-align:center;">
        <h4 style="color:#93c5fd;">Disk Usage</h4>
        <h2 style="color:white;">{disk_usage}%</h2>
    </div>
    """, unsafe_allow_html=True)

with right_col:

    st.subheader("🛡️ IDS Model Status")

    model_path = "models/cnn_lstm_model.keras"

    if os.path.exists(model_path):
        st.success("🟢 IDS Model ACTIVE")
    else:
        st.error("🔴 IDS Model INACTIVE")

    st.markdown(
    "<h5 style='color:#93c5fd;'>🚨 Security Alert Center</h5>",
    unsafe_allow_html=True
)

    if st.session_state.history:

        alert_df = pd.DataFrame(st.session_state.history)

        attack_alerts = alert_df[
            alert_df["Status"] != "Normal Traffic"
        ]

        if not attack_alerts.empty:
            st.error(
                f"{len(attack_alerts)} Security Incident(s) Detected!"
            )
        else:
            st.success("No Active Security Alerts")

    else:
        st.info("No alerts available.")
# Attack Severity Classification
def get_severity(attack_type, status):

    attack = str(attack_type).lower()

    if status == "Normal Traffic":
        return "Low"

    elif any(x in attack for x in [
        "ddos", "dos", "bot", "infiltration"
    ]):
        return "Critical"

    elif any(x in attack for x in [
        "brute", "portscan", "web attack"
    ]):
        return "High"

    else:
        return "Medium"
# Recent Incidents
st.divider()
st.subheader("🚨 Recent Security Incidents")

if st.session_state.history:

    history_df = pd.DataFrame(st.session_state.history)

    incident_df = history_df[
        history_df["Status"] != "Normal Traffic"
    ]

    incident_df["Severity"] = incident_df.apply(
        lambda row: get_severity(
            row["Attack Type"],
            row["Status"]
        ),
        axis=1
    )

    if not incident_df.empty:

        display_df = incident_df[
            ["Time", "Attack Type", "Confidence",
             "Severity", "Status", "Action"]
        ]

        st.dataframe(
            display_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("No suspicious incidents detected.")

else:
    st.info("No security incidents available.")

# Compact Network Traffic Analysis
st.divider()

upload_col, report_col = st.columns([1, 1])

with upload_col:

    st.subheader("📁 Network Traffic Analysis")

    uploaded_file = st.file_uploader(
        "Upload Network CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:
        try:
            input_data = pd.read_csv(uploaded_file)

            st.write("Uploaded Data Preview")
            st.dataframe(
                input_data.head(3),
                use_container_width=True,
                height=120
            )

            if st.button("🚀 Detect Network Attacks"):
                with st.spinner("Analyzing network traffic..."):

                    new_results = predict_attack(input_data)
                    st.session_state.results = new_results

                    for item in new_results:
                        st.session_state.history.append({
                            "Time": str(pd.Timestamp.now()),
                            "Attack Type": item["prediction"],
                            "Confidence": item["confidence"],
                            "Status": item["status"],
                            "Action": item["action"]
                        })

                    pd.DataFrame(
                        st.session_state.history
                    ).to_csv("detection_history.csv", index=False)

                st.success("Detection Completed Successfully!")
                st.rerun()

        except Exception as e:
            st.error(f"Detection Error: {e}")

with report_col:

    st.subheader("📋 Incident Reports")

    if st.session_state.history:

        history_df = pd.DataFrame(st.session_state.history)

        st.dataframe(
            history_df.tail(5),
            use_container_width=True,
            height=220
        )

        report = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇️ Download Incident Report",
            data=report,
            file_name="IDS_Incident_Report.csv",
            mime="text/csv"
        )

    else:
        st.info("No detection history available.")
