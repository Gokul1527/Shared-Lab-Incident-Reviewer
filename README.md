# 🛡️ ENG-02: Shared Lab Incident Reviewer

### Explainable Access Control & Anomaly Monitor for Shared Campus Computing Labs

## 📌 Project Overview

The Shared Lab Incident Reviewer is a Python-based web application developed using Streamlit. It monitors login activities in shared campus computing laboratories and identifies suspicious access patterns.

The application analyzes uploaded CSV login records and detects potential security incidents using rule-based anomaly detection.

It helps lab administrators review suspicious activities, understand the evidence behind alerts, and take appropriate verification steps.

## 🎯 Objectives

- Detect repeated failed login attempts followed by successful login.
- Identify successful logins outside scheduled laboratory hours.
- Provide explainable evidence for detected incidents.
- Allow administrators to review suspicious activities.
- Simulate login events through a live replay interface.

## ✨ Features

1. **Brute-Force Pattern Detection**
   - Detects repeated failed login attempts followed by a successful login.
   - Uses a configurable failed-attempt threshold.
   - Checks previous login attempts within a 15-minute window.

2. **After-Hours Access Detection**
   - Identifies successful logins outside the configured laboratory operating hours.
   - Allows administrators to customize opening and closing hours.

3. **Incident Review Dashboard**
   - Displays total events analyzed.
   - Shows the number of flagged incidents.
   - Displays failed login events.
   - Provides incident evidence and suggested actions.

4. **Full Event Logs**
   - Displays all uploaded login records.

5. **Live Replay Simulation**
   - Replays login events one by one.
   - Displays successful and failed login activities.

6. **Synthetic Dataset**
   - Generates sample login records.
   - Allows users to download a sample CSV file for testing.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- CSV Data Processing
- Rule-Based Anomaly Detection

## 📂 Project Structure

```text
Shared-Lab-Incident-Reviewer/
│
├── app.py
├── requirements.txt
├── README.md
└── .gitignore
```

## ⚙️ Installation and Setup

### Prerequisites

- Python 3.9 or above
- Visual Studio Code
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/Shared-Lab-Incident-Reviewer.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Shared-Lab-Incident-Reviewer
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Virtual Environment

For Windows:

```bash
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will open in your browser at:

```text
http://localhost:8501
```

## 🧪 How to Use

1. Launch the Streamlit application.
2. Download the synthetic test CSV from the sidebar.
3. Upload the CSV file using the file uploader.
4. View detected incidents in the Incident Review Dashboard.
5. Select an incident to inspect its evidence and suggested action.
6. Review all login records in the Full Event Logs tab.
7. Use the Live Replay Demo to simulate login activities.

## 📊 Detection Rules

| Detection Rule | Description |
|---|---|
| Brute-Force Pattern | Repeated failed logins followed by a successful login within 15 minutes |
| After-Hours Access | Successful login outside configured laboratory hours |

## 🔮 Future Enhancements

- Integration with real-time laboratory authentication logs.
- Database integration for storing incident history.
- User authentication and administrator roles.
- Export incident reports as PDF.
- Advanced anomaly detection using machine learning.

## ⚠️ Disclaimer

This project is an educational prototype that uses synthetic login data. It is not a production-ready security monitoring system. Incident alerts should be verified by an authorized administrator before taking action.

## 👨‍💻 Project

**ENG-02 – Shared Lab Incident Reviewer**

**Domain:** Cybersecurity / Access Control / Anomaly Detection

