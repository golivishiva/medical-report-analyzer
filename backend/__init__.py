# backend/__init__.py
"""
Medical Report Analyzer - Backend Package
Initializes all backend services and makes them easily importable
"""

from .database import db_manager, DatabaseManager
from .document_processor import processor, process_document, validate_document
from .llm_service import llm_service, extract_medical_data, ask_medical_question, explain_term
from .medical_apis import medical_apis, lookup_drug, lookup_disease, search_medical_research
from .anomaly_detector import anomaly_detector, check_health, analyze_test_trend
from .vector_db import vector_db, add_document_to_vectordb, search_medical_context, get_rag_context

__version__ = "1.0.0"
__author__ = "Your Name"

# Define what gets imported with "from backend import *"
__all__ = [
    # Database
    'db_manager',
    'DatabaseManager',
    
    # Document Processing
    'processor',
    'process_document',
    'validate_document',
    
    # LLM Service
    'llm_service',
    'extract_medical_data',
    'ask_medical_question',
    'explain_term',
    
    # Medical APIs
    'medical_apis',
    'lookup_drug',
    'lookup_disease',
    'search_medical_research',
    
    # Anomaly Detection
    'anomaly_detector',
    'check_health',
    'analyze_test_trend',
    
    # Vector Database
    'vector_db',
    'add_document_to_vectordb',
    'search_medical_context',
    'get_rag_context',
]

print("✅ Backend package loaded successfully")