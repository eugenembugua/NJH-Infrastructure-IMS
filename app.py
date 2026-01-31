import streamlit as st
import pandas as pd
import json
import os
from data import InventoryManager

#SECURITY:
def load_secrets():
    if os.path.exists("secret.json"):
        with open("secret.json", "r") as f:
            return json.load(f)
    return {}

def check_password():
    if "authenticated" not in st.session_state:
        st.session_state["authenticated"] = False
        st.session_state["role"] = None
        st.session_state["user"] = None

    if not st.session_state["authenticated"]:
        #Applying CSS
        st.markdown("""
            <style>
            /* Create the rectangular login box */
            .login-box {
                background-color: #f9f9f9;
                padding: 40px;
                border-radius: 10px;
                border: 1px solid #e0e0e0;
                box-shadow: 0 4px 10px rgba(0,0,0,0.05);
                margin: auto;
                width: 400px; /* Fixed width for the rectangle */
            }
            /* Style for the flag and title inside the rectangle */
            .login-header {
                text-align: center;
                margin-bottom: 20px;
            }
            </style>
        """, unsafe_allow_html=True)

        #Use columns to force the rectangle into the center of the screen
        _, col_mid, _ = st.columns([1, 2, 1])

        with col_mid:
            with st.container():
                st.markdown("<div class='login-header'><h1>🇰🇪</h1><h3>HardWare Infrastructure Login</h3></div>", unsafe_allow_html=True)
                
                users = load_secrets()
                user_input = st.text_input("Username", placeholder="e.g. admin_user")
                pwd_input = st.text_input("Password", type="password", placeholder="••••••••")
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                if st.button("Unlock Infrastructure"):
                    if user_input in users and users[user_input]["password"] == pwd_input:
                        st.session_state["authenticated"] = True
                        st.session_state["role"] = users[user_input]["role"]
                        st.session_state["user"] = user_input
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Access Denied.")
        
        return False
    return True

def main():
    if not check_password():
        st.stop()

    #UI ENHANCEMENTS
    st.markdown("""
        <style>
        .stButton>button {
            width: 100%;
            border-radius: 20px;
            border: 1px solid #007BFF;
            transition: all 0.3s;
        }
        .stButton>button:hover {
            background-color: #007BFF;
            color: white;
            border: 1px solid #0056b3;
        }
        [data-testid="stMetricValue"] {
            font-size: 32px;
            color: #007BFF;
        }
        section[data-testid="stSidebar"] {
            background-color: #f8f9fa;
            border-right: 1px solid #e0e0e0;
        }
        .stTabs [data-baseweb="tab-list"] {
            gap: 10px;
        }
        .stTabs [data-baseweb="tab"] {
            height: 50px;
            white-space: pre-wrap;
            background-color: #f0f2f6;
            border-radius: 10px 10px 0px 0px;
            padding: 10px;
        }
        </style>
    """, unsafe_allow_html=True)

    manager = InventoryManager("inventory.csv")
    manager.load_inventory()

    #Sidebar Navigation
    st.sidebar.title("🇰🇪 Hardware Dashboard")
    st.sidebar.markdown(f"**User:** {st.session_state['user']}")
    st.sidebar.markdown(f"**Role:** `{st.session_state['role']}`")
    
    if st.sidebar.button("Log Out"):
        st.session_state["authenticated"] = False
        st.rerun()

    st.title("Hardware Admin")

    #Tabs
    if st.session_state["role"] == "Admin":
        tabs = st.tabs(["📥 Add Item", "📦 Registry", "🔍 Search", "📈 Insights", "📜 Audit Log"])
    else:
        tabs = st.tabs(["📦 Registry", "🔍 Search", "📈 Insights"])
        st.sidebar.warning("Limited: View-Only Mode")

    #TAB 1: (Admin Only) 
    if st.session_state["role"] == "Admin":
        with tabs[0]:
            st.subheader("Register New Hardware Arrival")
            with st.form("add_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                name = col1.text_input("Component Name")
                loc = col1.text_input("Storage Location (e.g., Shelf-A1)")
                qty = col2.number_input("Quantity", min_value=0)
                price = col2.number_input("Unit Price (KES)", min_value=0.0)
                lead = col2.slider("Lead Time (Days)", 1, 60, 7)
                
                if st.form_submit_button("Sync with Inventory"):
                    if name and loc:
                        manager.add_item(name, qty, price, loc, lead, st.session_state["user"])
                        st.success(f"Successfully tracked {name}")
                        st.rerun()

    #Dynamic Tab Assignment
    reg_idx, search_idx, insight_idx, audit_idx = (1, 2, 3, 4) if st.session_state["role"] == "Admin" else (0, 1, 2, None)

    #TAB 2: REGISTRY
    with tabs[reg_idx]:
        st.subheader("Active Hardware Registry")
        if manager.inventory:
            df = pd.DataFrame([vars(i) for i in manager.inventory])
            df_display = df.copy()
            df_display['price'] = df_display['price'].apply(lambda x: f"KES {x:,.2f}")
            st.dataframe(df_display[['item_id', 'name', 'quantity', 'price', 'location', 'sku']], use_container_width=True)
            
            if st.session_state["role"] == "Admin":
                with st.expander("🗑️ Delete Item"):
                    del_id = st.number_input("ID to Remove", min_value=1)
                    if st.button("Confirm Deletion"):
                        manager.delete_item(del_id, st.session_state["user"])
                        st.rerun()

    #TAB 3: SEARCH
    with tabs[search_idx]:
        st.subheader("Product Search")
        query = st.text_input("Search by Component Name")
        if query:
            filtered = [i for i in manager.inventory if query.lower() in i.name.lower()]
            if filtered:
                st.table([{"ID": i.item_id, "Name": i.name, "Qty": i.quantity, "Location": i.location} for i in filtered])
            else:
                st.info("No matching items found.")

    #TAB 4: INSIGHTS
    with tabs[insight_idx]:
        st.subheader("Financial Forecasting")
        if manager.inventory:
            df_ins = pd.DataFrame([vars(i) for i in manager.inventory])
            
            m1, m2, m3 = st.columns(3)
            m1.metric("Asset Value", f"KES {df_ins['valuation'].sum():,.2f}")
            m2.metric("Critical Stocks", len(df_ins[df_ins['quantity'] == 0]), delta="Out of stock", delta_color="inverse")
            m3.metric("Storage Units", len(df_ins['location'].unique()))

            st.write("### Valuation by Location")
            st.bar_chart(df_ins.groupby("location")["valuation"].sum())
            
            #Procurement Warning
            long_lead = df_ins[df_ins['lead_time'] > 7]
            if not long_lead.empty:
                st.warning(f"⚠️ **{len(long_lead)} items** have lead times > 7 days. Check Audit Log for order history.")

    #TAB 5: AUDIT (Admin Only)
        with tabs[audit_idx]:
            st.subheader("Recent System Activity")
            if os.path.exists("audit.log"):
                with open("audit.log", "r") as f:
                    logs = f.readlines()
                st.text_area("Audit History", "".join(reversed(logs[-50:])), height=400)
            else:
                st.info("No activity recorded yet.")

if __name__ == "__main__":
    main()