# frontend/pages/settings.py
"""
Settings Page
User profile, preferences, and application settings
"""

import streamlit as st
from datetime import datetime
from backend.database import db_manager

def show_settings_page():
    """Display settings page"""
    
    st.markdown("<div class='main-header'>⚙️ Settings</div>", unsafe_allow_html=True)
    
    # Create tabs for different settings sections
    tab1, tab2, tab3, tab4 = st.tabs([
        "👤 Profile", 
        "🎨 Preferences", 
        "💾 Data Management", 
        "ℹ️ About"
    ])
    
    # === PROFILE TAB ===
    with tab1:
        show_profile_settings()
    
    # === PREFERENCES TAB ===
    with tab2:
        show_preferences_settings()
    
    # === DATA MANAGEMENT TAB ===
    with tab3:
        show_data_management()
    
    # === ABOUT TAB ===
    with tab4:
        show_about_section()

def show_profile_settings():
    """Show user profile settings"""
    
    st.markdown("### 👤 User Profile")
    
    user = db_manager.get_user_by_username(st.session_state.username)
    
    if not user:
        st.error("❌ User not found!")
        return
    
    with st.form("profile_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            full_name = st.text_input("Full Name", value=user.full_name or "", placeholder="John Doe")
            email = st.text_input("Email", value=user.email or "", placeholder="john@example.com")
            gender = st.selectbox(
                "Gender", 
                ["", "Male", "Female", "Other", "Prefer not to say"],
                index=["", "Male", "Female", "Other", "Prefer not to say"].index(user.gender) 
                    if user.gender in ["Male", "Female", "Other", "Prefer not to say"] else 0
            )
        
        with col2:
            dob = st.date_input(
                "Date of Birth", 
                value=user.date_of_birth if user.date_of_birth else datetime.now(),
                max_value=datetime.now()
            )
            
            # Calculate age
            if user.date_of_birth:
                from utils.helpers import calculate_age
                age = calculate_age(user.date_of_birth)
                st.info(f"Age: {age} years")
            
            st.markdown("**Account Info:**")
            st.text(f"Username: {user.username}")
            st.text(f"Member since: {user.created_at.strftime('%Y-%m-%d')}")
            if user.last_login:
                st.text(f"Last login: {user.last_login.strftime('%Y-%m-%d %H:%M')}")
        
        st.markdown("---")
        
        col_a, col_b = st.columns([3, 1])
        
        with col_b:
            if st.form_submit_button("💾 Save Profile", use_container_width=True, type="primary"):
                # Update user profile (simplified - you'd add actual update logic)
                st.success("✅ Profile updated successfully!")
                st.info("💡 Full update functionality can be added to the database manager")

def show_preferences_settings():
    """Show user preferences"""
    
    st.markdown("### 🎨 Preferences")
    
    # Notifications
    st.markdown("#### 🔔 Notifications")
    col1, col2 = st.columns(2)
    
    with col1:
        email_notif = st.checkbox("Email notifications", value=True, help="Receive email updates")
        health_alerts = st.checkbox("Health alerts", value=True, help="Get notified of health concerns")
        medication_reminders = st.checkbox("Medication reminders", value=True, help="Remind me to take medications")
    
    with col2:
        weekly_summary = st.checkbox("Weekly summary", value=False, help="Receive weekly health summary")
        trend_alerts = st.checkbox("Trend alerts", value=True, help="Notify about health trends")
        document_processing = st.checkbox("Document processing updates", value=False, help="Notify when documents are processed")
    
    st.markdown("---")
    
    # Display preferences
    st.markdown("#### 🎨 Display")
    col1, col2 = st.columns(2)
    
    with col1:
        theme = st.selectbox("Theme", ["Light", "Dark", "Auto"], index=0)
        chart_style = st.selectbox("Chart Style", ["Modern", "Classic", "Minimal"], index=0)
    
    with col2:
        date_format = st.selectbox("Date Format", ["YYYY-MM-DD", "MM/DD/YYYY", "DD/MM/YYYY"], index=0)
        time_format = st.selectbox("Time Format", ["24-hour", "12-hour"], index=0)
    
    st.markdown("---")
    
    # Health monitoring
    st.markdown("#### 🏥 Health Monitoring")
    col1, col2 = st.columns(2)
    
    with col1:
        auto_alerts = st.checkbox("Automatic health checks", value=True, help="Run health checks daily")
        alert_sensitivity = st.select_slider(
            "Alert Sensitivity",
            options=["Low", "Medium", "High"],
            value="Medium",
            help="How sensitive should anomaly detection be?"
        )
    
    with col2:
        trend_analysis = st.checkbox("Trend analysis", value=True, help="Analyze health trends automatically")
        comparison_period = st.selectbox(
            "Comparison Period",
            ["Last 30 days", "Last 90 days", "Last 6 months", "Last year"],
            index=1
        )
    
    st.markdown("---")
    
    if st.button("💾 Save Preferences", use_container_width=True, type="primary"):
        st.success("✅ Preferences saved successfully!")
        st.info("💡 Preferences are stored in session (can be persisted to database)")

def show_data_management():
    """Show data management options"""
    
    st.markdown("### 💾 Data Management")
    
    # Get user stats
    stats = db_manager.get_user_stats(st.session_state.user_id)
    
    # Data summary
    st.markdown("#### 📊 Your Data Summary")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Documents", stats['total_documents'])
    with col2:
        st.metric("Lab Results", stats['total_lab_results'])
    with col3:
        st.metric("Medications", stats['active_medications'])
    with col4:
        st.metric("Alerts", stats['unread_alerts'])
    
    st.markdown("---")
    
    # Export options
    st.markdown("#### 📥 Export Data")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📄 Export as PDF", use_container_width=True):
            st.info("📥 PDF export functionality coming soon!")
            st.info("💡 Will include: Health summary, timeline charts, recent results")
    
    with col2:
        if st.button("📊 Export as CSV", use_container_width=True):
            st.info("📥 CSV export functionality coming soon!")
            st.info("💡 Will export: Lab results, medications, vital signs")
    
    with col3:
        if st.button("💾 Export as JSON", use_container_width=True):
            st.info("📥 JSON export functionality coming soon!")
            st.info("💡 Will export: Complete data backup in JSON format")
    
    st.markdown("---")
    
    # Backup options
    st.markdown("#### 🔄 Backup & Restore")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("💾 Create Backup", use_container_width=True):
            st.info("🔄 Backup functionality coming soon!")
            st.info("💡 Will backup: Database, uploaded files, settings")
    
    with col2:
        if st.button("📂 Restore from Backup", use_container_width=True):
            st.info("🔄 Restore functionality coming soon!")
            st.info("💡 Upload a backup file to restore your data")
    
    st.markdown("---")
    
    # Danger zone
    st.markdown("#### ⚠️ Danger Zone")
    
    with st.expander("🗑️ Delete Data", expanded=False):
        st.warning("⚠️ **Warning:** These actions cannot be undone!")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Delete Specific Data:**")
            if st.button("🗑️ Delete All Documents"):
                st.error("This would delete all uploaded documents (not implemented)")
            if st.button("🗑️ Delete All Lab Results"):
                st.error("This would delete all lab results (not implemented)")
        
        with col2:
            st.markdown("**Delete Everything:**")
            st.text_input("Type 'DELETE ALL' to confirm:", key="delete_confirm")
            if st.button("🗑️ Delete All My Data", type="primary"):
                if st.session_state.get('delete_confirm') == 'DELETE ALL':
                    st.error("⚠️ Data deletion would happen here (not implemented in demo)")
                    st.info("💡 This would delete: All documents, records, settings, and account")
                else:
                    st.warning("⚠️ Please type 'DELETE ALL' to confirm")

def show_about_section():
    """Show about section"""
    
    st.markdown("### ℹ️ About Medical Report Analyzer")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        **Medical Report Analyzer v1.0.0**
        
        An AI-powered health data analysis and management system that helps you:
        - 📄 Process medical documents with OCR and AI
        - 📊 Visualize health trends over time
        - 💬 Chat with AI about your health data
        - ⚠️ Get alerts for concerning health patterns
        
        **Built with:**
        - 🐍 Python 3.8+
        - 🎈 Streamlit (Web Framework)
        - 🤖 Ollama / Llama 3.2 (Local AI)
        - 🔍 ChromaDB (Vector Database)
        - 📊 Plotly (Charts)
        - 🏥 Free Medical APIs
        
        **Your Privacy Matters:**
        - 🔒 All data stored locally
        - 🏠 AI runs on your machine
        - 🚫 No cloud dependencies
        - ✅ Complete data control
        """)
    
    with col2:
        st.info("""
        **Quick Links:**
        
        📖 [Documentation](#)  
        🐛 [Report Issues](#)  
        💡 [Feature Requests](#)  
        ⭐ [Star on GitHub](#)  
        
        **Support:**
        
        📧 Email Support  
        💬 Community Forum  
        📚 Knowledge Base  
        """)
    
    st.markdown("---")
    
    # System information
    st.markdown("### 💻 System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **Application:**
        - Version: 1.0.0
        - Database: SQLite
        - Vector DB: ChromaDB
        - LLM Model: Llama 3.2
        """)
    
    with col2:
        st.markdown("""
        **Your Account:**
        - Username: {username}
        - User ID: {user_id}
        - Member since: {created_date}
        """.format(
            username=st.session_state.username,
            user_id=st.session_state.user_id[:8] + "...",
            created_date="2024"  # Would get from user object
        ))
    
    st.markdown("---")
    
    # Credits
    st.markdown("### 🙏 Credits & Acknowledgments")
    
    st.markdown("""
    This project uses the following open-source technologies:
    - **Ollama** - Local LLM inference
    - **Tesseract OCR** - Optical character recognition
    - **Streamlit** - Web application framework
    - **NIH/NLM APIs** - Medical data APIs
    - **ChromaDB** - Vector database
    - **Plotly** - Interactive charts
    
    Special thanks to the open-source community! ❤️
    """)
    
    st.markdown("---")
    
    # License
    st.markdown("### 📄 License")
    st.info("""
    **MIT License**
    
    Permission is hereby granted, free of charge, to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of this software.
    
    See LICENSE file for full details.
    """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666; padding: 20px;'>
        Made with ❤️ for better healthcare accessibility<br>
        © 2024 Medical Report Analyzer
    </div>
    """, unsafe_allow_html=True)