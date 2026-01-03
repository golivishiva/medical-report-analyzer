# frontend/pages/chatbot.py
"""
AI Health Assistant (Chatbot) Page
Ask questions about your health data and get AI-powered answers
"""

import streamlit as st
from datetime import datetime

from backend.llm_service import ask_medical_question, explain_term
from backend.vector_db import get_rag_context
from backend.database import db_manager

def show_chatbot_page():
    """Display AI health assistant chatbot page"""
    
    st.markdown("<div class='main-header'>💬 AI Health Assistant</div>", unsafe_allow_html=True)
    
    # Info banner
    st.info("""
    🤖 **AI Assistant powered by Llama 3.2**  
    Ask me anything about your health data! I can explain test results, track trends, and answer medical questions.
    
    ⚠️ **Disclaimer:** This AI provides information only. Always consult healthcare professionals for medical advice.
    """)
    
    # Suggested questions
    with st.expander("💡 Suggested Questions"):
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("""
            **About Your Health:**
            - What were my recent lab results?
            - Has my glucose level changed over time?
            - What medications am I currently taking?
            - Show me my blood pressure trends
            """)
        
        with col2:
            st.markdown("""
            **Medical Information:**
            - What is hemoglobin and why is it important?
            - What causes high cholesterol?
            - Explain my latest lab report
            - What should I know about my medications?
            """)
    
    st.markdown("---")
    
    # Chat interface
    st.markdown("### 💬 Chat")
    
    # Initialize chat history in session state
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Custom CSS for chat messages
    st.markdown("""
    <style>
        .chat-message {
            padding: 1.2rem;
            border-radius: 10px;
            margin: 0.8rem 0;
            line-height: 1.6;
        }
        
        .user-message {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white !important;
            margin-left: 2rem;
            border: 2px solid #667eea;
        }
        
        .user-message strong {
            color: #fff !important;
            font-size: 1.1rem;
        }
        
        .assistant-message {
            background: #2d3748;
            color: #e2e8f0 !important;
            margin-right: 2rem;
            border: 2px solid #4a5568;
        }
        
        .assistant-message strong {
            color: #90cdf4 !important;
            font-size: 1.1rem;
        }
    </style>
    """, unsafe_allow_html=True)
    
    # Display chat history
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_history:
            if message['role'] == 'user':
                st.markdown(f"""
                <div class='chat-message user-message'>
                    <strong>You:</strong><br>
                    {message['content']}
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown(f"""
                <div class='chat-message assistant-message'>
                    <strong>🤖 AI Assistant:</strong><br>
                    {message['content']}
                </div>
                """, unsafe_allow_html=True)
    
    # Input area
    st.markdown("---")
    
    # Custom CSS for better input visibility
    st.markdown("""
    <style>
        /* Fix chat input visibility */
        .stTextInput > div > div > input {
            background-color: #ffffff !important;
            color: #000000 !important;
            border: 2px solid #1f77b4 !important;
            padding: 12px !important;
            font-size: 16px !important;
        }
        .stTextInput > div > div > input::placeholder {
            color: #666666 !important;
        }
        .stTextInput > div > div > input:focus {
            border-color: #667eea !important;
            box-shadow: 0 0 0 2px rgba(102, 126, 234, 0.2) !important;
        }
    </style>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([5, 1])
    
    with col1:
        user_input = st.text_input(
            "Ask a question...",
            placeholder="e.g., What were my glucose levels last month?",
            key="chat_input",
            label_visibility="collapsed"
        )
    
    with col2:
        send_button = st.button("Send", use_container_width=True, type="primary")
    
    # Quick action buttons
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        if st.button("📊 Latest Results", use_container_width=True):
            user_input = "What are my latest lab results?"
            send_button = True
    
    with col2:
        if st.button("💊 My Medications", use_container_width=True):
            user_input = "What medications am I currently taking?"
            send_button = True
    
    with col3:
        if st.button("📈 Health Trends", use_container_width=True):
            user_input = "Show me any concerning trends in my health data"
            send_button = True
    
    with col4:
        if st.button("🔄 Clear Chat", use_container_width=True):
            st.session_state.chat_history = []
            st.rerun()
    
    # Process user input
    if send_button and user_input:
        process_chat_message(user_input)
        st.rerun()

def process_chat_message(user_message):
    """Process user's chat message and generate AI response"""
    
    # Add user message to history
    st.session_state.chat_history.append({
        'role': 'user',
        'content': user_message,
        'timestamp': datetime.now()
    })
    
    try:
        # Get relevant context from user's medical data
        context = get_rag_context(st.session_state.user_id, user_message)
        
        # If no context found, try to get recent data manually
        if not context or len(context) < 100:
            context = build_manual_context(user_message)
        
        # Generate AI response
        with st.spinner("🤖 AI is thinking..."):
            response = ask_medical_question(user_message, context)
        
        # Add AI response to history
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': response,
            'timestamp': datetime.now()
        })
    
    except Exception as e:
        error_message = f"I apologize, but I encountered an error: {str(e)}. Please try rephrasing your question."
        st.session_state.chat_history.append({
            'role': 'assistant',
            'content': error_message,
            'timestamp': datetime.now()
        })

def build_manual_context(user_message):
    """Build context manually from database if vector search fails"""
    
    context_parts = []
    user_id = st.session_state.user_id
    
    # Get recent lab results
    lab_results = db_manager.get_user_lab_results(user_id)
    if lab_results:
        context_parts.append("=== RECENT LAB RESULTS ===")
        for result in lab_results[:10]:  # Last 10 results
            context_parts.append(
                f"{result.test_name}: {result.result_value} {result.unit or ''} "
                f"(Date: {result.test_date}, Status: {result.status or 'Unknown'})"
            )
    
    # Get active medications
    medications = db_manager.get_active_medications(user_id)
    if medications:
        context_parts.append("\n=== ACTIVE MEDICATIONS ===")
        for med in medications[:10]:
            context_parts.append(
                f"{med.medication_name} - {med.dosage or ''} {med.frequency or ''}"
            )
    
    # Get vital signs
    vital_signs = db_manager.get_vital_signs_history(user_id, days=30)
    if vital_signs:
        context_parts.append("\n=== RECENT VITAL SIGNS ===")
        latest = vital_signs[0]
        if latest.blood_pressure_systolic:
            context_parts.append(f"Blood Pressure: {latest.blood_pressure_systolic}/{latest.blood_pressure_diastolic} mmHg")
        if latest.heart_rate:
            context_parts.append(f"Heart Rate: {latest.heart_rate} BPM")
        if latest.temperature:
            context_parts.append(f"Temperature: {latest.temperature}°C")
    
    # Get user stats
    stats = db_manager.get_user_stats(user_id)
    context_parts.append(f"\n=== SUMMARY ===")
    context_parts.append(f"Total Documents: {stats['total_documents']}")
    context_parts.append(f"Total Lab Results: {stats['total_lab_results']}")
    context_parts.append(f"Active Medications: {stats['active_medications']}")
    
    return "\n".join(context_parts) if context_parts else "No medical data available yet."