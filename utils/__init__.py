# utils/__init__.py
"""
Medical Report Analyzer - Utilities Package
Configuration, prompts, and helper functions
"""

from .config import Config
from .helpers import (
    generate_file_id,
    get_file_hash,
    save_json,
    load_json,
    format_date,
    clean_text,
    validate_file_type,
    format_lab_value,
    calculate_age,
    get_status_color,
    truncate_text
)
from .prompts import (
    LAB_REPORT_PROMPT,
    PRESCRIPTION_PROMPT,
    RADIOLOGY_PROMPT,
    MEDICAL_QA_PROMPT,
    EXPLANATION_PROMPT,
    SUMMARY_PROMPT
)

__all__ = [
    # Config
    'Config',
    
    # Helpers
    'generate_file_id',
    'get_file_hash',
    'save_json',
    'load_json',
    'format_date',
    'clean_text',
    'validate_file_type',
    'format_lab_value',
    'calculate_age',
    'get_status_color',
    'truncate_text',
    
    # Prompts
    'LAB_REPORT_PROMPT',
    'PRESCRIPTION_PROMPT',
    'RADIOLOGY_PROMPT',
    'MEDICAL_QA_PROMPT',
    'EXPLANATION_PROMPT',
    'SUMMARY_PROMPT',
]