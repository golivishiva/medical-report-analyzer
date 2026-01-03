# 🏥 Medical Report Analyzer

**AI-Powered Health Data Analysis & Management System**

An intelligent web application that helps patients understand medical reports, track health trends, and interact with their health data using AI.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.31-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

---

## ✨ Features

### 📤 **Smart Document Processing**

* Upload PDFs and images of medical reports
* OCR for scanned documents (Tesseract)
* AI-powered data extraction (Ollama/Llama 3.2)
* Automatic categorization and storage

### 📊 **Interactive Health Timeline**

* Visualize lab results over time
* Track vital signs with charts
* Identify health trends
* Compare multiple test results

### 💬 **AI Health Assistant**

* Ask questions about your health data
* Get explanations of medical terms
* RAG (Retrieval Augmented Generation) for accurate context
* Powered by local Llama 3.2 model

### ⚠️ **Intelligent Health Alerts**

* Automatic anomaly detection
* Threshold-based warnings
* Trend analysis
* Severity classification

### 🔒 **Privacy-Focused**

* All data stored locally
* No cloud dependencies
* Encrypted database
* Complete user control

---

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **Ollama** (for local LLM)
3. **Tesseract OCR**

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/yourusername/medical-report-analyzer.git
cd medical-report-analyzer

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install Ollama
# Visit: https://ollama.ai/download
# Download and install for your OS

# 5. Pull Llama 3.2 model
ollama pull llama3.2

# 6. Install Tesseract OCR
# Ubuntu/Debian: sudo apt-get install tesseract-ocr
# macOS: brew install tesseract
# Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
```

### Running the Application

```bash
# Start the application
python run.py

# OR manually
streamlit run frontend/app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 📁 Project Structure

```
medical-report-analyzer/
│
├── 📂 backend/                    # Core processing logic
│   ├── database.py                # SQLAlchemy ORM & database operations
│   ├── document_processor.py     # OCR & PDF text extraction
│   ├── llm_service.py            # Ollama LLM integration
│   ├── medical_apis.py           # Free medical APIs (RxNorm, ICD-10, PubMed)
│   ├── anomaly_detector.py       # Health alerts & trend analysis
│   └── vector_db.py              # ChromaDB for RAG
│
├── 📂 frontend/                   # Streamlit web interface
│   ├── app.py                    # Main application entry point
│   └── pages/                    # Individual page modules
│       ├── upload.py             # Document upload & processing
│       ├── timeline.py           # Health timeline visualization
│       ├── chatbot.py            # AI assistant chat interface
│       ├── alerts.py             # Health alerts dashboard
│       ├── records.py            # Medical records viewer
│       └── settings.py           # User settings & preferences
│
├── 📂 utils/                      # Utilities & configuration
│   ├── config.py                 # Application configuration
│   ├── prompts.py                # LLM prompt templates
│   └── helpers.py                # Helper functions
│
├── 📂 data/                       # Data storage
│   ├── uploads/                  # Uploaded medical documents
│   ├── database/                 # SQLite database files
│   └── vector_store/             # ChromaDB vector embeddings
│
├── requirements.txt               # Python dependencies
├── .env                          # Environment variables
├── .gitignore                    # Git ignore rules
├── run.py                        # Application launcher
└── README.md                     # This file
```

---

## 🔧 Configuration

### Environment Variables (`.env`)

```env
# Application Settings
APP_NAME=Medical Report Analyzer
DEBUG=True

# Database
DATABASE_URL=sqlite:///data/database/medical.db

# Ollama Settings
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Vector Database
VECTOR_DB_PATH=data/vector_store

# File Upload
UPLOAD_DIR=data/uploads
MAX_FILE_SIZE=10485760  # 10MB

# API Endpoints (All FREE)
RXNORM_API=https://rxnav.nlm.nih.gov/REST
ICD10_API=https://clinicaltables.nlm.nih.gov/api/icd10cm/v3/search
PUBMED_API=https://eutils.ncbi.nlm.nih.gov/entrez/eutils
```

---

## 🧪 Testing

### Test Individual Modules

```bash
# Test database
python backend/database.py

# Test document processor
python backend/document_processor.py

# Test LLM service
python backend/llm_service.py

# Test medical APIs
python backend/medical_apis.py

# Test anomaly detector
python backend/anomaly_detector.py

# Test vector database
python backend/vector_db.py
```

---

## 📚 Usage Guide

### 1. **Upload Medical Documents**

* Select document type (Lab Report, Prescription, etc.)
* Upload PDF or image file
* Click "Analyze Document"
* AI extracts structured data automatically

### 2. **View Health Timeline**

* Interactive charts for lab results
* Track trends over time
* Compare multiple test results
* Export data for sharing

### 3. **Chat with AI Assistant**

* Ask questions about your health data
* Get explanations of medical terms
* Understand test results
* Track medication schedules

### 4. **Monitor Health Alerts**

* Automatic anomaly detection
* Get notified of concerning trends
* Threshold-based warnings
* Acknowledge and track alerts

### 5. **Manage Medical Records**

* View all uploaded documents
* Search through records
* Filter by type and date
* Export data

---

## 🔬 Technology Stack

### Backend

* **Python 3.8+** - Core programming language
* **SQLAlchemy** - Database ORM
* **Tesseract OCR** - Optical character recognition
* **PyPDF2** - PDF text extraction
* **OpenCV** - Image preprocessing
* **Ollama** - Local LLM inference
* **ChromaDB** - Vector database for RAG
* **LangChain** - LLM orchestration

### Frontend

* **Streamlit** - Web framework
* **Plotly** - Interactive charts
* **Pandas** - Data manipulation

### Free Medical APIs

* **RxNorm** - Drug information
* **ICD-10** - Disease classification
* **PubMed** - Medical research
* **FDA Drug Database** - Medication data

---

## 🎯 Key Features Explained

### AI-Powered Extraction

Uses Ollama (Llama 3.2) to extract structured data from unstructured medical documents:

* Patient information
* Test results with values and units
* Reference ranges
* Medications with dosages
* Doctor recommendations

### RAG (Retrieval Augmented Generation)

Combines vector search with LLM generation for accurate, context-aware responses:

1. User asks a question
2. System searches vector database for relevant medical records
3. Retrieved context is sent to LLM
4. LLM generates accurate answer based on user's data

### Anomaly Detection

Multiple methods for detecting health issues:

* **Threshold Detection** : Flags values outside normal ranges
* **Trend Analysis** : Identifies concerning patterns over time
* **Outlier Detection** : Uses statistical methods (IQR)
* **Severity Classification** : Critical, High, Medium, Low

---

## 🔐 Privacy & Security

* ✅  **Local Storage** : All data stored on your machine
* ✅  **Local AI** : LLM runs locally via Ollama
* ✅  **No Cloud** : No data sent to external servers
* ✅  **Encrypted** : Database uses encryption
* ✅  **Open Source** : Fully auditable code

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](https://claude.ai/chat/LICENSE) file for details.

---

## 🙏 Acknowledgments

* **Ollama** - For making local LLM inference easy
* **Tesseract OCR** - For excellent open-source OCR
* **Streamlit** - For the amazing web framework
* **NIH/NLM** - For free medical APIs
* **Open-source community** - For all the amazing tools

---

## 📞 Support

* 📧 Email: your.email@example.com
* 🐛 Issues: [GitHub Issues](https://github.com/yourusername/medical-report-analyzer/issues)
* 📖 Docs: [Wiki](https://github.com/yourusername/medical-report-analyzer/wiki)

---

## 🗺️ Roadmap

### v1.1 (Coming Soon)

* [ ] Mobile app (React Native)
* [ ] Wearable device integration
* [ ] Multi-language support
* [ ] Voice input for reports

### v1.2

* [ ] Telemedicine integration
* [ ] Family health management
* [ ] Medication reminders
* [ ] Insurance claim tracking

### v2.0

* [ ] Predictive health analytics
* [ ] ML models for risk prediction
* [ ] Integration with hospital systems
* [ ] Advanced data visualization

---

**Made with ❤️ for better healthcare accessibility**
