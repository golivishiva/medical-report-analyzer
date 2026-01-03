import os
import json
from datetime import datetime
from pathlib import Path
import hashlib

def generate_file_id():
    '''Generate unique file ID based on timestamp'''
    return datetime.now().strftime("%Y%m%d_%H%M%S_%f")

def get_file_hash(file_path):
    '''Calculate MD5 hash of file'''
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def save_json(data, file_path):
    '''Save data as JSON file'''
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)

def load_json(file_path):
    '''Load JSON file'''
    if not os.path.exists(file_path):
        return None
    with open(file_path, 'r') as f:
        return json.load(f)

def format_date(date_str):
    '''Convert date string to standard format'''
    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        return dt.strftime("%B %d, %Y")
    except:
        return date_str

def clean_text(text):
    '''Clean extracted text'''
    # Remove extra whitespace
    text = ' '.join(text.split())
    # Remove special characters
    text = text.replace('\\n', ' ').replace('\\t', ' ')
    return text.strip()

def validate_file_type(filename):
    '''Check if file type is allowed'''
    from utils.config import Config
    ext = Path(filename).suffix.lower()
    return ext in Config.ALLOWED_EXTENSIONS

def format_lab_value(value, unit, ref_range):
    '''Format lab value with unit and reference range'''
    return f"{value} {unit} (Normal: {ref_range})"

def calculate_age(dob):
    '''Calculate age from date of birth'''
    today = datetime.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

def get_status_color(status):
    '''Get color for status indicator'''
    colors = {
        'normal': '#28a745',
        'low': '#ffc107',
        'high': '#fd7e14',
        'critical': '#dc3545'
    }
    return colors.get(status.lower(), '#6c757d')

def truncate_text(text, max_length=100):
    '''Truncate text to specified length'''
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."