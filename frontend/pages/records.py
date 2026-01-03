# frontend/pages/records.py
"""
Medical Records Page
View and manage all medical records, documents, and health data
"""

import streamlit as st
import json
from datetime import datetime
from backend.database import db_manager

def show_records_page():
    """Display medical records page"""
    
    st.markdown("<div class='main-header'>📋 Medical Records</div>", unsafe_allow_html=True)
    
    # Quick stats
    stats = db_manager.get_user_stats(st.session_state.user_id)
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("📄 Documents", stats['total_documents'])
    with col2:
        st.metric("🔬 Lab Results", stats['total_lab_results'])
    with col3:
        st.metric("💊 Medications", stats['active_medications'])
    with col4:
        st.metric("⚠️ Alerts", stats['unread_alerts'])
    
    st.markdown("---")
    
    # Filters
    col1, col2, col3 = st.columns(3)
    
    with col1:
        record_type = st.selectbox(
            "Filter by Type",
            ["All Records", "Lab Results", "Medications", "Documents", "Vital Signs"]
        )
    
    with col2:
        sort_by = st.selectbox(
            "Sort by",
            ["Date (Newest First)", "Date (Oldest First)", "Type", "Name"]
        )
    
    with col3:
        search = st.text_input("🔍 Search", placeholder="Search records...")
    
    st.markdown("---")
    
    # Display records based on selection
    if record_type in ["All Records", "Lab Results"]:
        show_lab_results_section(search, sort_by)
    
    if record_type in ["All Records", "Medications"]:
        show_medications_section(search, sort_by)
    
    if record_type in ["All Records", "Documents"]:
        show_documents_section(search, sort_by)
    
    if record_type in ["All Records", "Vital Signs"]:
        show_vital_signs_section(search, sort_by)

def show_lab_results_section(search_term, sort_by):
    """Display lab results section"""
    
    st.markdown("### 🔬 Lab Results")
    
    lab_results = db_manager.get_user_lab_results(st.session_state.user_id)
    
    if not lab_results:
        st.info("📭 No lab results recorded yet. Upload a lab report to get started!")
        return
    
    # Filter by search term
    if search_term:
        lab_results = [r for r in lab_results if search_term.lower() in r.test_name.lower()]
    
    # Sort
    if sort_by == "Date (Oldest First)":
        lab_results = sorted(lab_results, key=lambda x: x.test_date)
    elif sort_by == "Name":
        lab_results = sorted(lab_results, key=lambda x: x.test_name)
    else:  # Newest first (default)
        lab_results = sorted(lab_results, key=lambda x: x.test_date, reverse=True)
    
    # Display count
    st.caption(f"Showing {min(len(lab_results), 20)} of {len(lab_results)} results")
    
    # Display results
    for result in lab_results[:20]:  # Show first 20
        status_color = {
            'normal': '🟢',
            'low': '🟡',
            'high': '🟠',
            'critical': '🔴'
        }.get(result.status, '⚪')
        
        with st.expander(f"{status_color} {result.test_name} - {result.test_date}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Result:** {result.result_value} {result.unit or ''}  
                **Date:** {result.test_date}  
                **Status:** {status_color} {result.status.title() if result.status else 'Unknown'}
                """)
            
            with col2:
                if result.reference_range_text:
                    st.markdown(f"**Normal Range:** {result.reference_range_text}")
                elif result.reference_range_min and result.reference_range_max:
                    st.markdown(f"**Normal Range:** {result.reference_range_min} - {result.reference_range_max}")
                
                if result.notes:
                    st.info(f"📝 {result.notes}")
            
            # Action buttons
            col_a, col_b, col_c = st.columns(3)
            with col_a:
                if st.button("📊 View Trend", key=f"trend_{result.id}"):
                    st.session_state.current_page = "📊 Health Timeline"
                    st.rerun()
            with col_b:
                if st.button("💬 Ask AI", key=f"ask_{result.id}"):
                    st.session_state.current_page = "💬 AI Assistant"
                    st.rerun()

def show_medications_section(search_term, sort_by):
    """Display medications section"""
    
    st.markdown("### 💊 Medications")
    
    medications = db_manager.get_active_medications(st.session_state.user_id)
    
    if not medications:
        st.info("📭 No active medications recorded. Upload a prescription to add medications!")
        return
    
    # Filter by search term
    if search_term:
        medications = [m for m in medications if search_term.lower() in m.medication_name.lower()]
    
    # Sort
    if sort_by == "Name":
        medications = sorted(medications, key=lambda x: x.medication_name)
    elif sort_by == "Date (Oldest First)":
        medications = sorted(medications, key=lambda x: x.start_date or datetime.min)
    elif sort_by == "Date (Newest First)":
        medications = sorted(medications, key=lambda x: x.start_date or datetime.min, reverse=True)
    
    st.caption(f"Showing {len(medications)} active medication(s)")
    
    # Display medications
    for med in medications:
        with st.expander(f"💊 {med.medication_name}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Dosage:** {med.dosage or 'Not specified'}  
                **Frequency:** {med.frequency or 'Not specified'}  
                **Route:** {med.route or 'Oral'}
                """)
            
            with col2:
                if med.start_date:
                    st.markdown(f"**Started:** {med.start_date}")
                if med.end_date:
                    st.markdown(f"**Ends:** {med.end_date}")
                if med.prescribing_doctor:
                    st.markdown(f"**Prescribed by:** {med.prescribing_doctor}")
            
            if med.instructions:
                st.info(f"📝 **Instructions:** {med.instructions}")
            
            # Action buttons
            col_a, col_b = st.columns(2)
            with col_a:
                if st.button("ℹ️ Drug Info", key=f"info_{med.id}"):
                    from backend.medical_apis import lookup_drug
                    with st.spinner("Looking up drug information..."):
                        info = lookup_drug(med.medication_name)
                        st.json(info)
            with col_b:
                if st.button("⚠️ Mark Inactive", key=f"inactive_{med.id}"):
                    # Update medication status
                    st.warning("This would mark the medication as inactive (not implemented in demo)")

def show_documents_section(search_term, sort_by):
    """Display documents section"""
    
    st.markdown("### 📄 Uploaded Documents")
    
    documents = db_manager.get_user_documents(st.session_state.user_id)
    
    if not documents:
        st.info("📭 No documents uploaded yet. Go to Upload Documents to add your first document!")
        return
    
    # Filter by search term
    if search_term:
        documents = [d for d in documents if search_term.lower() in d.file_name.lower() or 
                     search_term.lower() in d.document_type.lower()]
    
    # Sort
    if sort_by == "Type":
        documents = sorted(documents, key=lambda x: x.document_type)
    elif sort_by == "Name":
        documents = sorted(documents, key=lambda x: x.file_name)
    elif sort_by == "Date (Oldest First)":
        documents = sorted(documents, key=lambda x: x.upload_date)
    else:  # Newest first (default)
        documents = sorted(documents, key=lambda x: x.upload_date, reverse=True)
    
    st.caption(f"Showing {min(len(documents), 20)} of {len(documents)} document(s)")
    
    # Display documents
    for doc in documents[:20]:  # Show first 20
        doc_type_emoji = {
            'Lab Report': '🔬',
            'Prescription': '💊',
            'Radiology Report': '🏥',
            "Doctor's Note": '📝',
            'Discharge Summary': '📋'
        }.get(doc.document_type, '📄')
        
        with st.expander(f"{doc_type_emoji} {doc.file_name}"):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                **Type:** {doc.document_type}  
                **Uploaded:** {doc.upload_date.strftime('%Y-%m-%d %H:%M')}  
                **Status:** {'✅ Processed' if doc.processed else '⏳ Processing'}
                """)
            
            with col2:
                if doc.document_date:
                    st.markdown(f"**Document Date:** {doc.document_date}")
                if doc.source:
                    st.markdown(f"**Source:** {doc.source}")
                if doc.raw_text:
                    st.markdown(f"**Text Length:** {len(doc.raw_text)} characters")
            
            # Show extracted data
            if doc.extracted_data:
                if st.button("📊 View Extracted Data", key=f"view_extracted_{doc.id}"):
                    try:
                        data = json.loads(doc.extracted_data)
                        st.json(data)
                    except:
                        st.text(doc.extracted_data)
            
            # Show raw text preview
            if doc.raw_text:
                with st.expander("📄 View Text Preview"):
                    preview = doc.raw_text[:500] + "..." if len(doc.raw_text) > 500 else doc.raw_text
                    st.text(preview)

def show_vital_signs_section(search_term, sort_by):
    """Display vital signs section"""
    
    st.markdown("### ❤️ Vital Signs History")
    
    vital_signs = db_manager.get_vital_signs_history(st.session_state.user_id, days=90)
    
    if not vital_signs:
        st.info("📭 No vital signs recorded yet.")
        
        # Add manual entry form
        st.markdown("#### ➕ Add Vital Signs Manually")
        
        with st.form("add_vitals_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                bp_systolic = st.number_input("Blood Pressure (Systolic)", min_value=60, max_value=200, value=120)
                bp_diastolic = st.number_input("Blood Pressure (Diastolic)", min_value=40, max_value=120, value=80)
                heart_rate = st.number_input("Heart Rate (BPM)", min_value=40, max_value=200, value=75)
            
            with col2:
                temperature = st.number_input("Temperature (°C)", min_value=35.0, max_value=42.0, value=36.6, step=0.1)
                weight = st.number_input("Weight (kg)", min_value=20.0, max_value=200.0, value=70.0, step=0.1)
                oxygen = st.number_input("Oxygen Saturation (%)", min_value=70, max_value=100, value=98)
            
            if st.form_submit_button("💾 Save Vital Signs", use_container_width=True):
                db_manager.save_vital_signs(
                    user_id=st.session_state.user_id,
                    blood_pressure_systolic=bp_systolic,
                    blood_pressure_diastolic=bp_diastolic,
                    heart_rate=heart_rate,
                    temperature=temperature,
                    weight=weight,
                    oxygen_saturation=oxygen
                )
                st.success("✅ Vital signs saved!")
                st.rerun()
        
        return
    
    # Sort
    if sort_by == "Date (Oldest First)":
        vital_signs = sorted(vital_signs, key=lambda x: x.measurement_date)
    else:  # Newest first (default)
        vital_signs = sorted(vital_signs, key=lambda x: x.measurement_date, reverse=True)
    
    st.caption(f"Showing {min(len(vital_signs), 20)} of {len(vital_signs)} record(s)")
    
    # Display vital signs
    for vital in vital_signs[:20]:  # Show first 20
        with st.expander(f"❤️ {vital.measurement_date.strftime('%Y-%m-%d %H:%M')}"):
            col1, col2, col3 = st.columns(3)
            
            with col1:
                if vital.blood_pressure_systolic:
                    st.metric("Blood Pressure", f"{vital.blood_pressure_systolic}/{vital.blood_pressure_diastolic}")
                if vital.heart_rate:
                    st.metric("Heart Rate", f"{vital.heart_rate} BPM")
            
            with col2:
                if vital.temperature:
                    st.metric("Temperature", f"{vital.temperature}°C")
                if vital.oxygen_saturation:
                    st.metric("O₂ Saturation", f"{vital.oxygen_saturation}%")
            
            with col3:
                if vital.weight:
                    st.metric("Weight", f"{vital.weight} kg")
                if vital.bmi:
                    st.metric("BMI", f"{vital.bmi:.1f}")