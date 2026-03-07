import streamlit as st
import requests
import json
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import time

# Configure page
st.set_page_config(
    page_title="PII Shield - Detection & Sanitization",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# DUAL THEME SYSTEM
# Login Page: Brutalist (Black/White/Red)
# Post-Login: Modern Friendly (Dark Blue/Cyan/White)
# ============================================

st.markdown("""
<style>
    /* ============================================
       LOGIN PAGE - BRUTALIST THEME
       ============================================ */
    .login-theme {
        --bg-primary: #000000;
        --bg-secondary: #111111;
        --text-primary: #FFFFFF;
        --text-secondary: #AAAAAA;
        --accent: #FF3B30;
        --border: #FFFFFF;
    }
    
    /* ============================================
       APP THEME - MODERN FRIENDLY (Post-Login)
       ============================================ */
    .app-theme {
        --bg-primary: #0f172a;
        --bg-secondary: #1e293b;
        --bg-card: #334155;
        --text-primary: #f8fafc;
        --text-secondary: #94a3b8;
        --accent: #06b6d4;
        --accent-secondary: #3b82f6;
        --success: #10b981;
        --warning: #f59e0b;
        --danger: #ef4444;
        --border: rgba(148, 163, 184, 0.2);
    }
    
    /* Global Styles */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
    }
    
    /* Typography */
    h1, h2, h3, h4, h5, h6 {
        color: #f8fafc !important;
        font-weight: 600 !important;
    }
    
    p, span, label {
        color: #e2e8f0 !important;
    }
    
    /* ============================================
       LOGIN PAGE SPECIFIC STYLES
       ============================================ */
    .login-container {
        background: #000000;
        min-height: 100vh;
        display: flex;
        align-items: center;
        justify-content: center;
    }
    
    .login-box {
        background: #000000;
        border: 3px solid #FFFFFF;
        padding: 60px 40px;
        text-align: center;
        max-width: 450px;
        width: 100%;
        box-shadow: 10px 10px 0 #FF3B30;
    }
    
    .login-title {
        font-size: 4rem !important;
        font-weight: 900 !important;
        letter-spacing: -4px !important;
        color: #FFFFFF !important;
        margin: 0 !important;
    }
    
    .login-subtitle {
        font-size: 1rem !important;
        letter-spacing: 8px !important;
        color: #FFFFFF !important;
        margin: 0 !important;
    }
    
    .login-accent-line {
        width: 60px;
        height: 4px;
        background: #FF3B30;
        margin: 20px auto;
    }
    
    .login-input > div > div {
        background: #000000 !important;
        border: 2px solid #FFFFFF !important;
        border-radius: 0 !important;
        color: #FFFFFF !important;
    }
    
    .login-input > div > div:focus-within {
        border-color: #FF3B30 !important;
        box-shadow: 4px 4px 0 #FF3B30 !important;
    }
    
    .login-button > button {
        background: #FFFFFF !important;
        color: #000000 !important;
        border: 3px solid #FFFFFF !important;
        border-radius: 0 !important;
        padding: 15px 30px !important;
        font-weight: 900 !important;
        text-transform: uppercase !important;
        letter-spacing: 2px !important;
        box-shadow: 4px 4px 0 #FF3B30 !important;
        transition: all 0.2s ease !important;
        width: 100% !important;
    }
    
    .login-button > button:hover {
        background: #FF3B30 !important;
        color: #FFFFFF !important;
        transform: translate(-2px, -2px) !important;
        box-shadow: 6px 6px 0 #FFFFFF !important;
    }
    
    .tutorial-box {
        background: #111111;
        border: 2px solid #FF3B30;
        padding: 20px;
        margin-top: 20px;
        text-align: left;
    }
    
    .tutorial-step {
        display: flex;
        align-items: flex-start;
        margin: 15px 0;
        color: #FFFFFF;
    }
    
    .tutorial-number {
        background: #FF3B30;
        color: #FFFFFF;
        width: 28px;
        height: 28px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-weight: 900;
        margin-right: 12px;
        flex-shrink: 0;
    }
    
    /* ============================================
       APP STYLES - MODERN FRIENDLY
       ============================================ */
    
    /* Sidebar - Glassmorphism */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.95) 0%, rgba(15, 23, 42, 0.98) 100%) !important;
        backdrop-filter: blur(10px);
        border-right: 1px solid rgba(148, 163, 184, 0.1);
    }
    
    /* Cards - Soft rounded */
    .app-card {
        background: linear-gradient(135deg, rgba(51, 65, 85, 0.6) 0%, rgba(30, 41, 59, 0.8) 100%);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 16px;
        padding: 24px;
        margin: 12px 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    }
    
    .app-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.2), 0 10px 10px -5px rgba(0, 0, 0, 0.1);
        border-color: rgba(6, 182, 212, 0.3);
    }
    
    /* Metric Cards - Gradient */
    .metric-card {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        border-radius: 16px;
        padding: 24px;
        text-align: center;
        color: white;
        box-shadow: 0 10px 15px -3px rgba(6, 182, 212, 0.3);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: scale(1.02);
        box-shadow: 0 20px 25px -5px rgba(6, 182, 212, 0.4);
    }
    
    .metric-card.danger {
        background: linear-gradient(135deg, #ef4444 0%, #f97316 100%);
        box-shadow: 0 10px 15px -3px rgba(239, 68, 68, 0.3);
    }
    
    .metric-card.success {
        background: linear-gradient(135deg, #10b981 0%, #06b6d4 100%);
        box-shadow: 0 10px 15px -3px rgba(16, 185, 129, 0.3);
    }
    
    .metric-card.warning {
        background: linear-gradient(135deg, #f59e0b 0%, #ef4444 100%);
        box-shadow: 0 10px 15px -3px rgba(245, 158, 11, 0.3);
    }
    
    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        margin: 0;
    }
    
    .metric-label {
        font-size: 0.875rem;
        opacity: 0.9;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    
    /* Buttons - Modern rounded */
    .app-button > button {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 12px 24px !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 6px -1px rgba(6, 182, 212, 0.3) !important;
    }
    
    .app-button > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(6, 182, 212, 0.4) !important;
    }
    
    .app-button.secondary > button {
        background: rgba(148, 163, 184, 0.2) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(148, 163, 184, 0.3) !important;
    }
    
    .app-button.accent > button {
        background: linear-gradient(135deg, #8b5cf6 0%, #ec4899 100%) !important;
        box-shadow: 0 4px 6px -1px rgba(139, 92, 246, 0.3) !important;
    }
    
    /* Tabs - Modern */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(30, 41, 59, 0.5);
        padding: 8px;
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.1);
    }
    
    .stTabs [data-baseweb="tab"] {
        background: transparent;
        border-radius: 8px;
        color: #94a3b8;
        font-weight: 500;
        padding: 10px 20px;
        transition: all 0.2s ease;
    }
    
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(255, 255, 255, 0.05);
        color: #e2e8f0;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%) !important;
        color: white !important;
        box-shadow: 0 4px 6px -1px rgba(6, 182, 212, 0.3);
    }
    
    /* Text Areas - Soft */
    .stTextArea > div > div {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        color: #f8fafc;
        transition: all 0.2s ease;
    }
    
    .stTextArea > div > div:focus-within {
        border-color: #06b6d4;
        box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.1);
    }
    
    /* Inputs - Modern */
    .stTextInput > div > div {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 10px;
        color: #f8fafc;
        transition: all 0.2s ease;
    }
    
    .stTextInput > div > div:focus-within {
        border-color: #06b6d4;
        box-shadow: 0 0 0 3px rgba(6, 182, 212, 0.1);
    }
    
    /* Selectbox */
    .stSelectbox > div > div {
        background: rgba(30, 41, 59, 0.6);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 10px;
        color: #f8fafc;
    }
    
    /* Expander - Soft */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, rgba(51, 65, 85, 0.4) 0%, rgba(30, 41, 59, 0.6) 100%);
        border-radius: 12px;
        border: 1px solid rgba(148, 163, 184, 0.1);
        font-weight: 600;
        transition: all 0.2s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, rgba(51, 65, 85, 0.6) 0%, rgba(30, 41, 59, 0.8) 100%);
        border-color: rgba(6, 182, 212, 0.3);
    }
    
    /* Success/Error - Soft */
    .stSuccess {
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 12px;
        color: #10b981 !important;
    }
    
    .stError {
        background: rgba(239, 68, 68, 0.1);
        border: 1px solid rgba(239, 68, 68, 0.3);
        border-radius: 12px;
        color: #ef4444 !important;
    }
    
    .stInfo {
        background: rgba(6, 182, 212, 0.1);
        border: 1px solid rgba(6, 182, 212, 0.3);
        border-radius: 12px;
        color: #06b6d4 !important;
    }
    
    /* Scrollbar - Modern */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: rgba(15, 23, 42, 0.5);
    }
    
    ::-webkit-scrollbar-thumb {
        background: rgba(6, 182, 212, 0.5);
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: rgba(6, 182, 212, 0.8);
    }
    
    /* Entity Badges - Colorful */
    .entity-badge {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 600;
        margin: 4px;
        color: white;
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        transition: all 0.2s ease;
    }
    
    .entity-badge:hover {
        transform: scale(1.05);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    
    /* Navigation items */
    .nav-item {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 10px;
        padding: 12px 16px;
        margin: 6px 0;
        cursor: pointer;
        transition: all 0.2s ease;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    .nav-item:hover {
        background: rgba(6, 182, 212, 0.1);
        border-color: rgba(6, 182, 212, 0.3);
        transform: translateX(4px);
    }
    
    .nav-item.active {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        border-color: transparent;
        box-shadow: 0 4px 6px -1px rgba(6, 182, 212, 0.3);
    }
    
    /* ============================================
       AI CHATBOT - MODERN INTERFACE
       ============================================ */
    
    .chatbot-container {
        background: linear-gradient(180deg, rgba(30, 41, 59, 0.8) 0%, rgba(15, 23, 42, 0.95) 100%);
        border: 1px solid rgba(6, 182, 212, 0.3);
        border-radius: 20px;
        padding: 20px;
        margin-top: 16px;
        backdrop-filter: blur(10px);
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.3);
    }
    
    .chatbot-header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding-bottom: 16px;
        border-bottom: 1px solid rgba(148, 163, 184, 0.2);
        margin-bottom: 16px;
    }
    
    .chatbot-title {
        display: flex;
        align-items: center;
        gap: 10px;
        font-weight: 700;
        color: #f8fafc;
    }
    
    .chatbot-status {
        display: flex;
        align-items: center;
        gap: 6px;
        font-size: 0.75rem;
        color: #10b981;
    }
    
    .status-dot {
        width: 8px;
        height: 8px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse 2s infinite;
    }
    
    @keyframes pulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.5; }
    }
    
    .chat-messages {
        max-height: 300px;
        overflow-y: auto;
        padding: 10px 0;
    }
    
    .chat-message-user {
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        color: white;
        padding: 12px 16px;
        border-radius: 16px 16px 4px 16px;
        margin: 8px 0 8px 40px;
        font-size: 0.9rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    
    .chat-message-bot {
        background: rgba(51, 65, 85, 0.6);
        color: #f8fafc;
        padding: 12px 16px;
        border-radius: 16px 16px 16px 4px;
        margin: 8px 40px 8px 0;
        font-size: 0.9rem;
        border: 1px solid rgba(148, 163, 184, 0.2);
    }
    
    .chat-quick-buttons {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        margin: 12px 0;
    }
    
    .chat-quick-btn {
        background: rgba(6, 182, 212, 0.1);
        border: 1px solid rgba(6, 182, 212, 0.3);
        border-radius: 20px;
        padding: 8px 16px;
        font-size: 0.8rem;
        color: #06b6d4;
        cursor: pointer;
        transition: all 0.2s ease;
    }
    
    .chat-quick-btn:hover {
        background: rgba(6, 182, 212, 0.2);
        transform: translateY(-1px);
    }
    
    .chat-input-container {
        display: flex;
        gap: 10px;
        margin-top: 12px;
        padding-top: 12px;
        border-top: 1px solid rgba(148, 163, 184, 0.2);
    }
    
    /* Tooltip styles */
    .tooltip {
        position: relative;
        display: inline-block;
    }
    
    .tooltip:hover::after {
        content: attr(data-tooltip);
        position: absolute;
        bottom: 100%;
        left: 50%;
        transform: translateX(-50%);
        background: rgba(15, 23, 42, 0.95);
        color: white;
        padding: 8px 12px;
        border-radius: 8px;
        font-size: 0.8rem;
        white-space: nowrap;
        z-index: 1000;
        border: 1px solid rgba(6, 182, 212, 0.3);
    }
    
    /* Page header */
    .page-header {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
        border: 1px solid rgba(6, 182, 212, 0.2);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
    }
    
    .page-header h1 {
        font-size: 2rem;
        font-weight: 700;
        margin: 0;
        background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .page-header p {
        color: #94a3b8;
        margin: 8px 0 0 0;
    }
    
    /* Welcome card for standard users */
    .welcome-card {
        background: linear-gradient(135deg, rgba(139, 92, 246, 0.2) 0%, rgba(236, 72, 153, 0.2) 100%);
        border: 1px solid rgba(139, 92, 246, 0.3);
        border-radius: 20px;
        padding: 40px;
        text-align: center;
    }
    
    /* Security card */
    .security-card {
        background: linear-gradient(135deg, rgba(6, 182, 212, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%);
        border: 1px solid rgba(6, 182, 212, 0.2);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 16px;
    }
    
    /* Download card */
    .download-card {
        background: linear-gradient(135deg, rgba(51, 65, 85, 0.6) 0%, rgba(30, 41, 59, 0.8) 100%);
        border: 1px solid rgba(148, 163, 184, 0.15);
        border-radius: 16px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
        margin-bottom: 16px;
    }
    
    .download-card:hover {
        transform: translateY(-4px);
        border-color: rgba(6, 182, 212, 0.3);
        box-shadow: 0 10px 20px rgba(0, 0, 0, 0.2);
    }
    
    .download-card.locked {
        opacity: 0.5;
        filter: grayscale(0.5);
    }
    
    .feature-grid {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
        gap: 20px;
        margin-top: 24px;
    }
    
    .feature-item {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        transition: all 0.3s ease;
    }
    
    .feature-item:hover {
        background: rgba(255, 255, 255, 0.1);
        transform: translateY(-4px);
        border-color: rgba(6, 182, 212, 0.3);
    }
    
    .feature-icon {
        font-size: 2.5rem;
        margin-bottom: 12px;
    }
    
    .feature-title {
        font-weight: 600;
        color: #f8fafc;
        margin-bottom: 8px;
    }
    
    .feature-desc {
        font-size: 0.875rem;
        color: #94a3b8;
    }
</style>
""", unsafe_allow_html=True)

# API base URL
API_URL = "http://localhost:8006"

# Initialize session state
if "token" not in st.session_state:
    st.session_state.token = None
if "user" not in st.session_state:
    st.session_state.user = None
if "entity_colors" not in st.session_state:
    st.session_state.entity_colors = {}
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "page" not in st.session_state:
    st.session_state.page = "LOGIN"
if "show_tutorial" not in st.session_state:
    st.session_state.show_tutorial = True


# ==================== Helper Functions ====================

def login(username, password):
    """Login and get token."""
    response = requests.post(
        f"{API_URL}/auth/login",
        data={"username": username, "password": password}
    )
    if response.status_code == 200:
        data = response.json()
        st.session_state.token = data["access_token"]
        st.session_state.user = data["user"]
        return True
    return False


def logout():
    """Logout and clear session."""
    st.session_state.token = None
    st.session_state.user = None
    st.session_state.chat_history = []
    st.session_state.page = "LOGIN"
    st.rerun()


def get_headers():
    """Get headers with authorization."""
    if st.session_state.token:
        return {"Authorization": f"Bearer {st.session_state.token}"}
    return {}


def fetch_entity_colors():
    """Fetch entity type colors from API."""
    response = requests.get(f"{API_URL}/analysis/entity-types", headers=get_headers())
    if response.status_code == 200:
        data = response.json()
        for et in data.get("entity_types", []):
            st.session_state.entity_colors[et["type"]] = et["color"]


def get_entity_color(entity_type):
    """Get color for entity type."""
    colors = {
        "EMAIL": "#3b82f6",
        "PHONE": "#06b6d4",
        "AADHAAR": "#8b5cf6",
        "PAN": "#ec4899",
        "CREDIT_CARD": "#f59e0b",
        "IP_ADDRESS": "#10b981",
        "PERSON_NAME": "#ef4444",
        "ADDRESS": "#6366f1"
    }
    return colors.get(entity_type, "#06b6d4")


# ==================== Chatbot Functions ====================

def send_chat_message(message):
    """Send message to chatbot API."""
    try:
        response = requests.post(
            f"{API_URL}/chatbot/chat",
            json={"message": message, "history": st.session_state.chat_history},
            headers=get_headers()
        )
        if response.status_code == 200:
            return response.json()
        return {"response": "I'm having trouble connecting. Please try again.", "suggestions": [], "related_topics": []}
    except:
        return {"response": "I'm having trouble connecting. Please try again.", "suggestions": [], "related_topics": []}


def add_message(role, content):
    """Add message to chat history."""
    st.session_state.chat_history.append({
        "role": role,
        "content": content,
        "timestamp": datetime.now().isoformat()
    })
    if len(st.session_state.chat_history) > 20:
        st.session_state.chat_history = st.session_state.chat_history[-20:]


def clear_chat():
    """Clear chat history."""
    st.session_state.chat_history = []


# ==================== LOGIN PAGE ====================

if not st.session_state.user:
    # PROFESSIONAL LOGIN THEME - Dark Blue-Gray
    st.markdown("""
    <style>
        /* Professional Login Styling */
        .login-container {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            min-height: 100vh;
            padding: 40px 20px;
        }
        
        /* Input field styling for better contrast */
        div[data-testid="stTextInput"] > div > div > input {
            background-color: #f1f5f9 !important;
            color: #1e293b !important;
            border: 2px solid #475569 !important;
            border-radius: 8px !important;
            padding: 12px 16px !important;
            font-size: 16px !important;
            font-weight: 500 !important;
        }
        
        div[data-testid="stTextInput"] > div > div > input::placeholder {
            color: #64748b !important;
        }
        
        /* Label styling */
        div[data-testid="stTextInput"] label {
            color: #e2e8f0 !important;
            font-weight: 600 !important;
            font-size: 14px !important;
            letter-spacing: 0.5px !important;
        }
        
        /* Form submit button styling */
        button[data-testid="stFormSubmitButton"] {
            background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
            color: #ffffff !important;
            border: none !important;
            border-radius: 8px !important;
            padding: 14px 28px !important;
            font-weight: 600 !important;
            font-size: 16px !important;
            letter-spacing: 1px !important;
            box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3) !important;
            transition: all 0.2s ease !important;
        }
        
        button[data-testid="stFormSubmitButton"]:hover {
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
            box-shadow: 0 6px 8px -1px rgba(59, 130, 246, 0.4) !important;
            transform: translateY(-1px) !important;
        }
    </style>
    
    <div class="login-container">
        <div style="max-width: 480px; margin: 0 auto;">
            <!-- Logo -->
            <div style="background: linear-gradient(135deg, #334155 0%, #1e293b 100%); border: 1px solid #475569; padding: 48px 40px; text-align: center; margin-bottom: 32px; border-radius: 16px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.3);">
                <div style="width: 80px; height: 80px; background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); border-radius: 20px; display: flex; align-items: center; justify-content: center; margin: 0 auto 24px auto; box-shadow: 0 10px 15px -3px rgba(59, 130, 246, 0.4);">
                    <span style="font-size: 2.5rem;">🛡️</span>
                </div>
                <h1 style="font-size: 2.5rem; margin: 0; font-weight: 800; letter-spacing: -1px; color: #f8fafc;">PII Shield</h1>
                <p style="font-size: 0.95rem; margin: 12px 0 0 0; color: #94a3b8; font-weight: 500;">Secure Detection & Sanitization</p>
            </div>
    """, unsafe_allow_html=True)
    
    # Login Form
    with st.form("login_form"):
        st.markdown("<h3 style='text-align: center; color: #f8fafc; font-weight: 600; margin-bottom: 28px; font-size: 1.25rem;'>Welcome Back</h3>", unsafe_allow_html=True)
        username = st.text_input("Username", placeholder="Enter your username")
        password = st.text_input("Password", type="password", placeholder="Enter your password")
        submit = st.form_submit_button("Sign In")
        
        if submit:
            if login(username, password):
                st.success("✓ Access Granted")
                st.rerun()
            else:
                st.error("✗ Invalid credentials. Please try again.")
    
    # Default credentials note
    st.markdown("""
        <div style="background: rgba(51, 65, 85, 0.5); border: 1px solid #475569; border-radius: 12px; padding: 16px; margin-top: 24px; text-align: center;">
            <p style="color: #94a3b8; font-size: 0.85rem; margin: 0;">
                <strong style="color: #60a5fa;">Demo Credentials:</strong> username: admin | password: admin123
            </p>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==================== POST-LOGIN: MODERN FRIENDLY THEME ====================

else:
    # MODERN UI AFTER LOGIN
    
    # ==================== Interactive Sidebar with AI Chatbot ====================
    with st.sidebar:
        # Logo
        st.markdown("""
        <div style="text-align: center; padding: 20px 0; border-bottom: 1px solid rgba(148, 163, 184, 0.2); margin-bottom: 20px;">
            <h2 style="margin: 0; font-size: 1.8rem; font-weight: 800; background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;">🛡️ PII Shield</h2>
            <p style="margin: 4px 0 0 0; font-size: 0.75rem; color: #94a3b8; letter-spacing: 2px;">SECURE & SMART</p>
        </div>
        """, unsafe_allow_html=True)
        
        # User Profile Card
        role_color = "#ef4444" if st.session_state.user['role'] == 'admin' else "#06b6d4"
        role_icon = "👑" if st.session_state.user['role'] == 'admin' else "👤"
        
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, rgba(6, 182, 212, 0.1) 0%, rgba(59, 130, 246, 0.1) 100%); 
                    border: 1px solid rgba(6, 182, 212, 0.2); border-radius: 12px; padding: 16px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 12px;">
                <div style="width: 44px; height: 44px; background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); 
                            border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.5rem;">
                    {role_icon}
                </div>
                <div>
                    <p style="margin: 0; font-weight: 600; color: #f8fafc;">{st.session_state.user['username']}</p>
                    <span style="background: {role_color}; color: white; padding: 2px 10px; border-radius: 10px; 
                                font-size: 0.65rem; font-weight: 700; letter-spacing: 1px;">
                        {st.session_state.user['role'].upper()}
                    </span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        # Navigation
        st.markdown("<p style='font-size: 0.7rem; color: #94a3b8; letter-spacing: 2px; margin-bottom: 12px;'>NAVIGATION</p>", unsafe_allow_html=True)
        
        nav_items = [
            ("DASHBOARD", "📊", "Dashboard"),
            ("ANALYZER", "🔍", "Text Analyzer"),
            ("AI_ASSISTANT", "🤖", "AI Assistant"),
            ("FILES", "📁", "Files")
        ]
        
        if st.session_state.user['role'] == 'admin':
            nav_items.extend([
                ("IMAGE_ANALYZER", "🖼️", "Image Analyzer"),
                ("UPLOAD", "⬆️", "Upload"),
                ("ANALYTICS", "📈", "Analytics"),
                ("USERS", "👥", "Users"),
                ("AUDIT", "📋", "Audit Logs")
            ])
        
        for label, icon, tooltip in nav_items:
            is_active = st.session_state.page == label
            btn_style = "primary" if is_active else "secondary"
            if st.button(f"{icon} {label}", key=f"nav_{label}", use_container_width=True, 
                        help=f"Go to {tooltip}"):
                st.session_state.page = label
                st.rerun()
        
        st.divider()
        
        # Logout
        if st.button("🚪 Logout", use_container_width=True):
            logout()
    
    
    # ==================== PAGE CONTENT ====================
    page = st.session_state.page
    
    # Dashboard Page
    if page == "DASHBOARD":
        st.markdown("""
        <div class="page-header">
            <h1>📊 Dashboard</h1>
            <p>Overview of your PII detection activity and system metrics</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.user['role'] == 'admin':
            response = requests.get(f"{API_URL}/admin/stats", headers=get_headers())
            if response.status_code == 200:
                stats = response.json()
                
                # Metrics
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.markdown(f"""
                    <div class="metric-card">
                        <p class="metric-value">{stats['users']['total']}</p>
                        <p class="metric-label">Total Users</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    st.markdown(f"""
                    <div class="metric-card warning">
                        <p class="metric-value">{stats['files']['total']}</p>
                        <p class="metric-label">Files Processed</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col3:
                    st.markdown(f"""
                    <div class="metric-card success">
                        <p class="metric-value">{stats['pii_stats']['total_entities_detected']}</p>
                        <p class="metric-label">Entities Detected</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col4:
                    rate = (stats['files']['completed'] / stats['files']['total'] * 100) if stats['files']['total'] > 0 else 0
                    st.markdown(f"""
                    <div class="metric-card danger">
                        <p class="metric-value">{rate:.0f}%</p>
                        <p class="metric-label">Completion Rate</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("<br>", unsafe_allow_html=True)
                
                # Charts
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("<h3 style='color: #f8fafc; margin-bottom: 16px;'>📁 File Status</h3>", unsafe_allow_html=True)
                    file_data = {
                        'Status': ['Completed', 'Pending', 'Processing', 'Failed'],
                        'Count': [
                            stats['files']['completed'],
                            stats['files']['pending'],
                            stats['files']['processing'],
                            stats['files']['failed']
                        ]
                    }
                    colors = ['#10b981', '#f59e0b', '#3b82f6', '#ef4444']
                    fig = px.pie(file_data, values='Count', names='Status', color_discrete_sequence=colors)
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='#f8fafc',
                        showlegend=True,
                        legend=dict(orientation="h", yanchor="bottom", y=-0.1)
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("<h3 style='color: #f8fafc; margin-bottom: 16px;'>🏷️ Top Entities</h3>", unsafe_allow_html=True)
                    if stats['pii_stats']['top_entity_types']:
                        entities = [e[0] for e in stats['pii_stats']['top_entity_types'][:6]]
                        counts = [e[1] for e in stats['pii_stats']['top_entity_types'][:6]]
                        fig = px.bar(x=entities, y=counts, color_discrete_sequence=['#06b6d4'])
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='#f8fafc',
                            xaxis_title="",
                            yaxis_title="Count"
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No data available yet")
            else:
                st.error("Failed to fetch statistics")
        else:
            # Standard user welcome with security verification
            st.markdown("""
            <div class="welcome-card">
                <h2 style="margin: 0 0 8px 0; color: #f8fafc;">👋 Welcome to PII Shield!</h2>
                <p style="color: #94a3b8; margin: 0;">Your personal PII detection and sanitization assistant</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Security Verification Section (reCAPTCHA only)
            st.markdown("<h3 style='margin-top: 32px; color: #f8fafc;'>🔐 Security Verification</h3>", unsafe_allow_html=True)
            
            with st.container():
                st.markdown("""
                <div class="security-card">
                    <h4 style="color: #06b6d4; margin: 0 0 12px 0;">🛡️ Google reCAPTCHA</h4>
                    <p style="color: #94a3b8; font-size: 0.85rem; margin: 0 0 12px 0;">
                        Verify you're human to access secure features
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # reCAPTCHA site key input (for demo purposes)
                recaptcha_token = st.text_input(
                    "reCAPTCHA Token", 
                    placeholder="Enter reCAPTCHA token (demo: type 'demo')",
                    type="password",
                    key="recaptcha_input"
                )
                
                if st.button("✅ Verify reCAPTCHA", use_container_width=True):
                    if recaptcha_token:
                        with st.spinner("Verifying..."):
                            response = requests.post(
                                f"{API_URL}/auth/recaptcha/verify",
                                json={"token": recaptcha_token},
                                headers=get_headers()
                            )
                            if response.status_code == 200:
                                st.session_state.recaptcha_verified = True
                                st.success("✅ reCAPTCHA verified!")
                            else:
                                st.error("❌ reCAPTCHA verification failed")
                    else:
                        st.warning("Please enter a token")
            
            # File Downloads Section
            # Analyzed Images Section
            st.markdown("<h3 style='margin-top: 32px; color: #f8fafc;'>🖼️ Analyzed Images</h3>", unsafe_allow_html=True)
            
            with st.container():
                st.markdown("""
                <div style="background: rgba(51, 65, 85, 0.3); border: 2px dashed rgba(148, 163, 184, 0.3); 
                            border-radius: 16px; padding: 30px; text-align: center;">
                    <div style="font-size: 3rem; margin-bottom: 12px;">🖼️</div>
                    <h4 style="color: #f8fafc; margin: 0 0 8px 0;">Image Analysis History</h4>
                    <p style="color: #94a3b8; margin: 0 0 16px 0; font-size: 0.9rem;">
                        View your previously analyzed images and their PII detection results
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # Display analyzed images from session state
                if 'analyzed_images' in st.session_state and st.session_state.analyzed_images:
                    st.markdown("<h4 style='color: #f8fafc; margin: 16px 0 12px 0;'>📊 Recent Analyses</h4>", unsafe_allow_html=True)
                    
                    for idx, img_data in enumerate(st.session_state.analyzed_images[-5:]):  # Show last 5
                        with st.expander(f"🖼️ {img_data['filename']} - {img_data['timestamp']}"):
                            col1, col2 = st.columns(2)
                            with col1:
                                st.image(img_data['image'], use_container_width=True)
                            with col2:
                                st.markdown(f"""
                                <div style="background: rgba(6, 182, 212, 0.1); border-radius: 12px; padding: 16px;">
                                    <p style="color: #06b6d4; margin: 0 0 8px 0;"><strong>Entities Found:</strong> {img_data['entity_count']}</p>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.85rem;">{img_data['summary']}</p>
                                </div>
                                """, unsafe_allow_html=True)
                else:
                    st.info("📭 No analyzed images yet. Upload images in the Text Analyzer to see them here.")
            
            # File Downloads Section
            st.markdown("<h3 style='margin-top: 32px; color: #f8fafc;'>📥 Download Center</h3>", unsafe_allow_html=True)
            
            # Check if security verification is complete (reCAPTCHA only)
            security_verified = st.session_state.get('recaptcha_verified', False)
            
            # Fetch available files from backend
            @st.cache_data(ttl=300)
            def fetch_public_files():
                try:
                    response = requests.get(f"{API_URL}/files/public/list", headers=get_headers())
                    if response.status_code == 200:
                        return response.json().get('files', [])
                    return []
                except:
                    return []
            
            # Fetch download history
            def fetch_download_history():
                try:
                    response = requests.get(f"{API_URL}/files/downloads/history", headers=get_headers())
                    if response.status_code == 200:
                        return response.json()
                    return None
                except:
                    return None
            
            # Download history expander
            with st.expander("📜 View Download History", expanded=False):
                history = fetch_download_history()
                if history and history.get('downloads'):
                    st.write(f"**Total Downloads:** {history['total_downloads']}")
                    for download in history['downloads'][:10]:  # Show last 10
                        st.markdown(f"""
                        <div style="padding: 8px; background: rgba(51, 65, 85, 0.4); border-radius: 8px; margin: 4px 0;">
                            <span style="color: #06b6d4;">⬇️ {download['filename']}</span>
                            <span style="color: #94a3b8; font-size: 0.8rem;"> - {download['downloaded_at'][:10]}</span>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No download history yet")
            
            if security_verified:
                st.success("🔓 Security verification complete! You can now download files.")
                
                # Get real files from backend
                public_files = fetch_public_files()
                
                if public_files:
                    cols = st.columns(3)
                    for idx, file_info in enumerate(public_files):
                        with cols[idx % 3]:
                            st.markdown(f"""
                            <div class="download-card">
                                <div style="font-size: 2.5rem; margin-bottom: 8px;">{file_info['icon']}</div>
                                <h5 style="margin: 0 0 8px 0; color: #f8fafc;">{file_info['filename']}</h5>
                                <p style="color: #94a3b8; font-size: 0.8rem; margin: 0 0 4px 0;">{file_info['description']}</p>
                                <p style="color: #06b6d4; font-size: 0.75rem; margin: 0;">📦 {file_info['size']} • {file_info['type']}</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            # Preview button
                            if st.button(f"👁️ Preview", key=f"preview_{file_info['id']}", use_container_width=True):
                                with st.spinner("Loading preview..."):
                                    preview_resp = requests.get(
                                        f"{API_URL}/files/public/{file_info['id']}/preview",
                                        headers=get_headers()
                                    )
                                    if preview_resp.status_code == 200:
                                        preview_data = preview_resp.json()
                                        st.markdown(f"""
                                        <div style="background: rgba(6, 182, 212, 0.1); border: 1px solid rgba(6, 182, 212, 0.3); border-radius: 12px; padding: 16px; margin: 8px 0;">
                                            <h4 style="color: #06b6d4; margin: 0 0 8px 0;">👁️ Preview: {preview_data['filename']}</h4>
                                            <pre style="color: #f8fafc; background: rgba(0,0,0,0.3); padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 0.85rem;">{preview_data['preview']}</pre>
                                            <p style="color: #94a3b8; font-size: 0.75rem; margin: 8px 0 0 0;">Size: {preview_data['size']}</p>
                                        </div>
                                        """, unsafe_allow_html=True)
                                    else:
                                        st.error("Failed to load preview")
                            
                            # Download button - fetches real file from backend
                            if st.button(f"⬇️ Download", key=f"download_{file_info['id']}", use_container_width=True):
                                with st.spinner("Downloading..."):
                                    download_resp = requests.get(
                                        f"{API_URL}/files/public/{file_info['id']}/download",
                                        headers=get_headers()
                                    )
                                    if download_resp.status_code == 200:
                                        # Trigger browser download
                                        st.download_button(
                                            label=f"💾 Save {file_info['filename']}",
                                            data=download_resp.content,
                                            file_name=file_info['filename'],
                                            mime="application/octet-stream",
                                            use_container_width=True,
                                            key=f"save_{file_info['id']}"
                                        )
                                        st.success(f"✅ {file_info['filename']} ready!")
                                    else:
                                        st.error("Download failed")
                else:
                    st.warning("Could not load file list. Please try again later.")
            else:
                st.info("🔒 Please complete both reCAPTCHA and OTP verification to access downloads.")
                
                # Show locked files preview
                public_files = fetch_public_files()
                if public_files:
                    cols = st.columns(3)
                    for idx, file_info in enumerate(public_files[:3]):
                        with cols[idx]:
                            st.markdown(f"""
                            <div class="download-card locked">
                                <div style="font-size: 2.5rem; margin-bottom: 8px;">{file_info['icon']}</div>
                                <h5 style="margin: 0; color: #f8fafc;">{file_info['filename']}</h5>
                                <p style="color: #94a3b8; font-size: 0.8rem;">🔒 Locked</p>
                            </div>
                            """, unsafe_allow_html=True)
            
            st.markdown("<h3 style='margin-top: 32px; color: #f8fafc;'>✨ What you can do</h3>", unsafe_allow_html=True)
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                <div class="app-card" style="text-align: center;">
                    <div style="font-size: 3rem; margin-bottom: 12px;">🔍</div>
                    <h4 style="margin: 0 0 8px 0; color: #f8fafc;">Text Analyzer</h4>
                    <p style="color: #94a3b8; font-size: 0.9rem; margin: 0;">Paste any text to detect and sanitize PII instantly</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div class="app-card" style="text-align: center;">
                    <div style="font-size: 3rem; margin-bottom: 12px;">📁</div>
                    <h4 style="margin: 0 0 8px 0; color: #f8fafc;">Files</h4>
                    <p style="color: #94a3b8; font-size: 0.9rem; margin: 0;">Browse and download sanitized files</p>
                </div>
                """, unsafe_allow_html=True)
    
    
    # Analyzer Page
    elif page == "ANALYZER":
        st.markdown("""
        <div class="page-header">
            <h1>🔍 Text Analyzer</h1>
            <p>Detect and sanitize PII in your text with AI-powered analysis</p>
        </div>
        """, unsafe_allow_html=True)
        
        if not st.session_state.entity_colors:
            fetch_entity_colors()
        
        tab1, tab2, tab3 = st.tabs(["✨ Single Analysis", "🔄 Compare Modes", "📊 Batch Processing"])
        
        with tab1:
            col1, col2 = st.columns([1, 1])
            
            with col1:
                st.markdown("<h3 style='color: #f8fafc; margin-bottom: 12px;'>Input Text</h3>", unsafe_allow_html=True)
                input_text = st.text_area(
                    "Enter text",
                    height=300,
                    placeholder="Paste your text here... Example:\nMy name is John Doe and my email is john@example.com",
                    label_visibility="collapsed"
                )
                
                mode = st.selectbox(
                    "Sanitization Mode",
                    [("mask", "🔒 Mask - Partial hide"), 
                     ("redact", "🚫 Redact - Full hide"),
                     ("tokenize", "🎫 Tokenize - Replace with tokens")],
                    format_func=lambda x: x[1]
                )
                
                analyze_btn = st.button("🔍 Analyze Text", use_container_width=True)
            
            with col2:
                st.markdown("<h3 style='color: #f8fafc; margin-bottom: 12px;'>Results</h3>", unsafe_allow_html=True)
                
                if analyze_btn and input_text:
                    with st.spinner("Analyzing..."):
                        response = requests.post(
                            f"{API_URL}/analysis/text",
                            json={"text": input_text, "mode": mode[0]},
                            headers=get_headers()
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            
                            if result['entity_counts']:
                                st.markdown("<p style='color: #06b6d4; font-weight: 600; margin-bottom: 12px;'>🎯 Detected Entities:</p>", unsafe_allow_html=True)
                                cols = st.columns(3)
                                idx = 0
                                for entity, count in result['entity_counts'].items():
                                    with cols[idx % 3]:
                                        color = get_entity_color(entity)
                                        st.markdown(f"""
                                        <div style="background: linear-gradient(135deg, {color}20 0%, {color}40 100%); 
                                                    border: 1px solid {color}; border-radius: 12px; 
                                                    padding: 12px; text-align: center; margin: 6px 0;">
                                            <p style="color: {color}; font-size: 0.75rem; margin: 0; font-weight: 600;">{entity}</p>
                                            <p style="color: #f8fafc; font-size: 1.5rem; margin: 4px 0 0 0; font-weight: 700;">{count}</p>
                                        </div>
                                        """, unsafe_allow_html=True)
                                    idx += 1
                            else:
                                st.success("✅ No PII detected in the text!")
                            
                            st.markdown("<p style='color: #06b6d4; font-weight: 600; margin-top: 20px;'>📝 Sanitized Output:</p>", unsafe_allow_html=True)
                            
                            # Format sanitized output as plaintext document
                            sanitized = result['sanitized_text']
                            # Also get original to show all fields
                            original_lines = input_text.split('\n')
                            
                            # Build a mapping of detected PII for quick lookup
                            pii_map = {}
                            for det in result.get('detections', []):
                                pii_map[det['text']] = det.get('masked_text', det['text'])
                            
                            # Format with proper alignment - show ALL fields
                            formatted_doc = "┌─────────────────────────────────────┐\n"
                            formatted_doc += "│        Sanitized Document           │\n"
                            formatted_doc += "├─────────────────────────────────────┤\n"
                            
                            for line in original_lines:
                                line = line.strip()
                                if not line:
                                    continue
                                if ':' in line:
                                    parts = line.split(':', 1)
                                    label = parts[0].strip()
                                    original_value = parts[1].strip() if len(parts) > 1 else ''
                                    
                                    # Check if this value has a masked version
                                    masked_value = original_value
                                    for original_text, masked_text in pii_map.items():
                                        if original_text in original_value:
                                            masked_value = original_value.replace(original_text, masked_text)
                                            break
                                    
                                    # Pad to fit in box
                                    formatted_doc += f"│ {label + ':':<12} {masked_value:<28} │\n"
                                else:
                                    formatted_doc += f"│ {line:<38} │\n"
                            
                            formatted_doc += "└─────────────────────────────────────┘"
                            
                            st.code(formatted_doc, language="plaintext")
                            
                            # Button to generate image
                            if st.button("🖼️ Generate Image", use_container_width=True, key="gen_img_text"):
                                with st.spinner("Generating image..."):
                                    img_response = requests.post(
                                        f"{API_URL}/analysis/generate-image",
                                        json={"text": input_text, "mode": mode[0]},
                                        headers=get_headers()
                                    )
                                    if img_response.status_code == 200:
                                        st.markdown("<h4 style='color: #f8fafc; margin-top: 16px;'>📄 Generated Document:</h4>", unsafe_allow_html=True)
                                        st.image(img_response.content, use_container_width=True)
                                        st.download_button(
                                            label="⬇️ Download Image",
                                            data=img_response.content,
                                            file_name="sanitized_document.png",
                                            mime="image/png",
                                            use_container_width=True
                                        )
                                    else:
                                        st.error("Failed to generate image")
                            
                            if result['detections']:
                                with st.expander("🔍 View Detailed Detections"):
                                    # Create table header
                                    st.markdown("""
                                    <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
                                        <thead>
                                            <tr style="background: rgba(51, 65, 85, 0.8);">
                                                <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">PII Type</th>
                                                <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">Before</th>
                                                <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">After (Mask Mode)</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                    """, unsafe_allow_html=True)
                                    
                                    # Add table rows
                                    for det in result['detections']:
                                        color = get_entity_color(det['entity_type'])
                                        st.markdown(f"""
                                            <tr style="background: rgba(51, 65, 85, 0.4); border-bottom: 1px solid rgba(71, 85, 105, 0.5);">
                                                <td style="padding: 12px; color: {color}; font-weight: 600;">{det['entity_type']}</td>
                                                <td style="padding: 12px; color: #f8fafc; font-family: monospace;">{det['text']}</td>
                                                <td style="padding: 12px; color: #f8fafc; font-family: monospace; background: rgba(6, 182, 212, 0.1);">{det.get('masked_text', '***')}</td>
                                            </tr>
                                        """, unsafe_allow_html=True)
                                    
                                    st.markdown("</tbody></table>", unsafe_allow_html=True)
                        else:
                            st.error("Failed to analyze text")
                else:
                    st.info("Enter text and click 'Analyze Text' to see results")
        
        with tab2:
            st.markdown("<h3 style='color: #f8fafc; margin-bottom: 12px;'>Compare All Sanitization Modes</h3>", unsafe_allow_html=True)
            
            compare_text = st.text_area(
                "Enter text to compare",
                height=150,
                placeholder="Enter text to see how different sanitization modes work...",
                key="compare_input"
            )
            
            if st.button("🔄 Compare Modes", use_container_width=True) and compare_text:
                with st.spinner("Comparing modes..."):
                    response = requests.post(
                        f"{API_URL}/analysis/compare",
                        json={"text": compare_text},
                        headers=get_headers()
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        versions = [
                            ("📝 Original", result['original_text'], "#94a3b8"),
                            ("🔒 Mask", result['mask_version'], "#3b82f6"),
                            ("🚫 Redact", result['redact_version'], "#ef4444"),
                            ("🎫 Tokenize", result['tokenize_version'], "#10b981")
                        ]
                        
                        for col, (label, text, color) in zip([col1, col2, col3, col4], versions):
                            with col:
                                st.markdown(f"""
                                <div style="background: rgba(51, 65, 85, 0.4); border: 2px solid {color}; 
                                            border-radius: 12px; padding: 16px; height: 100%;">
                                    <p style="color: {color}; font-weight: 700; margin: 0; font-size: 0.9rem;">{label}</p>
                                    <hr style="border-color: rgba(148, 163, 184, 0.2); margin: 12px 0;">
                                </div>
                                """, unsafe_allow_html=True)
                                st.code(text, language="text")
                        
                        if result['entity_counts']:
                            st.markdown("<p style='color: #f8fafc; margin-top: 20px;'>📊 Entities Detected:</p>", unsafe_allow_html=True)
                            for entity, count in result['entity_counts'].items():
                                color = get_entity_color(entity)
                                st.markdown(f"""
                                <span style="background: {color}; color: white; padding: 6px 14px; 
                                            border-radius: 20px; font-size: 0.8rem; font-weight: 600; margin: 4px;">
                                    {entity}: {count}
                                </span>
                                """, unsafe_allow_html=True)
                    else:
                        st.error("Failed to compare modes")
        
        with tab3:
            st.markdown("<h3 style='color: #f8fafc; margin-bottom: 12px;'>Batch Analysis</h3>", unsafe_allow_html=True)
            st.info("Enter multiple texts (one per line) to analyze them all at once")
            
            batch_text = st.text_area(
                "Enter texts",
                height=200,
                placeholder="Text 1 with PII...\nText 2 with PII...\nText 3 with PII...",
                key="batch_input"
            )
            
            batch_mode = st.selectbox(
                "Mode",
                [("mask", "🔒 Mask"), ("redact", "🚫 Redact"), ("tokenize", "🎫 Tokenize")],
                format_func=lambda x: x[1],
                key="batch_mode"
            )
            
            if st.button("📊 Analyze Batch", use_container_width=True) and batch_text:
                texts = [t.strip() for t in batch_text.split('\n') if t.strip()]
                
                with st.spinner(f"Analyzing {len(texts)} texts..."):
                    response = requests.post(
                        f"{API_URL}/analysis/batch",
                        json={"texts": texts, "mode": batch_mode[0]},
                        headers=get_headers()
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); 
                                    border-radius: 16px; padding: 24px; margin: 20px 0; color: white;">
                            <h4 style="margin: 0 0 16px 0;">📈 Batch Summary</h4>
                            <div style="display: flex; justify-content: space-around;">
                                <div style="text-align: center;">
                                    <p style="font-size: 2rem; font-weight: 700; margin: 0;">{result['summary']['total_texts']}</p>
                                    <p style="font-size: 0.8rem; opacity: 0.9; margin: 4px 0 0 0;">Texts</p>
                                </div>
                                <div style="text-align: center;">
                                    <p style="font-size: 2rem; font-weight: 700; margin: 0;">{result['summary']['total_entities_detected']}</p>
                                    <p style="font-size: 0.8rem; opacity: 0.9; margin: 4px 0 0 0;">Entities</p>
                                </div>
                                <div style="text-align: center;">
                                    <p style="font-size: 2rem; font-weight: 700; margin: 0;">{result['summary']['average_entities_per_text']:.1f}</p>
                                    <p style="font-size: 0.8rem; opacity: 0.9; margin: 4px 0 0 0;">Avg/Text</p>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        for i, res in enumerate(result['results'], 1):
                            with st.expander(f"📄 Text {i} - {res['total_entities']} entities"):
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.markdown("<p style='color: #94a3b8;'>Original:</p>", unsafe_allow_html=True)
                                    st.code(res['original_text'][:200] + "..." if len(res['original_text']) > 200 else res['original_text'], language="text")
                                with col2:
                                    st.markdown("<p style='color: #94a3b8;'>Sanitized:</p>", unsafe_allow_html=True)
                                    st.code(res['sanitized_text'][:200] + "..." if len(res['sanitized_text']) > 200 else res['sanitized_text'], language="text")
                    else:
                        st.error("Failed to analyze batch")
    
    
    # AI Assistant Page
    elif page == "AI_ASSISTANT":
        st.markdown("""
        <div class="page-header">
            <h1>🤖 AI Assistant</h1>
            <p>Your intelligent guide for PII detection and sanitization</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Chat Container
        st.markdown("""
        <div style="background: linear-gradient(135deg, rgba(51, 65, 85, 0.4) 0%, rgba(30, 41, 59, 0.6) 100%); 
                    border: 1px solid rgba(148, 163, 184, 0.2); border-radius: 20px; padding: 24px; margin-bottom: 20px;">
            <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 20px; padding-bottom: 16px; border-bottom: 1px solid rgba(148, 163, 184, 0.2);">
                <div style="width: 50px; height: 50px; background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); 
                            border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 1.8rem;">
                    🤖
                </div>
                <div>
                    <h3 style="margin: 0; color: #f8fafc;">PII Shield AI</h3>
                    <div style="display: flex; align-items: center; gap: 6px;">
                        <div style="width: 8px; height: 8px; background: #10b981; border-radius: 50%;"></div>
                        <span style="color: #10b981; font-size: 0.85rem;">Online</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
        
        # Chat Messages Display
        chat_container = st.container()
        with chat_container:
            if not st.session_state.chat_history:
                st.markdown("""
                <div style="text-align: center; padding: 60px 20px; color: #94a3b8;">
                    <div style="font-size: 4rem; margin-bottom: 16px;">👋</div>
                    <h3 style="color: #f8fafc; margin: 0 0 8px 0;">Welcome! I'm your AI assistant.</h3>
                    <p style="margin: 0; font-size: 1rem;">Ask me anything about PII detection, sanitization modes, or how to use the system.</p>
                </div>
                """, unsafe_allow_html=True)
            else:
                for msg in st.session_state.chat_history:
                    if msg["role"] == "user":
                        st.markdown(f"""
                        <div style="display: flex; justify-content: flex-end; margin: 12px 0;">
                            <div style="background: linear-gradient(135deg, #06b6d4 0%, #3b82f6 100%); 
                                        color: white; padding: 12px 18px; border-radius: 18px 18px 4px 18px; 
                                        max-width: 70%; word-wrap: break-word;">
                                {msg['content']}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    else:
                        st.markdown(f"""
                        <div style="display: flex; justify-content: flex-start; margin: 12px 0;">
                            <div style="background: rgba(51, 65, 85, 0.6); border: 1px solid rgba(148, 163, 184, 0.3);
                                        color: #f8fafc; padding: 12px 18px; border-radius: 18px 18px 18px 4px; 
                                        max-width: 70%; word-wrap: break-word;">
                                {msg['content']}
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Quick Questions
        st.markdown("<h4 style='color: #f8fafc; margin: 24px 0 12px 0;'>💡 Quick Questions</h4>", unsafe_allow_html=True)
        
        quick_questions = [
            ("What is PII?", "🔍", "Learn about Personally Identifiable Information"),
            ("Sanitize modes", "🛡️", "Understand Mask, Redact, and Tokenize"),
            ("Supported file types", "📁", "See which files can be processed"),
            ("How to analyze text", "📝", "Step-by-step text analysis guide"),
            ("Entity types", "🏷️", "Discover what PII entities we detect"),
            ("Best practices", "⭐", "Tips for effective PII protection")
        ]
        
        q_cols = st.columns(3)
        for i, (question, icon, help) in enumerate(quick_questions):
            with q_cols[i % 3]:
                if st.button(f"{icon} {question}", key=f"qa_page_{i}", use_container_width=True, help=help):
                    add_message("user", question)
                    with st.spinner("Thinking..."):
                        response = send_chat_message(question)
                        add_message("assistant", response["response"])
                    st.rerun()
        
        # Chat Input
        st.markdown("<div style='margin-top: 24px;'></div>", unsafe_allow_html=True)
        with st.form("chat_page_form", clear_on_submit=True):
            chat_input = st.text_input("Ask me anything about PII detection...", 
                                      key="chat_page_input",
                                      label_visibility="collapsed",
                                      placeholder="Type your question here...")
            
            col1, col2 = st.columns([5, 1])
            with col2:
                submit_chat = st.form_submit_button("Send →", use_container_width=True)
            
            if submit_chat and chat_input.strip():
                add_message("user", chat_input.strip())
                with st.spinner("Thinking..."):
                    response = send_chat_message(chat_input.strip())
                    add_message("assistant", response["response"])
                st.rerun()
        
        # Clear Chat Button
        if st.session_state.chat_history:
            if st.button("🗑️ Clear Conversation", use_container_width=True):
                clear_chat()
                st.rerun()
    
    
    # Image Analyzer Page (Admin Only)
    elif page == "IMAGE_ANALYZER" and st.session_state.user['role'] == 'admin':
        st.markdown("""
        <div class="page-header">
            <h1>🖼️ Image Analyzer</h1>
            <p>Detect PII in images using OCR and AI-powered analysis (Admin Only)</p>
        </div>
        """, unsafe_allow_html=True)
        
        # Supported formats info
        st.markdown("""
        <div style="background: rgba(6, 182, 212, 0.1); border: 1px solid rgba(6, 182, 212, 0.3); 
                    border-radius: 12px; padding: 16px; margin-bottom: 24px;">
            <p style="color: #06b6d4; margin: 0; font-size: 0.9rem;">
                📷 <strong>Supported Formats:</strong> JPG, JPEG, PNG, BMP, TIFF, GIF, WEBP | 
                <strong>Max Size:</strong> 10MB
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Image Upload
        uploaded_image = st.file_uploader(
            "Upload an image to analyze",
            type=['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'tif', 'gif', 'webp'],
            help="Upload an image containing text (documents, screenshots, photos, etc.)"
        )
        
        if uploaded_image:
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("<h4 style='color: #f8fafc; margin-bottom: 12px;'>📤 Uploaded Image</h4>", unsafe_allow_html=True)
                st.image(uploaded_image, use_container_width=True)
                
                # Analyze button
                if st.button("🔍 Analyze Image for PII", use_container_width=True, type="primary"):
                    with st.spinner("Processing image with OCR..."):
                        # Reset file pointer
                        uploaded_image.seek(0)
                        
                        files = {"file": (uploaded_image.name, uploaded_image.getvalue(), uploaded_image.type)}
                        
                        try:
                            response = requests.post(
                                f"{API_URL}/analysis/image",
                                files=files,
                                headers={"Authorization": f"Bearer {st.session_state.token}"}
                            )
                            
                            if response.status_code == 200:
                                result = response.json()
                                st.session_state.image_analysis_result = result
                                
                                # Store in analyzed images history
                                if 'analyzed_images' not in st.session_state:
                                    st.session_state.analyzed_images = []
                                
                                st.session_state.analyzed_images.append({
                                    'filename': uploaded_image.name,
                                    'image': uploaded_image.getvalue(),
                                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M'),
                                    'entity_count': result['total_entities'],
                                    'summary': f"{', '.join(list(result['entity_counts'].keys())[:3])}..." if result['entity_counts'] else "No PII detected"
                                })
                                
                                st.success(f"✅ Analysis complete! Found {result['total_entities']} PII entities.")
                            else:
                                st.error(f"❌ Analysis failed: {response.json().get('detail', 'Unknown error')}")
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
            
            with col2:
                if 'image_analysis_result' in st.session_state and st.session_state.image_analysis_result:
                    result = st.session_state.image_analysis_result
                    
                    st.markdown("<h4 style='color: #f8fafc; margin-bottom: 12px;'>📊 Analysis Results</h4>", unsafe_allow_html=True)
                    
                    # Summary card
                    st.markdown(f"""
                    <div style="background: linear-gradient(135deg, rgba(6, 182, 212, 0.2) 0%, rgba(59, 130, 246, 0.2) 100%); 
                                border: 1px solid rgba(6, 182, 212, 0.3); border-radius: 16px; padding: 20px; margin-bottom: 20px;">
                        <div style="display: flex; justify-content: space-around; text-align: center;">
                            <div>
                                <p style="font-size: 2rem; font-weight: 700; color: #06b6d4; margin: 0;">{result['total_entities']}</p>
                                <p style="color: #94a3b8; font-size: 0.8rem; margin: 4px 0 0 0;">PII Entities</p>
                            </div>
                            <div>
                                <p style="font-size: 2rem; font-weight: 700; color: #3b82f6; margin: 0;">{len(result['entity_counts'])}</p>
                                <p style="color: #94a3b8; font-size: 0.8rem; margin: 4px 0 0 0;">Entity Types</p>
                            </div>
                            <div>
                                <p style="font-size: 2rem; font-weight: 700; color: #10b981; margin: 0;">{result.get('text_boxes_found', 0)}</p>
                                <p style="color: #94a3b8; font-size: 0.8rem; margin: 4px 0 0 0;">Text Regions</p>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Entity counts
                    if result['entity_counts']:
                        st.markdown("<h5 style='color: #f8fafc; margin: 16px 0 12px 0;'>🏷️ Detected Entity Types</h5>", unsafe_allow_html=True)
                        
                        entity_cols = st.columns(3)
                        idx = 0
                        for entity, count in result['entity_counts'].items():
                            color = get_entity_color(entity)
                            with entity_cols[idx % 3]:
                                st.markdown(f"""
                                <div style="background: {color}20; border: 1px solid {color}; 
                                            border-radius: 12px; padding: 12px; text-align: center; margin: 6px 0;">
                                    <p style="color: {color}; font-size: 0.75rem; margin: 0; font-weight: 600;">{entity}</p>
                                    <p style="color: #f8fafc; font-size: 1.5rem; margin: 4px 0 0 0; font-weight: 700;">{count}</p>
                                </div>
                                """, unsafe_allow_html=True)
                            idx += 1
                    
                    # Detailed detections
                    if result['detections']:
                        with st.expander("🔍 View Detailed Detections"):
                            # Create table header
                            st.markdown("""
                            <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
                                <thead>
                                    <tr style="background: rgba(51, 65, 85, 0.8);">
                                        <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">PII Type</th>
                                        <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">Before</th>
                                        <th style="padding: 12px; text-align: left; color: #f8fafc; font-weight: 600; border-bottom: 2px solid #475569;">After (Mask Mode)</th>
                                    </tr>
                                </thead>
                                <tbody>
                            """, unsafe_allow_html=True)
                            
                            # Add table rows
                            for det in result['detections']:
                                color = get_entity_color(det['entity_type'])
                                st.markdown(f"""
                                    <tr style="background: rgba(51, 65, 85, 0.4); border-bottom: 1px solid rgba(71, 85, 105, 0.5);">
                                        <td style="padding: 12px; color: {color}; font-weight: 600;">{det['entity_type']}</td>
                                        <td style="padding: 12px; color: #f8fafc; font-family: monospace;">{det['text']}</td>
                                        <td style="padding: 12px; color: #f8fafc; font-family: monospace; background: rgba(6, 182, 212, 0.1);">{det.get('masked_text', '***')}</td>
                                    </tr>
                                """, unsafe_allow_html=True)
                            
                            st.markdown("</tbody></table>", unsafe_allow_html=True)
                    
                    # Extracted text
                    if result.get('extracted_text'):
                        with st.expander("📝 View Extracted Text"):
                            st.code(result['extracted_text'], language="text")
                    
                    # Generate sanitized document from image extractions
                    st.markdown("<div style='margin-top: 16px;'></div>", unsafe_allow_html=True)
                    st.markdown("<p style='color: #06b6d4; font-weight: 600;'>📝 Sanitized Document from Image:</p>", unsafe_allow_html=True)
                    
                    # Build sanitized document from extracted text and detections
                    if result.get('extracted_text'):
                        extracted_lines = result['extracted_text'].split('\n')
                        
                        # Build a mapping of detected PII for quick lookup
                        pii_map = {}
                        for det in result.get('detections', []):
                            pii_map[det['text']] = det.get('masked_text', det['text'])
                        
                        doc_lines = ["┌─────────────────────────────────────┐", "│        Sanitized Document           │", "├─────────────────────────────────────┤"]
                        
                        for line in extracted_lines:
                            line = line.strip()
                            if not line:
                                continue
                            if ':' in line:
                                parts = line.split(':', 1)
                                label = parts[0].strip()
                                original_value = parts[1].strip() if len(parts) > 1 else ''
                                
                                # Apply masking if value matches detected PII
                                masked_value = original_value
                                for original_text, masked_text in pii_map.items():
                                    if original_text in original_value:
                                        masked_value = original_value.replace(original_text, masked_text)
                                        break
                                
                                doc_lines.append(f"│ {label + ':':<12} {masked_value:<28} │")
                            else:
                                doc_lines.append(f"│ {line:<38} │")
                        
                        doc_lines.append("└─────────────────────────────────────┘")
                        formatted_doc = '\n'.join(doc_lines)
                        st.code(formatted_doc, language="plaintext")
                        
                        # Button to generate image from sanitized doc
                        if st.button("🖼️ Generate Document Image", use_container_width=True, key="gen_img_from_detections"):
                            with st.spinner("Generating document image..."):
                                # Build text from detections for image generation
                                doc_text = '\n'.join([f"{det['entity_type']}: {det.get('masked_text', det['text'])}" for det in result['detections']])
                                img_response = requests.post(
                                    f"{API_URL}/analysis/generate-image",
                                    json={"text": doc_text, "mode": "mask"},
                                    headers=get_headers()
                                )
                                if img_response.status_code == 200:
                                    st.markdown("<h4 style='color: #f8fafc; margin-top: 16px;'>📄 Generated Document:</h4>", unsafe_allow_html=True)
                                    st.image(img_response.content, use_container_width=True)
                                    st.download_button(
                                        label="⬇️ Download Image",
                                        data=img_response.content,
                                        file_name="sanitized_document_from_image.png",
                                        mime="image/png",
                                        use_container_width=True
                                    )
                                else:
                                    st.error("Failed to generate image")
                    else:
                        st.info("No PII detected to generate sanitized document")
                else:
                    st.info("👆 Upload an image and click 'Analyze Image for PII' to see results")
        else:
            # Show example/demo section
            st.markdown("""
            <div style="background: rgba(51, 65, 85, 0.3); border: 2px dashed rgba(148, 163, 184, 0.3); 
                        border-radius: 16px; padding: 40px; text-align: center; margin-top: 20px;">
                <div style="font-size: 4rem; margin-bottom: 16px;">🖼️</div>
                <h3 style="color: #f8fafc; margin: 0 0 8px 0;">Image PII Detection</h3>
                <p style="color: #94a3b8; margin: 0 0 20px 0;">
                    Upload images containing text to detect and identify PII entities.<br>
                    Supports documents, screenshots, photos, and scanned images.
                </p>
                <div style="display: flex; justify-content: center; gap: 16px; flex-wrap: wrap;">
                    <span style="background: rgba(255, 107, 107, 0.2); color: #FF6B6B; padding: 8px 16px; 
                                border-radius: 20px; font-size: 0.8rem;">📧 Emails</span>
                    <span style="background: rgba(78, 205, 196, 0.2); color: #4ECDC4; padding: 8px 16px; 
                                border-radius: 20px; font-size: 0.8rem;">📱 Phone Numbers</span>
                    <span style="background: rgba(69, 183, 209, 0.2); color: #45B7D1; padding: 8px 16px; 
                                border-radius: 20px; font-size: 0.8rem;">🆔 Aadhaar</span>
                    <span style="background: rgba(150, 206, 180, 0.2); color: #96CEB4; padding: 8px 16px; 
                                border-radius: 20px; font-size: 0.8rem;">💳 Credit Cards</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    
    # Files Page
    elif page == "FILES":
        st.markdown("""
        <div class="page-header">
            <h1>📁 Files</h1>
            <p>Browse and download your sanitized files</p>
        </div>
        """, unsafe_allow_html=True)
        
        response = requests.get(f"{API_URL}/files/", headers=get_headers())
        
        if response.status_code == 200:
            files = response.json()
            
            if not files:
                st.info("📭 No files available yet")
            else:
                search = st.text_input("🔍 Search files", placeholder="Enter filename...")
                
                filtered_files = files
                if search:
                    filtered_files = [f for f in files if search.lower() in f['original_filename'].lower()]
                
                st.markdown(f"<p style='color: #94a3b8;'>Showing {len(filtered_files)} files</p>", unsafe_allow_html=True)
                
                for file in filtered_files:
                    status_color = "#10b981" if file['status'] == 'completed' else "#f59e0b" if file['status'] == 'processing' else "#ef4444"
                    
                    with st.expander(f"📄 {file['original_filename']}"):
                        st.markdown(f"""
                        <div style="background: rgba(51, 65, 85, 0.4); border-radius: 12px; padding: 16px;">
                            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px;">
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.75rem;">Type</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0; font-weight: 600;">{file['file_type'].upper()}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.75rem;">Size</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0; font-weight: 600;">{file['file_size']:,} bytes</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.75rem;">Status</p>
                                    <p style="color: {status_color}; margin: 4px 0 0 0; font-weight: 600;">● {file['status'].title()}</p>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if file['entity_counts']:
                            st.markdown("<p style='color: #f8fafc; margin-top: 16px;'>🏷️ PII Detected:</p>", unsafe_allow_html=True)
                            cols = st.columns(4)
                            idx = 0
                            for entity, count in file['entity_counts'].items():
                                with cols[idx % 4]:
                                    color = get_entity_color(entity)
                                    st.markdown(f"""
                                    <div style="background: {color}20; border: 1px solid {color}; 
                                                border-radius: 8px; padding: 8px; text-align: center;">
                                        <span style="color: {color}; font-size: 0.7rem; font-weight: 600;">{entity}</span>
                                        <span style="color: #f8fafc; font-size: 1.1rem; font-weight: 700; display: block;">{count}</span>
                                    </div>
                                    """, unsafe_allow_html=True)
                                idx += 1
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            if file['status'] == 'completed':
                                if st.button("⬇️ Download", key=f"dl_{file['id']}", use_container_width=True):
                                    dl_response = requests.get(
                                        f"{API_URL}/files/{file['id']}/download",
                                        headers=get_headers()
                                    )
                                    if dl_response.status_code == 200:
                                        st.download_button(
                                            label="💾 Save File",
                                            data=dl_response.content,
                                            file_name=f"sanitized_{file['original_filename']}",
                                            mime="application/octet-stream",
                                            key=f"save_{file['id']}",
                                            use_container_width=True
                                        )
                        
                        with col2:
                            if st.button("👁️ Preview", key=f"preview_{file['id']}", use_container_width=True):
                                preview_response = requests.get(
                                    f"{API_URL}/files/{file['id']}/preview",
                                    headers=get_headers()
                                )
                                if preview_response.status_code == 200:
                                    preview_data = preview_response.json()
                                    st.text_area("Content", preview_data['content'], height=200, key=f"preview_content_{file['id']}")
                        
                        with col3:
                            if st.session_state.user['role'] == 'admin':
                                if st.button("📥 Original", key=f"orig_{file['id']}", use_container_width=True):
                                    orig_response = requests.get(
                                        f"{API_URL}/files/{file['id']}/original",
                                        headers=get_headers()
                                    )
                                    if orig_response.status_code == 200:
                                        st.download_button(
                                            label="💾 Save Original",
                                            data=orig_response.content,
                                            file_name=file['original_filename'],
                                            mime="application/octet-stream",
                                            key=f"dl_orig_{file['id']}",
                                            use_container_width=True
                                        )
        else:
            st.error("Failed to fetch files")
    
    
    # Upload Page (Admin Only)
    elif page == "UPLOAD" and st.session_state.user['role'] == 'admin':
        st.markdown("""
        <div class="page-header">
            <h1>⬆️ Upload</h1>
            <p>Upload files for PII detection and sanitization</p>
        </div>
        """, unsafe_allow_html=True)
        
        with st.form("upload_form"):
            uploaded_file = st.file_uploader(
                "Choose a file",
                type=['sql', 'pdf', 'docx', 'csv', 'json', 'txt'],
                help="Supported formats: SQL, PDF, DOCX, CSV, JSON, TXT"
            )
            
            mode = st.selectbox(
                "Sanitization Mode",
                [("mask", "🔒 Mask - Partial replacement"),
                 ("redact", "🚫 Redact - Full replacement"),
                 ("tokenize", "🎫 Tokenize - Stable tokens")],
                format_func=lambda x: x[1]
            )
            
            submit = st.form_submit_button("🚀 Upload & Process", use_container_width=True)
            
            if submit and uploaded_file:
                with st.spinner("Processing file..."):
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    data = {"mode": mode[0]}
                    
                    response = requests.post(
                        f"{API_URL}/files/upload",
                        files=files,
                        data=data,
                        headers=get_headers()
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("✅ File processed successfully!")
                        
                        st.markdown(f"""
                        <div style="background: linear-gradient(135deg, #10b981 0%, #059669 100%); 
                                    border-radius: 16px; padding: 24px; margin: 20px 0; color: white;">
                            <h3 style="margin: 0;">📊 Processing Results</h3>
                            <div style="text-align: center; margin-top: 20px;">
                                <p style="font-size: 3rem; font-weight: 700; margin: 0;">{result['total_entities']}</p>
                                <p style="opacity: 0.9; margin: 4px 0 0 0;">Total Entities Found</p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if result['entity_counts']:
                            st.markdown("<h4 style='color: #f8fafc;'>🏷️ Entity Breakdown:</h4>", unsafe_allow_html=True)
                            cols = st.columns(4)
                            idx = 0
                            for entity, count in result['entity_counts'].items():
                                with cols[idx % 4]:
                                    color = get_entity_color(entity)
                                    st.markdown(f"""
                                    <div style="background: {color}20; border: 1px solid {color}; 
                                                border-radius: 8px; padding: 12px; text-align: center;">
                                        <span style="color: {color}; font-weight: 600;">{entity}</span>
                                        <span style="color: #f8fafc; font-size: 1.5rem; font-weight: 700; display: block;">{count}</span>
                                    </div>
                                    """, unsafe_allow_html=True)
                                idx += 1
                    else:
                        st.error(f"❌ Upload failed: {response.text}")
    
    
    # Analytics Page (Admin Only)
    elif page == "ANALYTICS" and st.session_state.user['role'] == 'admin':
        st.markdown("""
        <div class="page-header">
            <h1>📈 Analytics</h1>
            <p>Detailed system analytics and trends</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2, tab3 = st.tabs(["📊 Trends", "👥 User Activity", "📋 System Stats"])
        
        with tab1:
            days = st.slider("Time Period (Days)", 7, 90, 30)
            
            response = requests.get(f"{API_URL}/admin/pii-trends?days={days}", headers=get_headers())
            if response.status_code == 200:
                trends = response.json()
                
                if trends['daily_data']:
                    dates = [d['date'] for d in trends['daily_data']]
                    files_data = [d['files_processed'] for d in trends['daily_data']]
                    entities_data = [d['entities_detected'] for d in trends['daily_data']]
                    
                    fig = make_subplots(rows=2, cols=1, subplot_titles=('Files Processed', 'Entities Detected'))
                    
                    fig.add_trace(
                        go.Scatter(x=dates, y=files_data, mode='lines+markers', 
                                  line=dict(color='#3b82f6', width=3),
                                  marker=dict(size=8, color='#3b82f6')),
                        row=1, col=1
                    )
                    
                    fig.add_trace(
                        go.Scatter(x=dates, y=entities_data, mode='lines+markers',
                                  line=dict(color='#06b6d4', width=3),
                                  marker=dict(size=8, color='#06b6d4')),
                        row=2, col=1
                    )
                    
                    fig.update_layout(
                        height=600,
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='#f8fafc',
                        showlegend=False
                    )
                    
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No trend data available for the selected period")
            else:
                st.error("Failed to fetch trends")
        
        with tab2:
            response = requests.get(f"{API_URL}/admin/user-activity", headers=get_headers())
            if response.status_code == 200:
                activity = response.json()
                
                if activity['activities']:
                    for act in activity['activities'][:10]:
                        success_icon = "✅" if act['success'] else "❌"
                        st.markdown(f"""
                        <div style="background: rgba(51, 65, 85, 0.4); border-radius: 12px; padding: 16px; margin: 8px 0;">
                            <div style="display: flex; justify-content: space-between; align-items: center;">
                                <span style="color: #f8fafc; font-weight: 600;">{success_icon} {act['event_type']}</span>
                                <span style="color: #94a3b8; font-size: 0.8rem;">{act['timestamp'][:19] if act['timestamp'] else 'N/A'}</span>
                            </div>
                            <p style="color: #94a3b8; margin: 8px 0 0 0; font-size: 0.9rem;">
                                User: <strong style="color: #3b82f6;">{act['username']}</strong>
                                {f" | File: {act['filename']}" if act['filename'] else ""}
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.info("No activity recorded yet")
            else:
                st.error("Failed to fetch user activity")
        
        with tab3:
            response = requests.get(f"{API_URL}/admin/stats", headers=get_headers())
            if response.status_code == 200:
                stats = response.json()
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown("<h3 style='color: #f8fafc;'>👥 Users</h3>", unsafe_allow_html=True)
                    user_data = {
                        'Type': ['Admins', 'Standard', 'Active', 'Inactive'],
                        'Count': [
                            stats['users']['admins'],
                            stats['users']['standard'],
                            stats['users']['active'],
                            stats['users']['total'] - stats['users']['active']
                        ]
                    }
                    fig = px.bar(user_data, x='Type', y='Count', color='Type', 
                               color_discrete_sequence=['#3b82f6', '#06b6d4', '#10b981', '#ef4444'])
                    fig.update_layout(
                        paper_bgcolor='rgba(0,0,0,0)',
                        plot_bgcolor='rgba(0,0,0,0)',
                        font_color='#f8fafc',
                        showlegend=False
                    )
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.markdown("<h3 style='color: #f8fafc;'>📁 File Types</h3>", unsafe_allow_html=True)
                    if stats['file_types']:
                        fig = px.pie(
                            values=list(stats['file_types'].values()),
                            names=list(stats['file_types'].keys()),
                            color_discrete_sequence=['#3b82f6', '#06b6d4', '#8b5cf6', '#ec4899', '#f59e0b']
                        )
                        fig.update_layout(
                            paper_bgcolor='rgba(0,0,0,0)',
                            plot_bgcolor='rgba(0,0,0,0)',
                            font_color='#f8fafc'
                        )
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info("No file type data available")
            else:
                st.error("Failed to fetch stats")
    
    
    # Users Page (Admin Only)
    elif page == "USERS" and st.session_state.user['role'] == 'admin':
        st.markdown("""
        <div class="page-header">
            <h1>👥 Users</h1>
            <p>Manage system users and permissions</p>
        </div>
        """, unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["📋 Users List", "➕ Create User"])
        
        with tab1:
            response = requests.get(f"{API_URL}/admin/users", headers=get_headers())
            
            if response.status_code == 200:
                users = response.json()
                
                for user in users:
                    status_color = "#10b981" if user['is_active'] else "#ef4444"
                    role_gradient = "linear-gradient(135deg, #f59e0b 0%, #d97706 100%)" if user['role'] == 'admin' else "linear-gradient(135deg, #3b82f6 0%, #06b6d4 100%)"
                    
                    with st.expander(f"{'🟢' if user['is_active'] else '🔴'} {'👑' if user['role'] == 'admin' else '👤'} {user['username']}"):
                        st.markdown(f"""
                        <div style="background: rgba(51, 65, 85, 0.4); border-radius: 12px; padding: 20px;">
                            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Username</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0; font-weight: 600; font-size: 1.1rem;">{user['username']}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Email</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0;">{user['email']}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Role</p>
                                    <span style="background: {role_gradient}; color: white; padding: 4px 12px; 
                                                border-radius: 20px; font-size: 0.8rem; font-weight: 600;">
                                        {user['role'].upper()}
                                    </span>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Status</p>
                                    <span style="color: {status_color}; font-weight: 600;">
                                        {'● Active' if user['is_active'] else '● Inactive'}
                                    </span>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        if user['id'] != st.session_state.user['id'] and user['is_active']:
                            if st.button("🗑️ Deactivate", key=f"deactivate_{user['id']}", use_container_width=True):
                                del_response = requests.delete(
                                    f"{API_URL}/admin/users/{user['id']}",
                                    headers=get_headers()
                                )
                                if del_response.status_code == 200:
                                    st.success("✅ User deactivated")
                                    st.rerun()
                                else:
                                    st.error("❌ Failed to deactivate user")
        
        with tab2:
            with st.form("create_user_form"):
                st.markdown("<h3 style='color: #f8fafc;'>Create New User</h3>", unsafe_allow_html=True)
                
                new_username = st.text_input("Username", placeholder="Enter username")
                new_email = st.text_input("Email", placeholder="Enter email address")
                new_password = st.text_input("Password", type="password", placeholder="Enter secure password")
                new_role = st.selectbox(
                    "Role",
                    [("standard", "👤 Standard User"), ("admin", "👑 Admin")],
                    format_func=lambda x: x[1]
                )
                
                submit = st.form_submit_button("➕ Create User", use_container_width=True)
                
                if submit:
                    user_data = {
                        "username": new_username,
                        "email": new_email,
                        "password": new_password,
                        "role": new_role[0]
                    }
                    
                    response = requests.post(
                        f"{API_URL}/admin/users",
                        json=user_data,
                        headers=get_headers()
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ User created successfully!")
                    else:
                        st.error(f"❌ Failed to create user: {response.text}")
    
    
    # Audit Logs Page (Admin Only)
    elif page == "AUDIT" and st.session_state.user['role'] == 'admin':
        st.markdown("""
        <div class="page-header">
            <h1>📋 Audit Logs</h1>
            <p>System activity and security logs</p>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            event_filter = st.selectbox(
                "Filter by Event Type",
                ["All", "FILE_UPLOAD", "FILE_DOWNLOAD_SANITIZED", "FILE_DOWNLOAD_ORIGINAL", 
                 "FILE_VIEW_ORIGINAL", "PII_DETECTED", "SANITIZATION_COMPLETED", "USER_LOGIN", "USER_CREATED"]
            )
        with col2:
            user_filter = st.text_input("Filter by Username", placeholder="Enter username...")
        
        params = {}
        if event_filter != "All":
            params["event_type"] = event_filter
        if user_filter:
            params["username"] = user_filter
        
        response = requests.get(f"{API_URL}/admin/audit-logs", params=params, headers=get_headers())
        
        if response.status_code == 200:
            logs = response.json()
            
            if not logs:
                st.info("📭 No audit logs found")
            else:
                st.markdown(f"<p style='color: #94a3b8;'>Showing {len(logs)} log entries</p>", unsafe_allow_html=True)
                
                for log in logs:
                    success_color = "#10b981" if log['success'] else "#ef4444"
                    
                    with st.expander(f"{'✅' if log['success'] else '❌'} {log['event_type']} - {log['username']}"):
                        st.markdown(f"""
                        <div style="background: rgba(51, 65, 85, 0.4); border-radius: 12px; padding: 20px;">
                            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">User</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0; font-weight: 600;">{log['username']}</p>
                                    <p style="color: #3b82f6; margin: 0; font-size: 0.8rem;">{log['user_role']}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Timestamp</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0;">{log['timestamp'][:19] if log['timestamp'] else 'N/A'}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Event</p>
                                    <p style="color: #f8fafc; margin: 4px 0 0 0;">{log['event_type']}</p>
                                </div>
                                <div>
                                    <p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Status</p>
                                    <span style="color: {success_color}; font-weight: 600;">
                                        {'✅ Success' if log['success'] else '❌ Failed'}
                                    </span>
                                </div>
                            </div>
                            
                            {f'<div style="margin-top: 16px;"><p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">File</p><p style="color: #f8fafc; margin: 4px 0 0 0;">{log["filename"]}</p></div>' if log['filename'] else ''}
                            
                            {f'<div style="margin-top: 16px;"><p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Mode</p><p style="color: #f8fafc; margin: 4px 0 0 0;">{log["anonymization_mode"]}</p></div>' if log['anonymization_mode'] else ''}
                            
                            {f'<div style="margin-top: 16px;"><p style="color: #94a3b8; margin: 0; font-size: 0.8rem;">Entities</p><p style="color: #f8fafc; margin: 4px 0 0 0;">{log["entity_counts"]}</p></div>' if log['entity_counts'] else ''}
                            
                            {f'<div style="margin-top: 16px; background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); border-radius: 8px; padding: 12px;"><p style="color: #ef4444; margin: 0;"><strong>Error:</strong> {log["error_message"]}</p></div>' if log['error_message'] else ''}
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.error("Failed to fetch audit logs")