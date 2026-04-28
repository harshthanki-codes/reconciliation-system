# =========================
# FILE: frontend/app.py
# =========================

import streamlit as st
import requests
import pandas as pd
import json

BASE_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="Reconciliation Intelligence", layout="wide")

# ---------- API HELPERS ----------

def get(path):
    try:
        return requests.get(f"{BASE_URL}{path}").json()
    except:
        return {}

def post(path, payload=None, files=None):
    return requests.post(f"{BASE_URL}{path}", json=payload, files=files).json()

def put(path, params=None):
    return requests.put(f"{BASE_URL}{path}", params=params).json()

# ---------- HEADER ----------
st.title("Reconciliation Intelligence Dashboard")

# ---------- KPI ----------
overview = get("/analytics/overview")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Claims", overview.get("total_claims", 0))
col2.metric("Open Claims", overview.get("open_claims", 0))
col3.metric("Blocked Amount ₹", overview.get("blocked_amount", 0))
col4.metric("Recovered ₹", overview.get("recovered_amount", 0))

st.divider()

# ---------- CHARTS ----------
col1, col2 = st.columns(2)

with col1:
    st.subheader("Mismatch Breakdown")
    data = get("/analytics/mismatch-breakdown")
    if data:
        df = pd.DataFrame(data)
        st.bar_chart(df.set_index("issue_type"))

with col2:
    st.subheader("Claims Aging")
    data = get("/analytics/claims-aging")
    if data:
        df = pd.DataFrame(list(data.items()), columns=["bucket", "count"])
        st.bar_chart(df.set_index("bucket"))

st.subheader("Monthly Trends")
data = get("/analytics/trends")
if data:
    df = pd.DataFrame(data).set_index("month")
    st.line_chart(df)

st.divider()

# ---------- RECONCILIATION ----------
st.subheader("Run Reconciliation")

tab1, tab2 = st.tabs(["Manual JSON", "Upload CSV"])

with tab1:
    company_json = st.text_area("Company Data (JSON)")
    customer_json = st.text_area("Customer Data (JSON)")

    if st.button("Run Reconciliation"):
        try:
            payload = {
                "company_data": json.loads(company_json),
                "customer_data": json.loads(customer_json)
            }

            result = post("/reconcile", payload)

            impact = result.get("financial_impact", 0)

            if impact > 500:
                st.error("🚨 High Financial Risk Detected")
            elif impact > 0:
                st.warning("⚠️ Medium Risk")
            else:
                st.success("✅ No Risk")

            st.json(result)

            # AI Insights
            insights = post("/ai/insights", result)
            st.subheader("AI Insights")
            st.json(insights)

            # Export PDF
            if st.button("Download Report PDF"):
                pdf = requests.post(f"{BASE_URL}/export/pdf", json=result)
                with open("report.pdf", "wb") as f:
                    f.write(pdf.content)
                st.success("PDF Downloaded")

        except Exception as e:
            st.error(str(e))

with tab2:
    company_file = st.file_uploader("Company CSV")
    customer_file = st.file_uploader("Customer CSV")

    if st.button("Upload & Reconcile"):
        files = {
            "company_file": company_file,
            "customer_file": customer_file
        }
        result = requests.post(f"{BASE_URL}/reconcile/upload", files=files).json()
        st.json(result)

st.divider()

# ---------- CLAIMS WORKBENCH ----------
st.subheader("Claims Workbench")
claims = get("/claims")

if claims:
    df = pd.DataFrame(claims)
    st.dataframe(df)

    # Lifecycle chart
    st.subheader("Claim Lifecycle")
    status_counts = df["status"].value_counts()
    st.bar_chart(status_counts)

    st.subheader("Update Claim Status")

    claim_ids = [c["claim_id"] for c in claims]
    selected = st.selectbox("Select Claim", claim_ids)

    new_status = st.selectbox("New Status", ["under_review", "approved", "rejected", "closed"])

    if st.button("Update Status"):
        res = put("/claims/update-status", params={"claim_id": selected, "status": new_status})

        if "error" in res:
            st.error(res["error"])
        else:
            st.success("Status updated successfully")
            st.json(res)
            st.rerun()

else:
    st.info("No claims available")

st.divider()

# ---------- AUTO REFRESH ----------
if st.checkbox("Auto Refresh"):
    st.rerun()


# =========================
# BACKEND FIX (analytics.py improvement example)
# =========================

# Add this logic in your analytics service

"""
def get_overview(db):
    claims = db.query(Claim).all()

    total = len(claims)
    open_claims = len([c for c in claims if c.status != 'closed'])

    blocked = sum(c.amount for c in claims if c.status != 'closed')
    recovered = sum(c.amount for c in claims if c.status == 'closed')

    return {
        "total_claims": total,
        "open_claims": open_claims,
        "blocked_amount": blocked,
        "recovered_amount": recovered
    }
"""
