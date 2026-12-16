
import streamlit as st
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

DATA = Path("data")
DATA.mkdir(exist_ok=True)
OPPS_FILE = DATA / "opportunities.csv"
LEADS_FILE = DATA / "leads.csv"

st.set_page_config(page_title="AI Entrepreneur 1.0", page_icon="🚀", layout="wide")

def load_csv(path, columns):
    if path.exists():
        try:
            return pd.read_csv(path)
        except Exception:
            pass
    return pd.DataFrame(columns=columns)

def save_csv(df, path):
    df.to_csv(path, index=False)

st.title("🚀 AI Entrepreneur 1.0")
st.caption("Zero-budget business discovery and sales workspace — prototype")

with st.sidebar:
    st.header("Operating rules")
    st.write("💵 Starting budget: **$0**")
    st.write("🌍 Market: **Worldwide**")
    st.write("🎯 Strategy: **Choose the strongest validated opportunity**")
    st.write("🛑 No spending or customer messages are sent automatically.")
    st.info("This prototype organizes research and drafts. It does not independently browse the web, send messages, take payments, or guarantee sales.")

tabs = st.tabs(["Opportunity finder", "Customer pipeline", "Launch checklist", "How to use"])

with tabs[0]:
    st.subheader("Score a business opportunity")
    st.write("Enter evidence you have collected. The score is a prioritization aid, not a profit forecast.")
    with st.form("opportunity_form"):
        name = st.text_input("Business idea", placeholder="Example: simple websites for local tradespeople")
        customer = st.text_input("Target customer", placeholder="Example: plumbers and electricians")
        problem = st.text_area("What costly or frustrating problem does it solve?")
        demand = st.slider("Evidence of demand", 1, 5, 3, help="1 = guess; 5 = repeated evidence from real buyers")
        willingness = st.slider("Willingness to pay", 1, 5, 3)
        competition = st.slider("Ability to stand out", 1, 5, 3)
        delivery = st.slider("Can we deliver with free tools and skills?", 1, 5, 3)
        speed = st.slider("How quickly could we reach a first sale?", 1, 5, 3)
        costs = st.slider("Low ongoing cost", 1, 5, 5)
        evidence = st.text_area("Evidence / source notes", placeholder="Links, customer comments, competitor prices, dated observations...")
        submitted = st.form_submit_button("Save and score opportunity")
    if submitted:
        if not name.strip() or not customer.strip():
            st.error("Please enter both a business idea and a target customer.")
        else:
            # Weighted score out of 100
            score = round((demand*25 + willingness*20 + competition*15 + delivery*15 + speed*15 + costs*10) / 5)
            df = load_csv(OPPS_FILE, ["created_at","idea","customer","problem","demand","willingness_to_pay","differentiation","free_delivery","speed_to_sale","low_cost","score","evidence"])
            row = {
                "created_at": datetime.now().isoformat(timespec="minutes"),
                "idea": name, "customer": customer, "problem": problem,
                "demand": demand, "willingness_to_pay": willingness,
                "differentiation": competition, "free_delivery": delivery,
                "speed_to_sale": speed, "low_cost": costs,
                "score": score, "evidence": evidence
            }
            df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
            save_csv(df, OPPS_FILE)
            st.success(f"Saved. Priority score: {score}/100")
    opps = load_csv(OPPS_FILE, ["created_at","idea","customer","score","evidence"])
    if not opps.empty:
        st.markdown("### Saved opportunities")
        st.dataframe(opps.sort_values("score", ascending=False), use_container_width=True, hide_index=True)
        best = opps.sort_values("score", ascending=False).iloc[0]
        st.metric("Highest-scoring idea", str(best["idea"]), f'{best["score"]}/100')

with tabs[1]:
    st.subheader("Customer pipeline")
    st.write("Record prospects you find through public business directories, referrals, or inbound enquiries. Respect platform rules and privacy laws.")
    with st.form("lead_form"):
        business = st.text_input("Business / prospect name")
        contact = st.text_input("Public business contact or website")
        need = st.text_input("Likely need")
        offer = st.text_input("Offer to make")
        status = st.selectbox("Status", ["To research", "Qualified", "Draft ready", "Contacted manually", "Replied", "Won", "Lost"])
        notes = st.text_area("Notes")
        lead_submit = st.form_submit_button("Add prospect")
    if lead_submit:
        if not business.strip():
            st.error("Enter a business or prospect name.")
        else:
            leads = load_csv(LEADS_FILE, ["created_at","business","contact","need","offer","status","notes"])
            leads = pd.concat([leads, pd.DataFrame([{
                "created_at": datetime.now().isoformat(timespec="minutes"),
                "business": business, "contact": contact, "need": need,
                "offer": offer, "status": status, "notes": notes
            }])], ignore_index=True)
            save_csv(leads, LEADS_FILE)
            st.success("Prospect saved.")
    leads = load_csv(LEADS_FILE, ["created_at","business","contact","need","offer","status","notes"])
    if not leads.empty:
        st.dataframe(leads, use_container_width=True, hide_index=True)
        st.download_button("Download customer pipeline CSV", leads.to_csv(index=False), "leads.csv", "text/csv")

with tabs[2]:
    st.subheader("First-customer launch checklist")
    tasks = [
        "Choose one opportunity with evidence of demand (not just a high score).",
        "Interview or message 5–10 relevant potential customers manually.",
        "Confirm the problem, urgency, and realistic willingness to pay.",
        "Create one clear offer with scope, price, delivery time, and revisions.",
        "Prepare a sample or demonstration before selling.",
        "Get customer approval before accepting commitments you cannot fulfil.",
        "Use a payment provider available in your country; check fees and eligibility.",
        "Deliver the work, request feedback, and record actual costs and profit."
    ]
    for t in tasks:
        st.checkbox(t, key="task_" + str(tasks.index(t)))
    st.warning("Do not pay for ads, subscriptions, domains, or tools until revenue and a clear budget justify it.")

with tabs[3]:
    st.subheader("How to run this prototype")
    st.markdown("""
**On Windows**
1. Install Python 3.10 or newer from the official Python website.
2. Extract the ZIP folder.
3. Open Command Prompt in the extracted folder.
4. Run: `python -m pip install -r requirements.txt`
5. Run: `python -m streamlit run app.py`
6. Open the local address shown in the terminal (usually `http://localhost:8501`).

**Use it from your phone on the same Wi-Fi**
Run: `python -m streamlit run app.py --server.address 0.0.0.0`
Then open `http://YOUR-COMPUTER-LAN-IP:8501` on your phone. Keep the computer running. Do not expose this prototype directly to the public internet.

**What is and isn't automated**
- Included: opportunity scoring, saved research notes, prospect tracking, and a launch checklist.
- Not included yet: autonomous live web research, bulk outreach, negotiation, payment collection, or fulfilment.
- Next build step: connect a compliant search/research source and add an AI analysis layer. Free services have usage limits and may require accounts or API keys.
""")

st.divider()
st.caption("Prototype only. Validate demand before investing time or money. Scores are not financial guarantees.")
