import streamlit as st
import json
import pandas as pd
from config.settings import settings
from frontend.services.api_router import nexus_api

st.set_page_config(page_title="ElectroNexus OMEGA", layout="wide", initial_sidebar_state="expanded")

if "user" not in st.session_state: st.session_state.user = None
if "cart" not in st.session_state: st.session_state.cart = {}

def main():
    if not st.session_state.user:
        render_auth()
    else:
        render_app()

def render_auth():
    st.title("⚡ ELECTRO NEXUS OMEGA")
    t1, t2 = st.tabs(["Login", "Register"])
    with t1:
        u = st.text_input("Username", key="l_u")
        p = st.text_input("Password", type="password", key="l_p")
        if st.button("Connect to Nexus", type="primary"):
            res = nexus_api.call("POST", "/auth/login", {"username": u, "password": p})
            if res and res.status_code == 200:
                st.session_state.user = res.json()
                st.rerun()
            else: st.error("Auth Failure")
    with t2:
        nu = st.text_input("New Username", key="r_u")
        np = st.text_input("New Password", type="password", key="r_p")
        if st.button("Create Nexus ID"):
            res = nexus_api.call("POST", "/auth/register", {"username": nu, "password": np})
            if res and res.status_code == 200:
                st.success("Registration Successful")

def render_app():
    user = st.session_state.user
    st.sidebar.subheader(f"User: {user['username']}")
    st.sidebar.caption(f"Role: {user['role'].upper()}")
    
    if user['role'] == 'admin':
        menu = st.sidebar.radio("Console", ["📈 Dashboard", "📦 Inventory Pro", "📊 Sales Logs"])
    else:
        menu = st.sidebar.radio("Nexus", ["🛒 Shop", "💳 Checkout", "📜 My History"])

    if st.sidebar.button("System Logout", use_container_width=True):
        st.session_state.user = None
        st.rerun()

    # --- ADMIN DASHBOARD ---
    if menu == "📈 Dashboard":
        st.header("Global Enterprise Metrics")
        data = nexus_api.call("GET", "/analytics")
        if data:
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Gross Revenue", f"${data['revenue']:,.2f}")
            c2.metric("Orders Fulfilled", data['orders'])
            c3.metric("Inventory Value", f"${data['inventory_value']:,.2f}")
            c4.metric("Low Stock Alerts", data['low_stock'], delta_color="inverse")
            
            st.subheader("Inventory Status Heatmap")
            prods = nexus_api.call("GET", "/products")
            if prods:
                df = pd.DataFrame(prods)
                st.bar_chart(df.set_index('name')['stock'])

    # --- ADMIN INVENTORY ---
    elif menu == "📦 Inventory Pro":
        st.header("Product Management")
        with st.expander("➕ Register New Product Line"):
            with st.form("add_p"):
                n = st.text_input("Product Name")
                c = st.selectbox("Category", settings.CATEGORIES)
                p = st.number_input("Unit Price", min_value=0.01)
                s = st.number_input("Initial Stock", min_value=0)
                d = st.text_area("Product Description")
                if st.form_submit_button("Commit to Database"):
                    nexus_api.call("POST", "/products", {"name":n,"category":c,"price":p,"stock":s,"description":d})
                    st.rerun()

        prods = nexus_api.call("GET", "/products")
        for p in prods:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1])
                c1.write(f"**{p['name']}** | {p['category']} | Price: ${p['price']}")
                c2.write(f"Stock: {p['stock']}")
                if c3.button("Delete SKU", key=f"d_{p['id']}", type="secondary"):
                    nexus_api.call("DELETE", f"/products/{p['id']}")
                    st.rerun()
                
                with st.expander("Update Product"):
                    with st.form(f"up_{p['id']}"):
                        u_p = st.number_input("New Price", value=float(p['price']))
                        u_s = st.number_input("New Stock", value=int(p['stock']))
                        if st.form_submit_button("Sync Changes"):
                            nexus_api.call("PUT", "/products", {"id":p['id'],"name":p['name'],"category":p['category'],"price":u_p,"stock":u_s,"description":p['description']})
                            st.rerun()

    # --- USER SHOP ---
    elif menu == "🛒 Shop":
        st.header("Nexus Marketplace")
        q = st.text_input("🔍 Search Hardware...")
        cat_filter = st.multiselect("Filter by Category", settings.CATEGORIES)
        
        prods = nexus_api.call("GET", "/products")
        if prods:
            filtered = [x for x in prods if q.lower() in x['name'].lower()]
            if cat_filter:
                filtered = [x for x in filtered if x['category'] in cat_filter]
                
            cols = st.columns(3)
            for i, p in enumerate(filtered):
                with cols[i%3]:
                    with st.container(border=True):
                        st.subheader(p['name'])
                        st.caption(f"Category: {p['category']}")
                        st.write(p['description'])
                        st.title(f"${p['price']}")
                        
                        if p['stock'] <= 0:
                            st.error("Out of Stock")
                        else:
                            if st.button("Add to Cart", key=f"buy_{p['id']}", use_container_width=True):
                                st.session_state.cart[str(p['id'])] = st.session_state.cart.get(str(p['id']), 0) + 1
                                st.toast(f"{p['name']} Added!")

    # --- USER CHECKOUT ---
    elif menu == "💳 Checkout":
        st.header("Cart Finalization")
        if not st.session_state.cart:
            st.info("Your cart is empty. Go browse the Marketplace.")
        else:
            prods = nexus_api.call("GET", "/products")
            total = 0
            for pid, qty in st.session_state.cart.items():
                p = next(x for x in prods if x['id'] == int(pid))
                st.write(f"**{p['name']}** (x{qty}) — ${p['price'] * qty:,.2f}")
                total += p['price'] * qty
            
            st.divider()
            st.subheader(f"Grand Total: ${total:,.2f}")
            if st.button("Authorize Transaction", type="primary", use_container_width=True):
                nexus_api.call("POST", "/orders", {
                    "username": user['username'],
                    "total_amount": total,
                    "items_json": json.dumps(st.session_state.cart)
                })
                st.session_state.cart = {}
                st.balloons()
                st.success("Purchase Authorized. Hardware being provisioned.")

if __name__ == "__main__": main()