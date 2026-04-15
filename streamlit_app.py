import streamlit as st

from simple_agent import Memory, process_user_input

st.set_page_config(page_title="Simple Agent Chatbot", page_icon="🤖", layout="centered")

st.title("Simple Agent Chatbot")
st.caption("Ask: what/who/where/when is X. Teach: teach <key> <value>")

# Keep a persistent Memory instance for this browser session.
if "agent_memory" not in st.session_state:
    st.session_state.agent_memory = Memory()
    st.session_state.agent_memory.store_fact("capital of france", "Paris")

# Bind the imported module-level memory used by process_user_input.
# This ensures Streamlit and the processing function use the same state.
import simple_agent
simple_agent.memory = st.session_state.agent_memory

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": (
                "Hi! I support:\n"
                "- what/who/where/when is <X>\n"
                "- teach <key> <value>"
            ),
        }
    ]


def run_chat_turn(user_prompt):
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    response = process_user_input(user_prompt)
    st.session_state.messages.append({"role": "assistant", "content": response})

# Sidebar controls
with st.sidebar:
    st.subheader("Controls")
    if st.button("Reset memory and chat"):
        st.session_state.agent_memory = Memory()
        st.session_state.agent_memory.store_fact("capital of france", "Paris")
        simple_agent.memory = st.session_state.agent_memory
        st.session_state.messages = [
            {
                "role": "assistant",
                "content": "Memory reset. You can start teaching me again.",
            }
        ]
        st.rerun()

    st.subheader("Current facts")
    facts = st.session_state.agent_memory.semantic_memory
    if facts:
        if isinstance(facts, dict):
            st.markdown("**Knowledge**")
            for key, value in facts.items():
                st.markdown(f"- **{key}**: {value}")
        else:
            # Fallback for unexpected memory structures.
            st.write(facts)
    else:
        st.write("No facts stored yet.")

st.subheader("Quick actions")
col1, col2 = st.columns(2)
with col1:
    if st.button("Teach: president of china"):
        run_chat_turn("teach president of china xijinping")
    if st.button("Ask: who is president of china?"):
        run_chat_turn("who is president of china")

with col2:
    if st.button("Teach: independence day"):
        run_chat_turn("teach independence day 14_July")
    if st.button("Ask: when is independence day?"):
        run_chat_turn("when is independence day")

# Render chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# Chat input
user_prompt = st.chat_input("Type a question or a teach command...")
if user_prompt:
    run_chat_turn(user_prompt)
    with st.chat_message("user"):
        st.markdown(user_prompt)
    with st.chat_message("assistant"):
        st.markdown(st.session_state.messages[-1]["content"])
