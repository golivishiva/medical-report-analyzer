# ============================================================================
# frontend/__init__.py
# ============================================================================

"""
Medical Report Analyzer - Frontend Package
Streamlit-based web interface
"""

__version__ = "1.0.0"


# ============================================================================
# frontend/pages/__init__.py
# ============================================================================

"""
Frontend Pages Package
Individual page modules for the Streamlit application
"""

from .upload import show_upload_page
from .timeline import show_timeline_page
from .chatbot import show_chatbot_page
from .alerts import show_alerts_page
from .records import show_records_page
from .settings import show_settings_page

__all__ = [
    'show_upload_page',
    'show_timeline_page',
    'show_chatbot_page',
    'show_alerts_page',
    'show_records_page',
    'show_settings_page',
]