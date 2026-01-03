import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables
load_dotenv()

class Config:
    # Application
    APP_NAME = os.getenv("APP_NAME", "Medical Report Analyzer")
    DEBUG = os.getenv("DEBUG", "True") == "True"
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/database/medical.db")
    
    # Ollama
    OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
    
    # Paths
    PROJECT_ROOT = Path(__file__).parent.parent
    DATA_DIR = PROJECT_ROOT / "data"
    UPLOAD_DIR = DATA_DIR / "uploads"
    VECTOR_DB_PATH = DATA_DIR / "vector_store"
    
    # File Upload
    MAX_FILE_SIZE = int(os.getenv("MAX_FILE_SIZE", 10485760))  # 10MB
    ALLOWED_EXTENSIONS = ['.pdf', '.png', '.jpg', '.jpeg']
    
    # Medical APIs
    RXNORM_API = os.getenv("RXNORM_API", "https://rxnav.nlm.nih.gov/REST")
    ICD10_API = os.getenv("ICD10_API", "https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search")
    PUBMED_API = os.getenv("PUBMED_API", "https://eutils.ncbi.nlm.nih.gov/entrez/eutils")
    
    # LLM Settings
    LLM_TEMPERATURE = 0.1
    LLM_MAX_TOKENS = 2000
    
    @classmethod
    def create_directories(cls):
        '''Create necessary directories if they don't exist'''
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.UPLOAD_DIR.mkdir(exist_ok=True)
        cls.VECTOR_DB_PATH.mkdir(exist_ok=True)

# Initialize directories
Config.create_directories()