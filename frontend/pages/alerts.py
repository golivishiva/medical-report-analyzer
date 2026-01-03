# frontend/pages/alerts.py
"""
Health Alerts Page
Display and manage health alerts and notifications
"""

import streamlit as st
from datetime import datetime
from backend.database import db_manager
from backend.anomaly_detector import check_health

def show_alerts_page():
    """Display health alerts page"""
    
    st.markdown("<div class='main-header'>⚠️ Health Alerts</div>", unsafe_allow_html=True)
    
    # Run health check button
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.button("🔍 Run Health Check Now", use_container_width=True, type="primary"):
            with st.spinner("Analyzing your health data..."):
                alerts = check_health(st.session_state.user_id)
                
                if alerts:
                    st.success(f"✅ Health check complete. Found {len(alerts)} alert(s).")
                    from backend.anomaly_detector import anomaly_detector
                    anomaly_detector.save_alerts_to_db(st.session_state.user_id, alerts)
                    st.rerun()
                else:
                    st.success("✅ Health check complete. No concerning patterns detected!")
    
    st.markdown("---")
    
    # Get alerts from database
    unread_alerts = db_manager.get_unacknowledged_alerts(st.session_state.user_id)
    
    if not unread_alerts:
        st.success("🎉 No active alerts! Your health metrics look good.")
        
        # Show tips
        st.markdown("### 💡 Health Tips")
        col1, col2 = st.columns(2)
        
        with col1:
            st.info("""
            **Maintain Your Health:**
            - Upload medical reports regularly
            - Track vital signs weekly
            - Review your medication schedule
            - Stay hydrated and active
            """)
        
        with col2:
            st.info("""
            **Stay Informed:**
            - Check for trends monthly
            - Consult your doctor annually
            - Keep emergency contacts updated
            - Monitor chronic conditions
            """)
        
        return
    
    # Display alerts by severity
    st.markdown(f"### 🚨 Active Alerts ({len(unread_alerts)})")
    
    # Group by severity
    critical_alerts = [a for a in unread_alerts if a.severity == 'critical']
    high_alerts = [a for a in unread_alerts if a.severity == 'high']
    medium_alerts = [a for a in unread_alerts if a.severity == 'medium']
    low_alerts = [a for a in unread_alerts if a.severity == 'low']
    
    # Critical alerts
    if critical_alerts:
        st.error(f"🚨 **CRITICAL ALERTS** ({len(critical_alerts)})")
        st.warning("⚠️ These require immediate medical attention!")
        for alert in critical_alerts:
            display_alert(alert, "critical")
    
    # High priority alerts
    if high_alerts:
        st.warning(f"⚠️ **HIGH PRIORITY** ({len(high_alerts)} alerts)")
        for alert in high_alerts:
            display_alert(alert, "high")
    
    # Medium priority alerts
    if medium_alerts:
        st.info(f"ℹ️ **MEDIUM PRIORITY** ({len(medium_alerts)} alerts)")
        for alert in medium_alerts:
            display_alert(alert, "medium")
    
    # Low priority alerts
    if low_alerts:
        with st.expander(f"📌 Low Priority Alerts ({len(low_alerts)})", expanded=False):
            for alert in low_alerts:
                display_alert(alert, "low")
    
    # Acknowledge all button
    if len(unread_alerts) > 1:
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("✓ Acknowledge All Alerts", use_container_width=True):
                for alert in unread_alerts:
                    db_manager.acknowledge_alert(alert.id)
                st.success("✅ All alerts acknowledged!")
                st.rerun()

def display_alert(alert, severity):
    """Display a single alert with appropriate styling"""
    
    severity_colors = {
        'critical': '#dc3545',
        'high': '#ff6b6b',
        'medium': '#ffc107',
        'low': '#17a2b8'
    }
    
    severity_emojis = {
        'critical': '🚨',
        'high': '⚠️',
        'medium': 'ℹ️',
        'low': '📌'
    }
    
    color = severity_colors.get(severity, '#6c757d')
    emoji = severity_emojis.get(severity, '📌')
    
    with st.container():
        col1, col2 = st.columns([5, 1])
        
        with col1:
            st.markdown(f"""
            <div style='border-left: 4px solid {color}; padding: 15px; margin: 10px 0; background: #f8f9fa; border-radius: 5px;'>
                <div style='display: flex; align-items: center; margin-bottom: 8px;'>
                    <span style='font-size: 1.2rem; margin-right: 10px;'>{emoji}</span>
                    <strong style='font-size: 1.1rem;'>{alert.title}</strong>
                </div>
                <p style='margin: 10px 0; color: #333;'>{alert.message}</p>
                <small style='color: #666;'>
                    🕐 {alert.alert_date.strftime('%Y-%m-%d %H:%M')} | 
                    🏷️ {alert.alert_type.replace('_', ' ').title()}
                </small>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            if st.button("✓ Ack", key=f"ack_{alert.id}", use_container_width=True):
                db_manager.acknowledge_alert(alert.id)
                st.success("Acknowledged!")
                st.rerun()