# frontend/app.py
"""
Medical Report Analyzer - Main Streamlit Application
Entry point for the web interface
"""

import streamlit as st
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from utils.config import Config
from backend.database import db_manager
import hashlib

# Page configuration
st.set_page_config(
    page_title="Medical Report Analyzer",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #667eea;
        --success-color: #28a745;
        --warning-color: #ffc107;
        --danger-color: #dc3545;
    }
    
    /* Header styling */
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin: 0.5rem;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
    }
    
    .metric-label {
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    /* Upload box */
    .upload-box {
        border: 2px dashed #4CAF50;
        padding: 2rem;
        border-radius: 10px;
        text-align: center;
        background: #f0f8f0;
        margin: 1rem 0;
    }
    
    /* Alert boxes */
    .alert-critical {
        background-color: #fee;
        border-left: 4px solid #dc3545;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    
    .alert-warning {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    
    .alert-info {
        background-color: #e7f3ff;
        border-left: 4px solid #1f77b4;
        padding: 1rem;
        margin: 0.5rem 0;
        border-radius: 4px;
    }
    
    /* Success message */
    .success-box {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 4px;
        margin: 1rem 0;
    }
    
    /* Sidebar styling */
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    
    /* Button styling */
    .stButton>button {
        width: 100%;
        border-radius: 5px;
        font-weight: 500;
    }
    
    /* Hide streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Chat message styling */
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
    }
    
    .user-message {
        background-color: #e3f2fd;
        margin-left: 2rem;
    }
    
    .assistant-message {
        background-color: #f5f5f5;
        margin-right: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    """Initialize session state variables"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'current_page' not in st.session_state:
        st.session_state.current_page = "Upload Documents"
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    if 'processing' not in st.session_state:
        st.session_state.processing = False

# Authentication functions
def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def login_user(username, password):
    """Authenticate user"""
    user = db_manager.get_user_by_username(username)
    
    if user and user.password_hash == hash_password(password):
        st.session_state.authenticated = True
        st.session_state.user_id = user.id
        st.session_state.username = username
        db_manager.update_last_login(user.id)
        return True
    return False

def signup_user(username, password, email=None, full_name=None):
    """Create new user account"""
    try:
        user = db_manager.create_user(
            username=username,
            password_hash=hash_password(password),
            email=email,
            full_name=full_name
        )
        return user is not None
    except Exception as e:
        st.error(f"Error creating account: {e}")
        return False

def logout_user():
    """Logout current user"""
    st.session_state.authenticated = False
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.chat_history = []

# Login/Signup Page
def show_auth_page():
    """Display authentication page"""
    st.markdown("<div class='main-header'>🏥 Medical Report Analyzer</div>", unsafe_allow_html=True)
    
    st.markdown("""
    <div style='text-align: center; padding: 2rem; background: linear-gradient(135deg, #667eea22 0%, #764ba222 100%); border-radius: 10px; margin-bottom: 2rem;'>
        <h3>Your Personal AI Health Assistant</h3>
        <p>Analyze medical reports • Track health trends • Get AI-powered insights</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        tab1, tab2 = st.tabs(["🔐 Login", "📝 Sign Up"])
        
        with tab1:
            st.markdown("### Welcome Back!")
            
            with st.form("login_form"):
                username = st.text_input("Username", placeholder="Enter your username")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                
                col_a, col_b = st.columns(2)
                with col_a:
                    login_button = st.form_submit_button("Login", use_container_width=True)
                with col_b:
                    demo_button = st.form_submit_button("Demo Mode", use_container_width=True)
                
                if login_button:
                    if username and password:
                        if login_user(username, password):
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid username or password")
                    else:
                        st.warning("⚠️ Please enter both username and password")
                
                if demo_button:
                    # Demo mode - auto create and login
                    demo_username = "demo_user"
                    demo_password = "demo123"
                    
                    # Try to login, if fails, create account
                    if not login_user(demo_username, demo_password):
                        signup_user(demo_username, demo_password, full_name="Demo User")
                        login_user(demo_username, demo_password)
                    
                    st.success("✅ Logged in as Demo User!")
                    st.rerun()
        
        with tab2:
            st.markdown("### Create Your Account")
            
            with st.form("signup_form"):
                new_username = st.text_input("Choose Username", placeholder="Choose a unique username")
                new_email = st.text_input("Email (optional)", placeholder="your@email.com")
                new_fullname = st.text_input("Full Name (optional)", placeholder="John Doe")
                new_password = st.text_input("Choose Password", type="password", placeholder="Create a strong password")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Re-enter password")
                
                signup_button = st.form_submit_button("Create Account", use_container_width=True)
                
                if signup_button:
                    if not new_username or not new_password:
                        st.warning("⚠️ Username and password are required")
                    elif new_password != confirm_password:
                        st.error("❌ Passwords don't match")
                    elif len(new_password) < 6:
                        st.warning("⚠️ Password should be at least 6 characters")
                    else:
                        if signup_user(new_username, new_password, new_email, new_fullname):
                            st.success("✅ Account created successfully! Please login.")
                        else:
                            st.error("❌ Username already exists or error creating account")
    
    # Features section
    st.markdown("---")
    st.markdown("### ✨ Features")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <div style='font-size: 3rem;'>📄</div>
            <h4>Smart Document Processing</h4>
            <p>Upload PDFs and images. AI extracts medical data automatically.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <div style='font-size: 3rem;'>📊</div>
            <h4>Health Timeline</h4>
            <p>Visualize your health journey with interactive charts and trends.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div style='text-align: center; padding: 1rem;'>
            <div style='font-size: 3rem;'>💬</div>
            <h4>AI Health Assistant</h4>
            <p>Ask questions about your health data. Get instant, personalized answers.</p>
        </div>
        """, unsafe_allow_html=True)

# Main Application
def show_main_app():
    """Display main application interface"""
    
    # Sidebar
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.username}")
        st.markdown("---")
        
        # Navigation
        pages = {
            "📤 Upload Documents": "upload",
            "📊 Health Timeline": "timeline",
            "💬 AI Assistant": "chatbot",
            "⚠️ Health Alerts": "alerts",
            "📋 Medical Records": "records",
            "⚙️ Settings": "settings"
        }
        
        st.markdown("### 📍 Navigation")
        for page_name, page_id in pages.items():
            if st.button(page_name, key=f"nav_{page_id}", use_container_width=True):
                st.session_state.current_page = page_name
        
        st.markdown("---")
        
        # User stats
        stats = db_manager.get_user_stats(st.session_state.user_id)
        
        st.markdown("### 📈 Your Stats")
        st.metric("Documents", stats['total_documents'])
        st.metric("Lab Results", stats['total_lab_results'])
        st.metric("Active Meds", stats['active_medications'])
        
        if stats['unread_alerts'] > 0:
            st.warning(f"⚠️ {stats['unread_alerts']} New Alerts")
        
        st.markdown("---")
        
        if st.button("🚪 Logout", use_container_width=True):
            logout_user()
            st.rerun()
    
    # Main content area
    current_page = st.session_state.current_page
    
    if current_page == "📤 Upload Documents":
        from pages.upload import show_upload_page
        show_upload_page()
    
    elif current_page == "📊 Health Timeline":
        from pages.timeline import show_timeline_page
        show_timeline_page()
    
    elif current_page == "💬 AI Assistant":
        from pages.chatbot import show_chatbot_page
        show_chatbot_page()
    
    elif current_page == "⚠️ Health Alerts":
        from pages.alerts import show_alerts_page
        show_alerts_page()
    
    elif current_page == "📋 Medical Records":
        from pages.records import show_records_page
        show_records_page()
    
    elif current_page == "⚙️ Settings":
        from pages.settings import show_settings_page
        show_settings_page()

# Main application logic
def main():
    """Main application entry point"""
    
    # Initialize session state
    init_session_state()
    
    # Show appropriate page based on authentication
    if not st.session_state.authenticated:
        show_auth_page()
    else:
        show_main_app()

if __name__ == "__main__":
    main()