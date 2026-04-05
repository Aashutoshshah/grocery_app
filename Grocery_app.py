import streamlit as st
import pandas as pd
import os
from datetime import datetime

# --- CONFIGURATION ---
FILE_NAME = 'grocery_data.csv'
USERS = ["Aashutosh", "Abiral", "Nimesh", "Roshan"]

# --- DATA MANAGEMENT ---
def load_data():
    if not os.path.exists(FILE_NAME):
        df = pd.DataFrame(columns=["Date", "Remarks", "Amount", "Paid_By"])
        df.to_csv(FILE_NAME, index=False)
    return pd.read_csv(FILE_NAME)

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

# --- APP LAYOUT ---
st.set_page_config(page_title="Grocery Split App", page_icon="🛒")

st.title("🛒 Grocery Bill Splitter")

# Load data
df = load_data()

# --- SIDEBAR: ADD NEW BILL ---
st.sidebar.header("➕ Add New Bill")
with st.sidebar.form("add_bill_form"):
    date_input = st.date_input("Date", datetime.today())
    remarks = st.text_input("Remarks (e.g., Vegetables, Rice)")
    amount = st.number_input("Total Cost ($)", min_value=0.0, step=1.0)
    payer = st.selectbox("Paid By", USERS)
    
    submitted = st.form_submit_button("Save Bill")
    
    if submitted and amount > 0:
        new_data = pd.DataFrame({
            "Date": [date_input],
            "Remarks": [remarks],
            "Amount": [amount],
            "Paid_By": [payer]
        })
        df = pd.concat([df, new_data], ignore_index=True)
        save_data(df)
        st.success("Bill Saved!")
        st.rerun()

# --- MAIN DASHBOARD ---

# 1. Total Spend
total_spend = df['Amount'].sum()
st.metric(label="💰 Total Spend This Month", value=f"${total_spend:,.2f}")

# 2. Per Person Stats
st.subheader("👤 Spend by Person")
cols = st.columns(4)

# Calculate what they paid vs what they owe
share_per_person = total_spend / len(USERS) if total_spend > 0 else 0

for i, user in enumerate(USERS):
    paid = df[df['Paid_By'] == user]['Amount'].sum()
    with cols[i]:
        # Click logic simulation (Streamlit metric)
        st.metric(label=user, value=f"Paid: ${paid:,.0f}", delta=f"Owe: ${share_per_person:,.0f}")

# 3. Detailed View (Click on Name Logic)
st.subheader("📜 Transaction History")
selected_user = st.selectbox("Select Person to view details", ["All"] + USERS)

if selected_user == "All":
    st.dataframe(df.sort_values(by="Date", ascending=False), use_container_width=True)
else:
    user_df = df[df['Paid_By'] == selected_user]
    st.dataframe(user_df.sort_values(by="Date", ascending=False), use_container_width=True)

# 4. Who Owes Whom (Settlement)
st.subheader("⚖️ Settlement (Who pays whom)")

if total_spend > 0:
    balances = {}
    for user in USERS:
        paid = df[df['Paid_By'] == user]['Amount'].sum()
        # Balance = What they paid - What they should have paid (share)
        balances[user] = paid - share_per_person

    # Simple debt settlement algorithm
    debtors = {k: v for k, v in balances.items() if v < -0.01} # Negative means they owe
    creditors = {k: v for k, v in balances.items() if v > 0.01} # Positive means they are owed
    
    debtors = sorted(debtors.items(), key=lambda x: x[1])
    creditors = sorted(creditors.items(), key=lambda x: x[1], reverse=True)

    if not debtors and not creditors:
        st.info("All settled up! Everyone paid equally.")
    else:
        # Create a simplified table for display
        settlement_data = []
        
        # This is a simple logic to match debtors to creditors
        debtor_list = list(debtors)
        creditor_list = list(creditors)
        
        i = 0
        j = 0
        while i < len(debtor_list) and j < len(creditor_list):
            debtor_name, debtor_val = debtor_list[i]
            creditor_name, creditor_val = creditor_list[j]
            
            # The amount to settle is the minimum of what debtor owes or creditor is owed
            amount = min(abs(debtor_val), creditor_val)
            
            if amount > 0:
                settlement_data.append({
                    "From (Debtor)": debtor_name,
                    "To (Creditor)": creditor_name,
                    "Amount": f"${amount:,.2f}"
                })
            
            # Adjust values
            debtor_val += amount
            creditor_val -= amount
            
            debtor_list[i] = (debtor_name, debtor_val)
            creditor_list[j] = (creditor_name, creditor_val)
            
            if abs(debtor_val) < 0.01: i += 1
            if creditor_val < 0.01: j += 1
            
        if settlement_data:
            st.table(settlement_data)
        else:
            st.info("All settled up!")
else:
    st.info("No data yet. Add a bill to start.")