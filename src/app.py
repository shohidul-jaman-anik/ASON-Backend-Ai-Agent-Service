import streamlit as st
from langchain_core.messages import HumanMessage, AIMessage
from PIL import Image
from io import BytesIO
from agent import agent_step

st.set_page_config(page_title="Human-in-the-loop Agent")
st.title("🤖 Human-Confirmed Task Agent")

# --- State init ---
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "awaiting_confirmation" not in st.session_state:
    st.session_state.awaiting_confirmation = False
if "button_response" not in st.session_state:
    st.session_state.button_response = None

# --- Display chat ---
for msg in st.session_state.chat_history:
    with st.chat_message("user" if isinstance(msg, HumanMessage) else "assistant"):
        st.markdown(msg.content)
        if isinstance(msg, AIMessage):
            image_bytes = msg.additional_kwargs.get("image")
            if image_bytes:
                image = Image.open(BytesIO(image_bytes))
                st.image(image, caption="Generated Image", use_column_width=True)

# --- Show confirmation buttons if needed ---


# --- Handle button as input ---
user_input = None
if st.session_state.button_response:
    user_input = st.session_state.button_response
    st.session_state.button_response = None
else:
    user_input = st.chat_input("Type your message...")

# --- Main Logic ---
if user_input:
    user_msg = HumanMessage(content=user_input)
    st.session_state.chat_history.append(user_msg)

    if st.session_state.awaiting_confirmation:
        if "yes" in user_input.lower():
            ai_msg = agent_step(st.session_state.chat_history, confirmed=True)
            st.session_state.awaiting_confirmation = False
        elif "no" in user_input.lower():
            ai_msg = AIMessage(content="Sure! What would you like to add or change?")
            st.session_state.awaiting_confirmation = False
        else:
            ai_msg = agent_step(st.session_state.chat_history)
    else:
        ai_msg = agent_step(st.session_state.chat_history)

    # Trigger confirmation mode if needed
    if "confirmation_state" in ai_msg.content.lower():
        st.session_state.awaiting_confirmation = True
    if st.session_state.awaiting_confirmation:
        col1, col2 = st.columns(2)
        with col1:
            if st.button("✔️ Yes"):
                st.session_state.button_response = "yes"
                st.rerun()
        with col2:
            if st.button("❌ No"):
                st.session_state.button_response = "no"
                st.rerun()
    st.session_state.chat_history.append(ai_msg)
    with st.chat_message("assistant"):
        st.markdown(ai_msg.content)
        image_bytes = ai_msg.additional_kwargs.get("image")
        if image_bytes:
            st.image(image_bytes, caption="Generated Image", use_container_width=True)
