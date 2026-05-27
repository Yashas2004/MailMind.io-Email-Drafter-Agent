"""Streamlit web UI for Email Drafter Agent."""

import streamlit as st
import logging
from datetime import datetime
from config import validate_config, APP_TITLE, APP_DESCRIPTION, OUTPUT_DIR
from agent import create_agent_graph
from tools import get_document_state, format_draft, clear_draft_internal, document_state, save_draft_file
from langchain_core.messages import AIMessage, HumanMessage

# Configure logging
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="MailMind",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Modern Dark Elegant UI Theme
st.markdown("""
<style>
    * {
        margin: 0;
        padding: 0;
        box-sizing: border-box;
    }
    
    body {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', 'Helvetica Neue', sans-serif;
        background: linear-gradient(135deg, #0a0d1a 0%, #0f1220 50%, #0a0d1a 100%);
        color: #e4e9f1;
        font-weight: 500;
        letter-spacing: 0.3px;
    }
    
    .stApp {
        background: linear-gradient(135deg, #0a0d1a 0%, #0f1220 50%, #0a0d1a 100%);
    }
    
    /* Modern Header */
    .header-container {
        background: linear-gradient(135deg, #111927 0%, #1a2332 100%);
        padding: 48px 32px;
        text-align: center;
        border-bottom: 1px solid rgba(88, 166, 255, 0.15);
        margin: -60px -60px 36px -60px;
        box-shadow: 0 12px 48px rgba(0, 0, 0, 0.5), 0 0 2px rgba(88, 166, 255, 0.2) inset;
        position: relative;
        overflow: hidden;
    }
    
    .header-container::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, transparent, rgba(88, 166, 255, 0.3), transparent);
    }
    
    .header-title {
        color: #f0f6fc;
        font-size: 2.8em;
        font-weight: 800;
        margin: 0;
        letter-spacing: -1.2px;
        background: linear-gradient(135deg, #ffffff 0%, #a8d8ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .header-subtitle {
        color: #a0afc0;
        font-size: 1em;
        margin-top: 10px;
        font-weight: 400;
        letter-spacing: 0.6px;
        text-transform: uppercase;
    }
    
    /* Modern Chat Messages */
    .user-msg {
        background: linear-gradient(135deg, rgba(100, 120, 200, 0.14) 0%, rgba(80, 100, 180, 0.1) 100%);
        border-left: 4px solid #6b7fd9;
        border-radius: 14px;
        padding: 16px 20px;
        margin: 12px 0;
        color: #d4dce8;
        font-size: 0.96em;
        line-height: 1.7;
        border: 1px solid rgba(107, 127, 217, 0.25);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2), 0 0 1px rgba(107, 127, 217, 0.4) inset;
        backdrop-filter: blur(8px);
        transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
        animation: fadeInUp 0.5s ease-out;
    }
    
    .user-msg:hover {
        background: linear-gradient(135deg, rgba(100, 120, 200, 0.18) 0%, rgba(80, 100, 180, 0.14) 100%);
        border-color: rgba(107, 127, 217, 0.5);
        box-shadow: 0 10px 32px rgba(107, 127, 217, 0.2), 0 0 2px rgba(107, 127, 217, 0.6) inset;
        transform: translateY(-3px);
    }
    
    .assistant-msg {
        background: linear-gradient(135deg, rgba(80, 150, 220, 0.12) 0%, rgba(100, 170, 240, 0.1) 100%);
        border-left: 4px solid #58a6ff;
        border-radius: 14px;
        padding: 16px 20px;
        margin: 12px 0;
        color: #d4dce8;
        font-size: 0.96em;
        line-height: 1.7;
        border: 1px solid rgba(88, 166, 255, 0.2);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2), 0 0 1px rgba(88, 166, 255, 0.3) inset;
        backdrop-filter: blur(8px);
        transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
        animation: fadeInUp 0.5s ease-out 0.1s backwards;
    }
    
    .assistant-msg:hover {
        background: linear-gradient(135deg, rgba(80, 150, 220, 0.16) 0%, rgba(100, 170, 240, 0.14) 100%);
        border-color: rgba(88, 166, 255, 0.4);
        box-shadow: 0 10px 32px rgba(88, 166, 255, 0.15), 0 0 2px rgba(88, 166, 255, 0.4) inset;
        transform: translateY(-3px);
    }
    
    .error-msg {
        background: linear-gradient(135deg, rgba(248, 81, 73, 0.1) 0%, rgba(230, 70, 60, 0.08) 100%);
        border-left: 3px solid #f85149;
        padding: 14px 18px;
        border-radius: 12px;
        margin: 10px 0;
        color: #ff9999;
        font-size: 0.95em;
        border: 1px solid rgba(248, 81, 73, 0.15);
        box-shadow: 0 4px 16px rgba(248, 81, 73, 0.08);
    }
    
    /* Modern Draft Preview */
    .draft-container {
        background: linear-gradient(135deg, rgba(20, 30, 50, 0.6) 0%, rgba(15, 25, 45, 0.4) 100%);
        border: 1px solid rgba(88, 166, 255, 0.2);
        border-radius: 14px;
        padding: 24px;
        margin: 12px 0;
        font-family: 'SF Mono', Monaco, 'Cascadia Code', 'Roboto Mono', Consolas, 'Courier New', monospace;
        font-size: 0.92em;
        line-height: 1.8;
        white-space: pre-wrap;
        word-break: break-word;
        color: #79c0ff;
        max-height: 500px;
        overflow-y: auto;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3), 0 0 1px rgba(88, 166, 255, 0.2) inset;
        backdrop-filter: blur(6px);
        animation: slideInRight 0.5s ease-out;
    }
    
    .draft-container::-webkit-scrollbar {
        width: 10px;
    }
    
    .draft-container::-webkit-scrollbar-track {
        background: transparent;
    }
    
    .draft-container::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #58a6ff 0%, #79c0ff 100%);
        border-radius: 6px;
        box-shadow: 0 0 12px rgba(88, 166, 255, 0.3);
    }
    
    .draft-container::-webkit-scrollbar-thumb:hover {
        box-shadow: 0 0 16px rgba(88, 166, 255, 0.5);
    }
    
    /* Input Section */
    .input-section {
        background: transparent;
        border-top: 1px solid rgba(255, 255, 255, 0.08);
        padding: 20px 0;
        margin-top: 24px;
    }
    
    .input-label {
        font-weight: 700;
        color: #f0f6fc;
        margin-bottom: 14px;
        font-size: 0.94em;
        letter-spacing: 0.5px;
        text-transform: uppercase;
        background: linear-gradient(135deg, #ffffff 0%, #a8d8ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Modern Messages Container */
    .messages-container {
        min-height: 350px;
        max-height: 580px;
        margin-bottom: 24px;
        padding: 20px;
        background: linear-gradient(135deg, rgba(20, 30, 50, 0.5) 0%, rgba(15, 25, 45, 0.3) 100%);
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.08);
        overflow-y: auto;
        box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3), 0 0 2px rgba(88, 166, 255, 0.15) inset;
        backdrop-filter: blur(6px);
    }
    
    .messages-container::-webkit-scrollbar {
        width: 10px;
    }
    
    .messages-container::-webkit-scrollbar-track {
        background: transparent;
    }
    
    .messages-container::-webkit-scrollbar-thumb {
        background: linear-gradient(180deg, #6b7fd9 0%, #58a6ff 100%);
        border-radius: 6px;
        box-shadow: 0 0 12px rgba(100, 150, 220, 0.3);
    }
    
    .messages-container::-webkit-scrollbar-thumb:hover {
        box-shadow: 0 0 16px rgba(100, 150, 220, 0.5);
    }
    
    /* Modern Buttons - Enhanced */
    .stButton > button {
        background: linear-gradient(135deg, #238636 0%, #2ea043 100%) !important;
        color: #f0f6fc !important;
        border: 2px solid rgba(46, 160, 67, 0.4) !important;
        border-radius: 12px !important;
        padding: 14px 32px !important;
        font-weight: 800 !important;
        font-size: 0.98em !important;
        transition: all 0.35s cubic-bezier(0.34, 1.56, 0.64, 1) !important;
        width: 100% !important;
        box-shadow: 0 12px 32px rgba(35, 134, 54, 0.3), 0 0 2px rgba(60, 200, 80, 0.5) inset !important;
        letter-spacing: 0.7px !important;
        text-transform: uppercase !important;
        position: relative !important;
        overflow: hidden !important;
    }
    
    .stButton > button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.25), transparent);
        transition: left 0.6s ease;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #2ea043 0%, #33c456 100%) !important;
        border-color: rgba(60, 200, 80, 0.8) !important;
        box-shadow: 0 16px 48px rgba(46, 160, 67, 0.4), 0 0 3px rgba(100, 220, 120, 0.8) inset !important;
        transform: translateY(-5px) !important;
    }
    
    .stButton > button:hover::before {
        left: 100%;
    }
    
    .stButton > button:active {
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(35, 134, 54, 0.3) !important;
    }
    
    /* Modern Text Area */
    .stTextArea > div > div > textarea {
        background: linear-gradient(135deg, rgba(20, 30, 50, 0.8) 0%, rgba(15, 25, 45, 0.8) 100%) !important;
        border: 1.5px solid rgba(107, 127, 217, 0.25) !important;
        border-radius: 10px !important;
        color: #d4dce8 !important;
        font-family: 'Inter', sans-serif !important;
        padding: 14px 16px !important;
        font-size: 0.96em !important;
        line-height: 1.6 !important;
        transition: all 0.35s cubic-bezier(0.4, 0, 0.2, 1) !important;
        backdrop-filter: blur(4px) !important;
    }
    
    .stTextArea > div > div > textarea::placeholder {
        color: rgba(212, 220, 232, 0.4) !important;
    }
    
    .stTextArea > div > div > textarea:focus {
        border-color: #58a6ff !important;
        box-shadow: 0 0 0 4px rgba(88, 166, 255, 0.2), 0 8px 24px rgba(88, 166, 255, 0.15) !important;
        background: linear-gradient(135deg, rgba(20, 30, 50, 0.95) 0%, rgba(15, 25, 45, 0.95) 100%) !important;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0d1a 0%, #0f1220 50%, #0c0f1b 100%);
        border-right: 2px solid rgba(88, 166, 255, 0.15);
        box-shadow: 0 0 40px rgba(0, 0, 0, 0.4);
    }
    
    /* Column styling */
    [data-testid="column"] {
        padding: 0 12px;
        display: flex;
        flex-direction: column;
    }
    
    /* Info boxes */
    .info-box {
        background: linear-gradient(135deg, rgba(88, 166, 255, 0.12) 0%, rgba(107, 127, 217, 0.1) 100%);
        border-left: 4px solid #58a6ff;
        padding: 16px 20px;
        border-radius: 10px;
        color: #a8d8ff;
        font-size: 0.96em;
        border: 1px solid rgba(88, 166, 255, 0.2);
        box-shadow: 0 6px 20px rgba(88, 166, 255, 0.1);
        backdrop-filter: blur(6px);
    }
    
    .success-box {
        background: linear-gradient(135deg, rgba(63, 185, 80, 0.12) 0%, rgba(46, 160, 67, 0.1) 100%);
        border-left: 4px solid #3fb950;
        padding: 16px 20px;
        border-radius: 10px;
        color: #56d364;
        font-size: 0.96em;
        border: 1px solid rgba(63, 185, 80, 0.2);
        box-shadow: 0 6px 20px rgba(63, 185, 80, 0.1);
        backdrop-filter: blur(6px);
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        font-weight: 800 !important;
        font-size: 0.98em !important;
        color: #f0f6fc !important;
        background: transparent !important;
        transition: all 0.3s ease !important;
    }
    
    .streamlit-expanderHeader:hover {
        color: #a8d8ff !important;
    }
    
    [data-testid="stExpanderContent"] {
        background: linear-gradient(135deg, rgba(30, 50, 80, 0.5) 0%, rgba(20, 40, 70, 0.3) 100%) !important;
        border-left: 4px solid #58a6ff !important;
        border-radius: 10px !important;
        padding: 20px !important;
        margin-top: 10px !important;
        border: 1px solid rgba(88, 166, 255, 0.2) !important;
        backdrop-filter: blur(6px) !important;
    }
    
    [data-testid="stExpanderContent"] p {
        color: #e8f1ff !important;
        font-size: 0.96em !important;
        line-height: 1.8 !important;
        font-weight: 500 !important;
    }
    
    [data-testid="stExpanderContent"] strong {
        color: #58d9ff !important;
        font-weight: 800 !important;
    }
    
    [data-testid="stExpanderContent"] li {
        color: #e8f1ff !important;
        margin: 12px 0 !important;
        font-weight: 500 !important;
        font-size: 0.96em !important;
        line-height: 1.6 !important;
    }
    
    [data-testid="stExpanderContent"] li::marker {
        color: #58a6ff !important;
    }
    
    /* Headings */
    h1, h2, h3 {
        color: #f0f6fc !important;
        font-weight: 800 !important;
        letter-spacing: -0.5px !important;
    }
    
    h3 {
        margin-top: 32px !important;
        margin-bottom: 18px !important;
        border-bottom: 2px solid rgba(88, 166, 255, 0.25) !important;
        padding-bottom: 12px !important;
        font-size: 1.12em !important;
        background: linear-gradient(135deg, #ffffff 0%, #a8d8ff 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Spinner */
    .stSpinner {
        color: #58a6ff !important;
    }
    
    /* ===== ADVANCED ANIMATIONS ===== */
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(10px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    @keyframes slideInRight {
        from {
            opacity: 0;
            transform: translateX(20px);
        }
        to {
            opacity: 1;
            transform: translateX(0);
        }
    }
    
    /* ===== SMOOTH SCROLLING ===== */
    html {
        scroll-behavior: smooth;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if "agent_graph" not in st.session_state:
        try:
            st.session_state.agent_graph = create_agent_graph()
            logger.info("Agent graph initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize agent: {str(e)}")
            st.error(f"❌ Failed to initialize AI agent: {str(e)}\n\nPlease check your OPENAI_API_KEY configuration.")
            st.stop()
    
    if "messages" not in st.session_state:
        st.session_state.messages = []
    
    if "draft_history" not in st.session_state:
        st.session_state.draft_history = []
    
    if "clear_input_flag" not in st.session_state:
        st.session_state.clear_input_flag = False


def display_header():
    """Display the professional header."""
    st.markdown("""
    <div class="header-container">
        <div class="header-title">✉️ MailMind.io</div>
        <div class="header-subtitle">AI-Powered Email Drafter</div>
    </div>
    """, unsafe_allow_html=True)


def display_chat_area():
    """Display the chat conversation."""
    if not st.session_state.messages:
        st.markdown(
            '<div style="text-align: center; color: #999; padding: 40px 20px; font-size: 0.95em;">'
            'Start typing to begin drafting your email...</div>',
            unsafe_allow_html=True
        )
    else:
        for msg in st.session_state.messages:
            if isinstance(msg, HumanMessage):
                st.markdown(
                    f'<div class="user-msg"><strong>You :</strong><br>{msg.content}</div>',
                    unsafe_allow_html=True
                )
            elif isinstance(msg, AIMessage):
                st.markdown(
                    f'<div class="assistant-msg"><strong>✨ Drafter :</strong><br>{msg.content}</div>',
                    unsafe_allow_html=True
                )


def main():
    """Main application function."""
    try:
        validate_config()
    except ValueError as e:
        st.error(f"Configuration Error: {e}")
        st.stop()
    
    initialize_session_state()
    display_header()
    
    # Main content
    col1, col2 = st.columns([1.5, 1], gap="small")
    
    with col1:
        st.markdown("### 💬 Conversation")
        
        # Create a container for messages
        with st.container(border=False):
            display_chat_area()
        
        st.markdown("""
        <div class="input-section">
        <div class="input-label">What would you like me to write Today?</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Use a dynamic key based on clear flag to force widget reset
        input_key = f"user_message_input_{st.session_state.clear_input_flag}"
        
        user_input = st.text_area(
            "Message",
            placeholder="e.g., 'Write a professional email to John requesting a meeting about Q3 strategy'",
            height=90,
            label_visibility="collapsed",
            key=input_key
        )
        
        col_send, col_clear = st.columns([3, 1])
        
        with col_send:
            send_button = st.button("✈️ Send Message", use_container_width=True)
        
        with col_clear:
            if st.button("🔄 Clear", use_container_width=True):
                st.session_state.messages = []
                st.session_state.clear_input_flag = not st.session_state.clear_input_flag
                clear_draft_internal()
                st.rerun()
        
        if send_button and user_input.strip():
            # Store the message
            st.session_state.messages.append(HumanMessage(content=user_input))
            # Toggle flag to clear input on next render
            st.session_state.clear_input_flag = not st.session_state.clear_input_flag
            
            with st.spinner("✨ Drafting your email..."):
                try:
                    state = {
                        "messages": st.session_state.messages,
                        "draft_count": len(st.session_state.messages) // 2,
                        "last_action": "user_input"
                    }
                    
                    result = st.session_state.agent_graph.invoke(state, config={"recursion_limit": 25})
                    
                    if result["messages"]:
                        last_message = result["messages"][-1]
                        st.session_state.messages.append(last_message)
                
                except Exception as e:
                    logger.error(f"Error: {str(e)}")
                    error_msg = f"❌ Error: {str(e)}"
                    st.session_state.messages.append(AIMessage(content=error_msg))
            
            st.rerun()
    
    with col2:
        st.markdown("### 📧 Draft")
        
        # Get current draft and display
        current_draft = format_draft()
        st.markdown(f'<div class="draft-container">{current_draft}</div>', unsafe_allow_html=True)
        
        st.markdown("---")
        
        if st.button("💾 Save Your Draft", use_container_width=True):
            result = save_draft_file()
            st.success(result)
            st.session_state.draft_history.append({
                "timestamp": datetime.now(),
                "content": current_draft
            })
        
        with st.expander("Instructions & Tips"):
            st.markdown("""
            **How to use Email Drafter:**
            
            1️⃣ **Type Your Request** - Be specific about the email purpose
            2️⃣ **Provide Details** - Respond to Drafter's questions
            3️⃣ **Review Draft** - See your email on the right panel
            4️⃣ **Save When Ready** - Click Save Draft button
            
            **Example Requests:**
            - "Write a professional email to my boss about Q3 results"
            - "Draft a friendly follow-up to the marketing team"
            - "Create a formal email requesting a meeting"
            - "Write a thank you email to a colleague"
            
            **Tips:**
            - Be specific about tone (formal, casual, etc.)
            - Mention the purpose clearly
            - Include any important details
            - Drafter will ask for clarification if needed
            """)


if __name__ == "__main__":
    main()


