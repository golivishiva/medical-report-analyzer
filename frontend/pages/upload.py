# frontend/pages/upload.py
"""
Document Upload Page
Allows users to upload and process medical documents
"""

import streamlit as st
import os
from datetime import datetime
from pathlib import Path

from backend.document_processor import process_document, validate_document
from backend.llm_service import extract_medical_data
from backend.database import db_manager
from backend.vector_db import add_document_to_vectordb
from utils.config import Config
from utils.helpers import generate_file_id

def show_upload_page():
    """Display document upload page"""
    
    st.markdown("<div class='main-header'>📤 Upload Medical Documents</div>", unsafe_allow_html=True)
    
    # Instructions
    with st.expander("ℹ️ How to use this page", expanded=False):
        st.markdown("""
        **Steps:**
        1. Select the type of document you're uploading
        2. Choose a file (PDF, PNG, JPG, JPEG)
        3. Click "Analyze Document" to process
        
        **Supported Documents:**
        - Lab Reports (Blood tests, Urine analysis, etc.)
        - Prescriptions
        - Radiology Reports (X-ray, CT, MRI)
        - Doctor's Notes
        - Discharge Summaries
        
        **Privacy:** All data is stored securely and only you can access it.
        """)
    
    # Document type selection
    col1, col2 = st.columns([2, 1])
    
    with col1:
        doc_type = st.selectbox(
            "📋 Select Document Type",
            ["Lab Report", "Prescription", "Radiology Report", "Doctor's Note", "Discharge Summary", "Other"],
            help="Choose the type of medical document you're uploading"
        )
    
    with col2:
        document_date = st.date_input(
            "📅 Document Date",
            value=datetime.now(),
            help="Date of the medical document"
        )
    
    # File uploader
    st.markdown("### 📎 Upload File")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=['pdf', 'png', 'jpg', 'jpeg'],
        help="Maximum file size: 10MB",
        label_visibility="collapsed"
    )
    
    if uploaded_file:
        # Display file info
        file_size_mb = uploaded_file.size / (1024 * 1024)
        
        col1, col2, col3 = st.columns(3)
        with col1:
            st.info(f"📄 **File:** {uploaded_file.name}")
        with col2:
            st.info(f"📏 **Size:** {file_size_mb:.2f} MB")
        with col3:
            st.info(f"📋 **Type:** {doc_type}")
        
        # Check file size
        if file_size_mb > 10:
            st.error("❌ File size exceeds 10MB limit. Please upload a smaller file.")
            return
        
        # Save uploaded file
        file_id = generate_file_id()
        file_ext = Path(uploaded_file.name).suffix
        filename = f"{file_id}_{uploaded_file.name}"
        file_path = os.path.join(Config.UPLOAD_DIR, filename)
        
        # Write file
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        
        # Preview section
        st.markdown("### 👁️ Preview")
        
        if file_ext.lower() == '.pdf':
            st.info("📄 PDF file uploaded. Click 'Analyze Document' to extract text.")
        else:
            # Show image preview
            st.image(uploaded_file, caption="Uploaded Image", use_container_width=True)
        
        st.markdown("---")
        
        # Process button
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔍 Analyze Document", use_container_width=True, type="primary"):
                process_uploaded_document(file_path, uploaded_file.name, doc_type, document_date)
    
    else:
        # Empty state
        st.markdown("""
        <div class='upload-box'>
            <h3>📂 Drag and drop your file here</h3>
            <p>or click to browse</p>
            <p style='color: #666; font-size: 0.9rem;'>Supported formats: PDF, PNG, JPG, JPEG (max 10MB)</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Recent uploads
    st.markdown("---")
    st.markdown("### 📚 Recent Uploads")
    
    recent_docs = db_manager.get_user_documents(st.session_state.user_id)
    
    if recent_docs:
        for doc in recent_docs[:5]:  # Show last 5
            with st.expander(f"📄 {doc.file_name} - {doc.document_type}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Uploaded:** {doc.upload_date.strftime('%Y-%m-%d %H:%M')}")
                    st.write(f"**Type:** {doc.document_type}")
                with col2:
                    st.write(f"**Status:** {'✅ Processed' if doc.processed else '⏳ Processing'}")
                    if doc.document_date:
                        st.write(f"**Date:** {doc.document_date}")
                
                if doc.processed and doc.extracted_data:
                    if st.button(f"View Details", key=f"view_{doc.id}"):
                        st.json(doc.extracted_data)
    else:
        st.info("📭 No documents uploaded yet. Upload your first document above!")

def process_uploaded_document(file_path, file_name, doc_type, document_date):
    """Process uploaded document with progress tracking"""
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Step 1: Extract text from document
        status_text.text("📄 Step 1/4: Extracting text from document...")
        progress_bar.progress(25)
        
        result = process_document(file_path, doc_type)
        
        if result['status'] != 'success':
            st.error("❌ Failed to extract text from document. Please try with a clearer image or PDF.")
            return
        
        # Validate extraction
        validation = validate_document(result)
        if not validation['is_valid']:
            st.error(f"❌ Document validation failed: {', '.join(validation['errors'])}")
            return
        
        # Step 2: Save document to database
        status_text.text("💾 Step 2/4: Saving document to database...")
        progress_bar.progress(50)
        
        doc = db_manager.save_document(
            user_id=st.session_state.user_id,
            doc_type=doc_type,
            file_path=file_path,
            file_name=file_name,
            file_hash=result['file_hash'],
            document_date=document_date,
            raw_text=result['raw_text']
        )
        
        if not doc:
            st.error("❌ Failed to save document to database")
            return
        
        # Step 3: Extract structured data using LLM
        status_text.text("🤖 Step 3/4: AI is analyzing your document...")
        progress_bar.progress(75)
        
        extracted_data = extract_medical_data(result['raw_text'], doc_type)
        
        if extracted_data:
            # Save extracted data
            import json
            db_manager.update_document_extraction(doc.id, json.dumps(extracted_data))
            
            # Save specific data types to their tables
            if doc_type == "Lab Report" and extracted_data.get('tests'):
                for test in extracted_data.get('tests', []):
                    try:
                        # Parse reference range if available
                        ref_range = test.get('reference_range', '')
                        ref_min, ref_max = None, None
                        
                        if '-' in ref_range:
                            parts = ref_range.split('-')
                            try:
                                ref_min = float(parts[0].strip())
                                ref_max = float(parts[1].strip())
                            except:
                                pass
                        
                        db_manager.save_lab_result(
                            user_id=st.session_state.user_id,
                            document_id=doc.id,
                            test_date=document_date,
                            test_name=test.get('test_name', 'Unknown'),
                            result_value=test.get('result', ''),
                            unit=test.get('unit'),
                            ref_range_min=ref_min,
                            ref_range_max=ref_max,
                            status=test.get('status')
                        )
                    except Exception as e:
                        print(f"Error saving lab result: {e}")
            
            elif doc_type == "Prescription" and extracted_data.get('medications'):
                for med in extracted_data.get('medications', []):
                    try:
                        db_manager.save_medication(
                            user_id=st.session_state.user_id,
                            document_id=doc.id,
                            med_name=med.get('name', 'Unknown'),
                            dosage=med.get('dosage'),
                            frequency=med.get('frequency'),
                            duration=med.get('duration'),
                            doctor=extracted_data.get('doctor_name')
                        )
                    except Exception as e:
                        print(f"Error saving medication: {e}")
        
        # Step 4: Add to vector database for RAG
        status_text.text("🔍 Step 4/4: Indexing for AI search...")
        progress_bar.progress(90)
        
        add_document_to_vectordb(
            user_id=st.session_state.user_id,
            document_id=doc.id,
            text=result['raw_text'],
            document_type=doc_type,
            metadata={'document_date': str(document_date)}
        )
        
        # Complete
        progress_bar.progress(100)
        status_text.empty()
        
        # Show success message with extracted data
        st.success("✅ Document processed successfully!")
        
        st.markdown("### 📊 Extracted Information")
        
        if extracted_data:
            # Display in tabs
            tab1, tab2 = st.tabs(["📋 Structured Data", "📄 Raw Text"])
            
            with tab1:
                st.json(extracted_data)
            
            with tab2:
                with st.expander("View extracted text"):
                    st.text(result['raw_text'][:1000] + "..." if len(result['raw_text']) > 1000 else result['raw_text'])
        
        # Show validation info
        if validation['warnings']:
            with st.expander("⚠️ Validation Warnings"):
                for warning in validation['warnings']:
                    st.warning(warning)
        
        st.balloons()
        
    except Exception as e:
        st.error(f"❌ Error processing document: {e}")
        import traceback
        with st.expander("Error Details"):
            st.code(traceback.format_exc())
    
    finally:
        progress_bar.empty()
        status_text.empty()