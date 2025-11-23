import streamlit as st
import requests

# --- Configuration ---
API_URL = "http://127.0.0.1:8001"

# --- Helper Functions ---
def login(username, pin):
    response = requests.post(f"{API_URL}/token", data={"username": username, "password": pin})
    if response.status_code == 200:
        return response.json()["access_token"]
    return None

def get_balance(token):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{API_URL}/users/me", headers=headers)
    if response.status_code == 200:
        return response.json()["bank_balance"]
    return None

def deposit(token, amount):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{API_URL}/deposit", headers=headers, json={"amount": amount})
    return response

def bank_transfer(token, receiver, amount):
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.post(f"{API_URL}/bank-transfer", headers=headers, json={"receiver_name": receiver, "amount": amount})
    return response

# --- UI ---
st.set_page_config(layout="wide")

def load_css(file_name):
    with open(file_name) as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("static/style.css")

st.title("International Bank")

if 'token' not in st.session_state:
    st.session_state.token = None
    st.session_state.username = None

if st.session_state.token is None:
    st.header("Login")
    username = st.text_input("Username")
    pin = st.text_input("PIN", type="password")
    if st.button("Login"):
        token = login(username, pin)
        if token:
            st.session_state.token = token
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Invalid username or PIN")
else:
    st.sidebar.header(f"Welcome, {st.session_state.username}")
    balance = get_balance(st.session_state.token)
    if balance is not None:
        st.sidebar.metric("Your Balance", f"${balance:,.2f}")
    else:
        st.sidebar.error("Could not fetch balance.")

    st.sidebar.button("Logout", on_click=lambda: st.session_state.clear())
    
    st.header("Dashboard")
    
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Deposit")
        deposit_amount = st.number_input("Amount to deposit", min_value=0.0, step=10.0, format="%.2f")
        if st.button("Deposit"):
            if deposit_amount > 0:
                response = deposit(st.session_state.token, deposit_amount)
                if response.status_code == 200:
                    st.success(f"Successfully deposited ${deposit_amount:,.2f}")
                    st.rerun()
                else:
                    st.error(f"Deposit failed: {response.json().get('detail')}")
            else:
                st.warning("Please enter a valid amount.")

    with col2:
        st.subheader("Bank Transfer")
        receiver = st.text_input("Receiver's username")
        transfer_amount = st.number_input("Amount to transfer", min_value=0.0, step=10.0, format="%.2f")
        if st.button("Transfer"):
            if receiver and transfer_amount > 0:
                response = bank_transfer(st.session_state.token, receiver, transfer_amount)
                if response.status_code == 200:
                    st.success(f"Successfully transferred ${transfer_amount:,.2f} to {receiver}")
                    st.rerun()
                else:
                    st.error(f"Transfer failed: {response.json().get('detail')}")
            else:
                st.warning("Please fill in all fields.")
