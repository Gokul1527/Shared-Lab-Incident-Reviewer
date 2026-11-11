import streamlit as st
import pandas as pd
from datetime import time
import time as time_module

# -----------------------------------------------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="ENG-02 | Shared Lab Incident Reviewer",
    page_icon="🛡️",
    layout="wide"
)

# Custom Styling
st.markdown("""
    <style>
    .main-header { font-size: 28px; font-weight: bold; color: #1E88E5; }
    .sub-text { font-size: 14px; color: #666; }
    .alert-card { padding: 10px; border-radius: 5px; background-color: #FFF3CD; border-left: 5px solid #FFC107; margin-bottom: 10px; }
    </style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-header">🛡️ ENG-02: Shared Lab Incident Reviewer</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="sub-text">Explainable Access Control & Anomaly Monitor for Shared Campus Computing Labs</div>',
    unsafe_allow_html=True
)
st.divider()

# -----------------------------------------------------------------------------
# SAMPLE SYNTHETIC DATA GENERATOR
# -----------------------------------------------------------------------------
@st.cache_data
def get_sample_csv():
    data = [
        # Normal Activity
        {
            "event_id": "EV101",
            "timestamp": "2026-10-03 09:15:00",
            "account": "student_01",
            "computer": "PC-LAB-01",
            "event": "success",
            "department_case": "CS_Dept"
        },
        {
            "event_id": "EV102",
            "timestamp": "2026-10-03 09:20:00",
            "account": "student_02",
            "computer": "PC-LAB-02",
            "event": "failed",
            "department_case": "EE_Dept"
        },
        {
            "event_id": "EV103",
            "timestamp": "2026-10-03 09:21:00",
            "account": "student_02",
            "computer": "PC-LAB-02",
            "event": "success",
            "department_case": "EE_Dept"
        },

        # Repeated failed attempts followed by success
        {
            "event_id": "EV201",
            "timestamp": "2026-10-03 14:00:00",
            "account": "student_09",
            "computer": "PC-LAB-05",
            "event": "failed",
            "department_case": "ME_Dept"
        },
        {
            "event_id": "EV202",
            "timestamp": "2026-10-03 14:01:00",
            "account": "student_09",
            "computer": "PC-LAB-05",
            "event": "failed",
            "department_case": "ME_Dept"
        },
        {
            "event_id": "EV203",
            "timestamp": "2026-10-03 14:02:00",
            "account": "student_09",
            "computer": "PC-LAB-05",
            "event": "failed",
            "department_case": "ME_Dept"
        },
        {
            "event_id": "EV204",
            "timestamp": "2026-10-03 14:03:15",
            "account": "student_09",
            "computer": "PC-LAB-05",
            "event": "success",
            "department_case": "ME_Dept"
        },

        # Out-of-hours access
        {
            "event_id": "EV301",
            "timestamp": "2026-10-03 22:45:00",
            "account": "student_15",
            "computer": "PC-LAB-09",
            "event": "success",
            "department_case": "CAD_Dept"
        },
        {
            "event_id": "EV302",
            "timestamp": "2026-10-03 04:10:00",
            "account": "student_22",
            "computer": "PC-LAB-03",
            "event": "success",
            "department_case": "CS_Dept"
        }
    ]

    return pd.DataFrame(data).to_csv(index=False).encode("utf-8")


# -----------------------------------------------------------------------------
# SIDEBAR CONFIGURATION
# -----------------------------------------------------------------------------
st.sidebar.header("⚙️ Lab Schedule Configuration")
lab_open = st.sidebar.time_input("Lab Opening Hour", time(8, 0))
lab_close = st.sidebar.time_input("Lab Closing Hour", time(20, 0))
failed_threshold = st.sidebar.slider(
    "Failed Attempts Threshold",
    min_value=2,
    max_value=5,
    value=3
)

st.sidebar.divider()
st.sidebar.download_button(
    label="📥 Download Synthetic Test CSV",
    data=get_sample_csv(),
    file_name="synthetic_lab_logs.csv",
    mime="text/csv"
)

# -----------------------------------------------------------------------------
# DETECTOR ENGINE LOGIC
# -----------------------------------------------------------------------------
def run_incident_detection(df):
    df = df.copy()
    df["timestamp_dt"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp_dt")

    incidents = []

    # Rule B: Successful logins outside scheduled lab hours
    for _, row in df.iterrows():
        if row["event"] == "success":
            event_time = row["timestamp_dt"].time()

            if event_time < lab_open or event_time > lab_close:
                incidents.append({
                    "event_id": row["event_id"],
                    "timestamp": row["timestamp"],
                    "account": row["account"],
                    "computer": row["computer"],
                    "department": row["department_case"],
                    "rule_triggered": "After-Hours Access",
                    "time_span": "Single Out-of-Hours Event",
                    "evidence": (
                        f"Successful login occurred at "
                        f"{event_time.strftime('%H:%M:%S')}. Operating hours: "
                        f"{lab_open.strftime('%H:%M')}–{lab_close.strftime('%H:%M')}."
                    ),
                    "suggested_action": (
                        "Contact student supervisor to confirm valid "
                        "after-hours lab access permission."
                    )
                })

    # Rule A: Repeated failed attempts followed by success
    grouped = df.groupby(["account", "computer"], sort=False)

    for (account, computer), group in grouped:
        group = group.sort_values("timestamp_dt")
        rows = group.to_dict("records")

        for i in range(len(rows)):
            if rows[i]["event"] != "success":
                continue

            failed_events = []

            # Check up to the previous 10 records for failures in the last 15 minutes
            for j in range(max(0, i - 10), i):
                time_diff = (
                    rows[i]["timestamp_dt"] - rows[j]["timestamp_dt"]
                ).total_seconds() / 60.0

                if (
                    rows[j]["event"] == "failed"
                    and 0 <= time_diff <= 15
                ):
                    failed_events.append(rows[j])

            if len(failed_events) >= failed_threshold:
                earliest_fail = failed_events[0]["timestamp_dt"]
                success_time = rows[i]["timestamp_dt"]
                duration = int(
                    (success_time - earliest_fail).total_seconds() / 60
                )

                incidents.append({
                    "event_id": rows[i]["event_id"],
                    "timestamp": rows[i]["timestamp"],
                    "account": account,
                    "computer": computer,
                    "department": rows[i]["department_case"],
                    "rule_triggered": "Brute-Force Pattern Detected",
                    "time_span": f"{duration} minute window",
                    "evidence": (
                        f"{len(failed_events)} failed login attempt(s) "
                        "followed by a successful login."
                    ),
                    "suggested_action": (
                        "Flag account for temporary credential review; "
                        "verify user identity."
                    )
                })

    return pd.DataFrame(incidents)


# -----------------------------------------------------------------------------
# MAIN INTERFACE
# -----------------------------------------------------------------------------
uploaded_file = st.file_uploader(
    "📂 Upload Lab Event Log CSV",
    type=["csv"]
)

if uploaded_file is not None:
    try:
        logs_df = pd.read_csv(uploaded_file)

        required_columns = {
            "event_id", "timestamp", "account",
            "computer", "event", "department_case"
        }
        missing_columns = required_columns - set(logs_df.columns)

        if missing_columns:
            st.error(
                "The CSV file is missing these required columns: "
                + ", ".join(sorted(missing_columns))
            )
        elif logs_df.empty:
            st.warning("The uploaded CSV file contains no event records.")
        else:
            # Layout tabs
            tab1, tab2, tab3 = st.tabs([
                "📊 Incident Review Dashboard",
                "📁 Full Event Logs Stream",
                "🎬 Live Replay Demo"
            ])

            # Tab 1: Incident dashboard
            with tab1:
                st.subheader("🚩 Detected Security Incidents")
                alerts_df = run_incident_detection(logs_df)

                m1, m2, m3 = st.columns(3)
                m1.metric("Total Events Analyzed", len(logs_df))
                m2.metric("Flagged Incidents", len(alerts_df))
                failed_count = int((logs_df["event"] == "failed").sum())
                m3.metric("Failed Login Events", failed_count)

                st.divider()

                if not alerts_df.empty:
                    display_columns = [
                        "event_id", "timestamp", "account", "computer",
                        "department", "rule_triggered", "time_span"
                    ]
                    st.dataframe(
                        alerts_df[display_columns],
                        use_container_width=True
                    )

                    st.subheader("🔎 Human Verification & Evidence Examiner")
                    selected_id = st.selectbox(
                        "Select Incident Event ID to Inspect:",
                        alerts_df["event_id"].unique()
                    )
                    selected_incident = alerts_df[
                        alerts_df["event_id"] == selected_id
                    ].iloc[0]

                    col_a, col_b = st.columns(2)

                    with col_a:
                        st.info(
                            f"**Triggered Rule:** "
                            f"{selected_incident['rule_triggered']}"
                        )
                        st.write(
                            f"**Account ID:** `{selected_incident['account']}`"
                        )
                        st.write(
                            f"**Terminal:** `{selected_incident['computer']}` "
                            f"({selected_incident['department']})"
                        )
                        st.write(
                            f"**Time Window:** {selected_incident['time_span']}"
                        )

                    with col_b:
                        st.warning(
                            f"**Event Evidence:**\n"
                            f"{selected_incident['evidence']}"
                        )
                        st.success(
                            f"**Suggested Human Step:**\n"
                            f"{selected_incident['suggested_action']}"
                        )

                    st.markdown("---")
                    c1, c2 = st.columns([2, 1])

                    with c1:
                        review_notes = st.text_input(
                            "Operator Notes / Verification Reason:",
                            placeholder=(
                                "e.g., Verified with lab supervisor "
                                "via phone call."
                            )
                        )

                    with c2:
                        st.write("")
                        st.write("")
                        if st.button("✅ Clear Mistake Warning / Authorize"):
                            if review_notes.strip():
                                st.success(
                                    f"Incident {selected_id} marked as "
                                    "RESOLVED/AUTHORIZED. Warning cleared."
                                )
                            else:
                                st.warning(
                                    "Please enter an operator note before "
                                    "authorizing this incident."
                                )
                else:
                    st.success(
                        "✅ No access policy violations detected "
                        "in the provided dataset."
                    )

            # Tab 2: Full event stream
            with tab2:
                st.subheader("All Parsed Logs")
                st.dataframe(logs_df, use_container_width=True)

            # Tab 3: Replay demo
            with tab3:
                st.subheader("🎬 Simulated Log Stream Replay")
                st.write(
                    "Click below to replay the uploaded login records "
                    "one by one."
                )

                if st.button("▶️ Start Replay Simulation"):
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    replay_area = st.empty()

                    sorted_logs = logs_df.sort_values("timestamp")
                    total = len(sorted_logs)

                    for index, row in sorted_logs.reset_index(
                        drop=True
                    ).iterrows():
                        percent = int(((index + 1) / total) * 100)
                        progress_bar.progress(percent)
                        status_text.text(
                            f"Processing Log {index + 1}/{total} | "
                            f"Timestamp: {row['timestamp']}"
                        )

                        if row["event"] == "failed":
                            replay_area.warning(
                                f"⚠️ `{row['timestamp']}` - Login Failed "
                                f"on `{row['computer']}` by user "
                                f"`{row['account']}`"
                            )
                        else:
                            replay_area.info(
                                f"ℹ️ `{row['timestamp']}` - Successful Login "
                                f"on `{row['computer']}` by user "
                                f"`{row['account']}`"
                            )

                        time_module.sleep(0.8)

                    st.success("🎉 Replay Simulation Complete!")

    except Exception as error:
        st.error(f"Could not process this CSV file: {error}")
