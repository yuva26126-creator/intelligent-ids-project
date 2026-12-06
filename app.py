
import streamlit as st
import pandas as pd
import plotly.express as px
import os
from prediction import predict_attack

st.set_page_config(
    page_title="Intelligent IDS",
    page_icon="🛡️",
    layout="wide"
)
st.title("🛡️ Intelligent Intrusion Detection System")

st.subheader("📊 CNN-LSTM Model Performance")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Accuracy", "99.73%")
col2.metric("Precision", "99.73%")
col3.metric("Recall", "99.73%")
col4.metric("F1 Score", "99.73%")

performance_data = pd.DataFrame({
    "Metric": ["Accuracy", "Precision", "Recall", "F1 Score"],
    "Score": [99.73, 99.73, 99.73, 99.73]
})

fig = px.bar(
    performance_data,
    x="Metric",
    y="Score",
    text="Score",
    title="CNN-LSTM Model Performance",
    range_y=[0, 100]
)

st.plotly_chart(fig, use_container_width=True)


HISTORY_FILE = "detection_history.csv"

def save_history(history):
    if history:
        df = pd.DataFrame(history)
        df.to_csv(HISTORY_FILE, index=False)

def load_history():
    if os.path.exists(HISTORY_FILE):
        return pd.read_csv(HISTORY_FILE).to_dict("records")
    return []
# Session state
if "results" not in st.session_state:
    st.session_state.results = None

if "history" not in st.session_state:
    st.session_state.history = load_history()

# Title
st.title("🛡️ Intelligent Deep Learning-Based Intrusion Detection System")
st.caption("Network Attack Detection Using CNN-LSTM and Next Concept Model")

# Sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["Dashboard", "Attack Detection", "About Project"]
)

# Dashboard
if page == "Dashboard":

    st.header("Network Security Dashboard")

    log_file = "network_logs.csv"

    if os.path.exists(log_file):
        logs = pd.read_csv(log_file)

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Captured Network Records", len(logs))

        with col2:
            st.metric("Network Log Status", "Available")

        st.subheader("Recent Network Logs")
        st.dataframe(logs.tail(10), use_container_width=True)

    else:
        st.warning("Network logs are not available.")

    if st.session_state.results is not None:

        results_df = pd.DataFrame(st.session_state.results)

        st.divider()
        st.subheader("Detection Summary")

        known = sum(
            1 for x in st.session_state.results
            if x["status"] == "Known Attack Detected"
        )

        normal = sum(
            1 for x in st.session_state.results
            if x["status"] == "Normal Traffic"
        )

        unknown = sum(
            1 for x in st.session_state.results
            if x["status"] == "Unknown / Suspicious"
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Known Attacks", known)
        c2.metric("Normal Traffic", normal)
        c3.metric("Unknown Traffic", unknown)

        chart_data = pd.DataFrame({
            "Traffic Type": ["Known Attacks", "Normal Traffic", "Unknown"],
            "Count": [known, normal, unknown]
        })

        st.subheader("Normal vs Attack Traffic")
        fig = px.bar(
            chart_data,
            x="Traffic Type",
            y="Count",
            color="Traffic Type",
            title="Traffic Detection Results"
        )
        st.plotly_chart(fig, use_container_width=True)

        if known > 0 or unknown > 0:
            st.error("🚨 Security Alert: Suspicious network activity detected!")
        else:
            st.success("✅ No suspicious network activity detected.")

        if "prediction" in results_df.columns:
            attack_counts = results_df[
                results_df["prediction"].str.upper() != "BENIGN"
            ]["prediction"].value_counts()

            if not attack_counts.empty:
                st.subheader("Attack Type Distribution")
                fig2 = px.pie(
                    values=attack_counts.values,
                    names=attack_counts.index,
                    title="Detected Attack Types"
                )
                st.plotly_chart(fig2, use_container_width=True)

        if "confidence" in results_df.columns:
            st.subheader("Prediction Confidence")
            fig3 = px.bar(
                results_df.reset_index(),
                x="index",
                y="confidence",
                title="Prediction Confidence (%)"
            )
            st.plotly_chart(fig3, use_container_width=True)

    else:
        st.info("Upload a CSV file in Attack Detection page to view results.")

# Attack Detection
elif page == "Attack Detection":

    st.header("Network Attack Detection")

    uploaded_file = st.file_uploader(
        "Upload Network CSV File",
        type=["csv"]
    )

    if uploaded_file is not None:

        try:
            input_data = pd.read_csv(uploaded_file)

            st.success("CSV file uploaded successfully!")
            st.write("Uploaded Data Preview")
            st.dataframe(input_data.head(), use_container_width=True)

            if st.button("Detect Network Attacks"):

                with st.spinner("Analyzing network traffic..."):

                    results = predict_attack(input_data)

                    st.session_state.results = results

                    for item in results:
                        st.session_state.history.append({
                            "Time": str(pd.Timestamp.now()),
                            "Attack Type": item["prediction"],
                            "Confidence": item["confidence"],
                            "Status": item["status"],
                            "Action": item["action"]
                        })
                    save_history(st.session_state.history)

                st.success("Detection Completed Successfully!")

                results_df = pd.DataFrame(results)

                st.subheader("Detection Results")
                st.dataframe(results_df, use_container_width=True)

                known = sum(
                    1 for x in results
                    if x["status"] == "Known Attack Detected"
                )

                normal = sum(
                    1 for x in results
                    if x["status"] == "Normal Traffic"
                )

                unknown = sum(
                    1 for x in results
                    if x["status"] == "Unknown / Suspicious"
                )

                c1, c2, c3 = st.columns(3)

                c1.metric("Known Attacks", known)
                c2.metric("Normal Traffic", normal)
                c3.metric("Unknown Traffic", unknown)

                if known > 0 or unknown > 0:
                    st.error(
                        "🚨 Security Alert: Suspicious network activity detected!"
                    )
                else:
                    st.success("✅ Normal traffic detected.")

        except Exception as e:
            st.error(f"Prediction Error: {e}")

    st.divider()
    st.subheader("Detection History")

    if st.session_state.history:

        history_df = pd.DataFrame(st.session_state.history)

        st.dataframe(history_df, use_container_width=True)

        csv = history_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Detection Report",
            data=csv,
            file_name="IDS_Detection_Report.csv",
            mime="text/csv"
        )

    else:
        st.info("No detection history available.")

# About Project
elif page == "About Project":

    st.header("About the Project")

    st.write("""
    This project develops an intelligent Intrusion Detection System
    using deep learning techniques to identify network attacks.

    **Dataset:** CIC-IDS2017

    **Deep Learning Model:** CNN-LSTM

    **Additional Component:** Next Concept Model prototype

    **Main Features:**
    - Network traffic analysis
    - Known attack detection
    - Suspicious or unknown pattern flagging
    - Prediction confidence
    - Security alerts
    - Detection history and report download
    """)

    st.info(
        "The current unknown-pattern detection is a confidence-based prototype. "
        "Alerts indicate suspicious traffic for further investigation; "
        "the system does not automatically block network traffic."
    )


        


