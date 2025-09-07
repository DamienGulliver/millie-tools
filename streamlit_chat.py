import streamlit as st
import asyncio
import sys
import os
from pathlib import Path

# Add the parent directory to the path so we can import our agent
sys.path.append(str(Path(__file__).parent))

from langchain_agent import BIMAgent

# Page config
st.set_page_config(
    page_title="MILLIE TOOLS - BIM Chat",
    page_icon="🏗️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background-color: #f8f9fa;
}
.chat-message {
    padding: 1rem;
    border-radius: 0.5rem;
    margin-bottom: 1rem;
    display: flex;
    align-items: flex-start;
}
.chat-message.user {
    background-color: #e3f2fd;
    flex-direction: row-reverse;
}
.chat-message.assistant {
    background-color: #f5f5f5;
}
.chat-message .avatar {
    width: 40px;
    height: 40px;
    border-radius: 50%;
    margin: 0 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
}
.chat-message.user .avatar {
    background-color: #2196f3;
    color: white;
}
.chat-message.assistant .avatar {
    background-color: #ff9800;
    color: white;
}
.chat-message .message {
    flex: 1;
    padding: 0 10px;
}
</style>
""", unsafe_allow_html=True)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "agent" not in st.session_state:
    st.session_state.agent = None
if "agent_initialized" not in st.session_state:
    st.session_state.agent_initialized = False

async def initialize_agent():
    """Initialize the BIM agent"""
    if st.session_state.agent is None:
        st.session_state.agent = BIMAgent(
            llm_provider="openai",  # Change to "anthropic" if preferred
            model_name="gpt-4"
        )
        await st.session_state.agent.initialize()
        st.session_state.agent_initialized = True

def display_message(message, is_user=False):
    """Display a chat message"""
    role = "user" if is_user else "assistant"
    avatar = "👤" if is_user else "🏗️"
    
    st.markdown(f"""
    <div class="chat-message {role}">
        <div class="avatar">{avatar}</div>
        <div class="message">{message}</div>
    </div>
    """, unsafe_allow_html=True)

# Header
st.title("🏗️ MILLIE TOOLS - BIM Automation Chat")
st.markdown("---")

# Sidebar with info
with st.sidebar:
    st.header("🔧 BIM Tools Available")
    st.markdown("""
    - **Door Management**: List, renumber, and analyze doors
    - **Statistics**: Get door counts and distributions
    - **Mock Data**: Reset test data
    
    **Example Commands:**
    - "Show me all doors"
    - "Renumber doors starting from 101"
    - "How many doors are on Level 2?"
    - "Get door statistics"
    """)
    
    st.markdown("---")
    
    if st.button("🔄 Reset Chat"):
        st.session_state.messages = []
        st.rerun()
    
    if st.button("📊 Quick Stats"):
        if st.session_state.agent_initialized:
            with st.spinner("Getting statistics..."):
                try:
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    response = loop.run_until_complete(
                        st.session_state.agent.chat("Get door statistics")
                    )
                    st.success("Stats requested!")
                    st.session_state.messages.append({"role": "user", "content": "Get door statistics"})
                    st.session_state.messages.append({"role": "assistant", "content": response})
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {e}")

# Initialize agent if not done
if not st.session_state.agent_initialized:
    with st.spinner("🔌 Connecting to MCP server..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(initialize_agent())
            st.success("✅ Connected to BIM tools!")
        except Exception as e:
            st.error(f"❌ Failed to connect: {e}")
            st.stop()

# Display chat history
if st.session_state.messages:
    for message in st.session_state.messages:
        display_message(
            message["content"], 
            is_user=(message["role"] == "user")
        )

# Chat input
if prompt := st.chat_input("Ask about BIM tasks... (e.g., 'Renumber doors starting from 101')"):
    # Add user message
    st.session_state.messages.append({"role": "user", "content": prompt})
    display_message(prompt, is_user=True)
    
    # Get agent response
    with st.spinner("🤔 Processing..."):
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            response = loop.run_until_complete(
                st.session_state.agent.chat(prompt)
            )
            
            # Add assistant message
            st.session_state.messages.append({"role": "assistant", "content": response})
            display_message(response, is_user=False)
            
        except Exception as e:
            error_msg = f"Error processing request: {e}"
            st.error(error_msg)
            st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Footer
st.markdown("---")
st.markdown("**MILLIE TOOLS** - BIM Automation powered by MCP and LangChain")