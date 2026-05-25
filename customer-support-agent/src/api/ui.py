"""Streamlit chat UI for the support agent."""
import os

import requests
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="ShopCo Support", layout="centered")
st.title("💬 ShopCo Customer Support")
st.caption("AI assistant for orders, refunds, and account questions")

# Customer login
if "email" not in st.session_state:
    with st.form("login"):
        email = st.text_input("Your email", value="customer1@example.com")
        if st.form_submit_button("Start chat"):
            st.session_state.email = email
            st.session_state.messages = []
            st.rerun()
else:
    st.sidebar.success(f"Logged in: {st.session_state.email}")
    if st.sidebar.button("Sign out"):
        del st.session_state.email
        del st.session_state.messages
        st.rerun()
    
    # Display history
    for msg in st.session_state.get("messages", []):
        with st.chat_message(msg["role"]):
            st.write(msg["content"])
            if "tools" in msg and msg["tools"]:
                with st.expander(f"🔧 {len(msg['tools'])} tool call(s)"):
                    for t in msg["tools"]:
                        st.code(f"{t['name']}({t['input']})")
    
    # Input
    if user_input := st.chat_input("Type your message..."):
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.write(user_input)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    r = requests.post(
                        f"{API_URL}/chat",
                        json={"customer_email": st.session_state.email, "message": user_input},
                        timeout=60,
                    )
                    r.raise_for_status()
                    result = r.json()
                    
                    st.write(result["reply"])
                    if result["tool_calls"]:
                        with st.expander(f"🔧 {len(result['tool_calls'])} tool call(s)"):
                            for t in result["tool_calls"]:
                                st.code(f"{t['name']}({t['input']})")
                    
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": result["reply"],
                        "tools": result["tool_calls"],
                    })
                except Exception as e:
                    st.error(f"Error: {e}")
