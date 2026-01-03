# frontend/pages/timeline.py
"""
Health Timeline Page
Visualize health data over time with interactive charts
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, timedelta

from backend.database import db_manager
from utils.helpers import format_date

def show_timeline_page():
    """Display health timeline page"""
    
    st.markdown("<div class='main-header'>📊 Health Timeline</div>", unsafe_allow_html=True)
    
    # Date range selector
    col1, col2, col3 = st.columns([1, 1, 2])
    
    with col1:
        start_date = st.date_input(
            "From Date",
            value=datetime.now() - timedelta(days=180),
            max_value=datetime.now()
        )
    
    with col2:
        end_date = st.date_input(
            "To Date",
            value=datetime.now(),
            max_value=datetime.now()
        )
    
    with col3:
        view_type = st.selectbox(
            "View Type",
            ["All Events", "Lab Results Only", "Medications Only", "Vital Signs Only"]
        )
    
    # Get user's medical data
    lab_results = db_manager.get_user_lab_results(
        st.session_state.user_id,
        start_date=start_date,
        end_date=end_date
    )
    
    medications = db_manager.get_active_medications(st.session_state.user_id)
    
    vital_signs = db_manager.get_vital_signs_history(
        st.session_state.user_id,
        days=(end_date - start_date).days
    )
    
    documents = db_manager.get_user_documents(st.session_state.user_id)
    
    if not lab_results and not medications and not vital_signs:
        st.info("📭 No health data available yet. Upload some medical documents to see your timeline!")
        return
    
    # Summary metrics
    st.markdown("### 📈 Summary")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Lab Tests", len(lab_results))
    with col2:
        st.metric("Active Medications", len(medications))
    with col3:
        st.metric("Vital Signs Records", len(vital_signs))
    with col4:
        st.metric("Documents", len(documents))
    
    st.markdown("---")
    
    # Timeline visualization
    if view_type in ["All Events", "Lab Results Only"] and lab_results:
        show_lab_results_timeline(lab_results, start_date, end_date)
    
    if view_type in ["All Events", "Vital Signs Only"] and vital_signs:
        show_vital_signs_timeline(vital_signs)
    
    if view_type in ["All Events", "Medications Only"] and medications:
        show_medications_timeline(medications)
    
    # Document timeline
    if view_type == "All Events" and documents:
        show_documents_timeline(documents, start_date, end_date)

def show_lab_results_timeline(lab_results, start_date, end_date):
    """Display lab results timeline"""
    
    st.markdown("### 🔬 Lab Results Timeline")
    
    # Group by test name
    test_names = list(set([r.test_name for r in lab_results]))
    
    if not test_names:
        return
    
    # Test selector
    selected_test = st.selectbox(
        "Select Test to Visualize",
        test_names,
        key="lab_test_selector"
    )
    
    # Filter results for selected test
    test_data = [r for r in lab_results if r.test_name == selected_test]
    
    if not test_data:
        return
    
    # Prepare data for plotting
    dates = [r.test_date for r in test_data]
    values = [r.result_numeric for r in test_data if r.result_numeric is not None]
    
    if not values:
        st.warning(f"No numeric values available for {selected_test}")
        return
    
    # Create dataframe
    df = pd.DataFrame({
        'Date': dates[:len(values)],
        'Value': values,
        'Status': [r.status for r in test_data if r.result_numeric is not None]
    })
    
    df = df.sort_values('Date')
    
    # Create plot
    fig = go.Figure()
    
    # Add line
    fig.add_trace(go.Scatter(
        x=df['Date'],
        y=df['Value'],
        mode='lines+markers',
        name=selected_test,
        line=dict(color='#1f77b4', width=2),
        marker=dict(size=10)
    ))
    
    # Add reference range if available
    latest_result = test_data[0]
    if latest_result.reference_range_min is not None:
        fig.add_hline(
            y=latest_result.reference_range_min,
            line_dash="dash",
            line_color="green",
            annotation_text="Min Normal"
        )
    
    if latest_result.reference_range_max is not None:
        fig.add_hline(
            y=latest_result.reference_range_max,
            line_dash="dash",
            line_color="green",
            annotation_text="Max Normal"
        )
    
    fig.update_layout(
        title=f"{selected_test} Over Time",
        xaxis_title="Date",
        yaxis_title=f"Value ({latest_result.unit or ''})",
        hovermode='x unified',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show data table
    with st.expander("📋 View Data Table"):
        display_df = df.copy()
        display_df['Date'] = display_df['Date'].apply(lambda x: x.strftime('%Y-%m-%d'))
        st.dataframe(display_df, use_container_width=True)
    
    # Show trend analysis
    if len(values) >= 3:
        show_trend_analysis(df, selected_test)

def show_vital_signs_timeline(vital_signs):
    """Display vital signs timeline"""
    
    st.markdown("### ❤️ Vital Signs Timeline")
    
    vital_type = st.selectbox(
        "Select Vital Sign",
        ["Blood Pressure", "Heart Rate", "Temperature", "Weight"],
        key="vital_selector"
    )
    
    # Prepare data
    dates = [v.measurement_date for v in vital_signs]
    
    if vital_type == "Blood Pressure":
        systolic = [v.blood_pressure_systolic for v in vital_signs if v.blood_pressure_systolic]
        diastolic = [v.blood_pressure_diastolic for v in vital_signs if v.blood_pressure_diastolic]
        
        if systolic and diastolic:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=dates[:len(systolic)], y=systolic, name='Systolic', mode='lines+markers'))
            fig.add_trace(go.Scatter(x=dates[:len(diastolic)], y=diastolic, name='Diastolic', mode='lines+markers'))
            fig.update_layout(title="Blood Pressure Over Time", yaxis_title="mmHg", height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    elif vital_type == "Heart Rate":
        heart_rate = [v.heart_rate for v in vital_signs if v.heart_rate]
        if heart_rate:
            fig = px.line(x=dates[:len(heart_rate)], y=heart_rate, markers=True)
            fig.update_layout(title="Heart Rate Over Time", yaxis_title="BPM", height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    elif vital_type == "Temperature":
        temp = [v.temperature for v in vital_signs if v.temperature]
        if temp:
            fig = px.line(x=dates[:len(temp)], y=temp, markers=True)
            fig.update_layout(title="Temperature Over Time", yaxis_title="°C", height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    elif vital_type == "Weight":
        weight = [v.weight for v in vital_signs if v.weight]
        if weight:
            fig = px.line(x=dates[:len(weight)], y=weight, markers=True)
            fig.update_layout(title="Weight Over Time", yaxis_title="kg", height=400)
            st.plotly_chart(fig, use_container_width=True)

def show_medications_timeline(medications):
    """Display medications timeline"""
    
    st.markdown("### 💊 Current Medications")
    
    if not medications:
        st.info("No active medications recorded")
        return
    
    for med in medications:
        with st.expander(f"💊 {med.medication_name}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Dosage:** {med.dosage or 'Not specified'}")
                st.write(f"**Frequency:** {med.frequency or 'Not specified'}")
            
            with col2:
                if med.start_date:
                    st.write(f"**Started:** {med.start_date.strftime('%Y-%m-%d')}")
                if med.prescribing_doctor:
                    st.write(f"**Prescribed by:** {med.prescribing_doctor}")
            
            if med.instructions:
                st.info(f"📝 {med.instructions}")

def show_documents_timeline(documents, start_date, end_date):
    """Display documents timeline"""
    
    st.markdown("### 📄 Documents Timeline")
    
    # Filter by date range
    filtered_docs = [d for d in documents 
                     if d.document_date and start_date <= d.document_date <= end_date]
    
    if not filtered_docs:
        st.info("No documents in selected date range")
        return
    
    # Create timeline
    df = pd.DataFrame([
        {
            'Date': d.document_date,
            'Type': d.document_type,
            'Name': d.file_name
        }
        for d in filtered_docs
    ])
    
    df = df.sort_values('Date')
    
    # Group by type
    type_counts = df['Type'].value_counts()
    
    fig = px.bar(
        x=type_counts.index,
        y=type_counts.values,
        labels={'x': 'Document Type', 'y': 'Count'},
        title='Documents by Type'
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Show list
    with st.expander("📋 Document List"):
        st.dataframe(df, use_container_width=True)

def show_trend_analysis(df, test_name):
    """Show trend analysis for test results"""
    
    st.markdown("#### 📈 Trend Analysis")
    
    import numpy as np
    
    values = df['Value'].values
    
    # Calculate statistics
    mean_val = np.mean(values)
    std_val = np.std(values)
    
    # Calculate trend (linear regression)
    x = np.arange(len(values))
    coefficients = np.polyfit(x, values, 1)
    slope = coefficients[0]
    
    # Determine trend
    if abs(slope) < (std_val * 0.1):
        trend = "Stable"
        trend_color = "blue"
    elif slope > 0:
        trend = "Increasing"
        trend_color = "orange"
    else:
        trend = "Decreasing"
        trend_color = "green"
    
    # Calculate percent change
    percent_change = ((values[-1] - values[0]) / values[0]) * 100 if values[0] != 0 else 0
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Trend", trend, delta=f"{percent_change:+.1f}%")
    with col2:
        st.metric("Average", f"{mean_val:.2f}")
    with col3:
        st.metric("Std Deviation", f"{std_val:.2f}")
    
    if abs(percent_change) > 20:
        st.warning(f"⚠️ Significant change detected ({percent_change:+.1f}%). Consider discussing with your doctor.")