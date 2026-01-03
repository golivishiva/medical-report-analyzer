# backend/document_processor.py
"""
Document processing module: OCR, PDF extraction, and text preprocessing
Handles PDF and image files, extracts text, and prepares for LLM processing
"""

import os
import pytesseract
from PIL import Image
from pypdf import PdfReader
import cv2
import numpy as np
from pathlib import Path
import json
from datetime import datetime
import re

from utils.config import Config
from utils.helpers import clean_text, get_file_hash

# Optional dependency for PDF to image conversion
try:
    from pdf2image import convert_from_path  # type: ignore
    HAS_PDF2IMAGE = True
except ImportError:
    HAS_PDF2IMAGE = False
    convert_from_path = None  # type: ignore

class DocumentProcessor:
    """Process medical documents (PDF, images) and extract text"""
    
    def __init__(self):
        self.supported_formats = ['.pdf', '.png', '.jpg', '.jpeg']
        
        # Configure tesseract path for Windows
        # IMPORTANT: Update this path to where Tesseract is installed on your system
        import platform
        if platform.system() == 'Windows':
            # Default installation path
            pytesseract.pytesseract.tesseract_cmd = r'C:\Your\Custom\Path\tesseract.exe'
            
            # If installed in a custom location, uncomment and update the path below:
            # pytesseract.pytesseract.tesseract_cmd = r'C:\Your\Custom\Path\tesseract.exe'
        
    def process_document(self, file_path, document_type):
        """
        Main processing function
        Returns: dict with extracted text and metadata
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_ext}")
        
        print(f"📄 Processing {file_ext} file: {Path(file_path).name}")
        
        # Extract text based on file type
        if file_ext == '.pdf':
            text = self._extract_from_pdf(file_path)
        else:
            text = self._extract_from_image(file_path)
        
        # Clean and preprocess text
        text = clean_text(text)
        
        # Calculate file hash
        file_hash = get_file_hash(file_path)
        
        # Extract basic entities
        entities = self.extract_medical_entities(text)
        
        result = {
            'file_path': file_path,
            'file_name': Path(file_path).name,
            'file_hash': file_hash,
            'document_type': document_type,
            'raw_text': text,
            'text_length': len(text),
            'processed_date': datetime.now().isoformat(),
            'status': 'success' if text else 'no_text_found',
            'entities': entities
        }
        
        return result
    
    def _extract_from_pdf(self, pdf_path):
        """Extract text from PDF file"""
        text = ""
        
        try:
            print("  📖 Attempting digital PDF extraction...")
            # Try digital PDF extraction first
            with open(pdf_path, 'rb') as file:
                reader = PdfReader(file)
                num_pages = len(reader.pages)
                print(f"  📄 PDF has {num_pages} pages")
                
                for page_num in range(num_pages):
                    page = reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                        print(f"    ✓ Page {page_num + 1}: {len(page_text)} characters")
            
            # If no text extracted, it might be a scanned PDF
            if len(text.strip()) < 50:
                print("  ⚠️ Digital extraction failed (scanned PDF), trying OCR...")
                text = self._ocr_pdf(pdf_path)
        
        except Exception as e:
            print(f"  ❌ Error extracting PDF: {e}")
            return ""
        
        print(f"  ✅ Extracted {len(text)} characters from PDF")
        return text
    
    def _ocr_pdf(self, pdf_path):
        """OCR a scanned PDF"""
        try:
            # Try to use pdf2image if available
            try:
                from pdf2image import convert_from_path  # type: ignore
                print("  🖼️ Converting PDF to images...")
                
                images = convert_from_path(pdf_path, dpi=300)
                text = ""
                
                for i, image in enumerate(images):
                    print(f"    OCR on page {i+1}...")
                    page_text = self._ocr_image(image)
                    text += f"\n--- Page {i+1} ---\n{page_text}\n"
                
                return text
                
            except ImportError:
                print("  ⚠️ pdf2image not installed")
                print("     Install with: pip install pdf2image")
                print("     Also requires poppler-utils:")
                print("       Ubuntu/Debian: sudo apt-get install poppler-utils")
                print("       macOS: brew install poppler")
                print("       Windows: https://github.com/oschwartz10612/poppler-windows/releases/")
                return ""
        
        except Exception as e:
            print(f"  ❌ OCR PDF error: {e}")
            return ""
    
    def _extract_from_image(self, image_path):
        """Extract text from image using OCR"""
        try:
            print("  🖼️ Loading image...")
            # Load image
            image = Image.open(image_path)
            
            print(f"    Image size: {image.size}")
            print("  🔧 Preprocessing image...")
            
            # Preprocess image for better OCR
            image = self._preprocess_image(image)
            
            print("  🔍 Performing OCR...")
            # Perform OCR
            text = self._ocr_image(image)
            
            print(f"  ✅ Extracted {len(text)} characters from image")
            return text
        
        except Exception as e:
            print(f"  ❌ Error extracting from image: {e}")
            return ""
    
    def _preprocess_image(self, image):
        """Preprocess image for better OCR accuracy"""
        try:
            # Convert PIL Image to numpy array
            img = np.array(image)
            
            # Convert to grayscale if needed
            if len(img.shape) == 3:
                img = cv2.cvtColor(img, cv2.COLOR_RGB2GRAY)
            
            # Resize if image is too small
            height, width = img.shape
            if height < 800:
                scale = 800 / height
                new_width = int(width * scale)
                img = cv2.resize(img, (new_width, 800))
                print(f"    Resized to: {img.shape}")
            
            # Apply thresholding to get better contrast
            img = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
            
            # Denoise
            img = cv2.fastNlMeansDenoising(img, None, 10, 7, 21)
            
            # Dilation and erosion to remove noise
            kernel = np.ones((1, 1), np.uint8)
            img = cv2.dilate(img, kernel, iterations=1)
            img = cv2.erode(img, kernel, iterations=1)
            
            print("    ✓ Preprocessing complete")
            
            # Convert back to PIL Image
            return Image.fromarray(img)
        
        except Exception as e:
            print(f"    ⚠️ Preprocessing error: {e}, using original")
            return image
    
    def _ocr_image(self, image):
        """Perform OCR on image"""
        try:
            # Configure tesseract for better medical document recognition
            custom_config = r'--oem 3 --psm 6'
            
            # PSM modes:
            # 3 = Fully automatic page segmentation (default)
            # 6 = Assume a single uniform block of text
            # 11 = Sparse text. Find as much text as possible
            
            # Extract text
            text = pytesseract.image_to_string(image, config=custom_config)
            
            return text
        
        except pytesseract.TesseractNotFoundError:
            print("  ❌ Tesseract OCR not found!")
            print("\n  📥 Please install Tesseract:")
            print("    Ubuntu/Debian: sudo apt-get install tesseract-ocr")
            print("    macOS: brew install tesseract")
            print("    Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki")
            return ""
        
        except Exception as e:
            print(f"  ❌ OCR Error: {e}")
            return ""
    
    def extract_medical_entities(self, text):
        """
        Extract basic medical entities using pattern matching
        (Before sending to LLM for detailed extraction)
        """
        entities = {
            'dates': [],
            'numbers_with_units': [],
            'patient_info': {},
            'test_names': [],
            'medications': []
        }
        
        if not text:
            return entities
        
        # Extract dates (multiple formats)
        date_patterns = [
            r'\d{1,2}[-/]\d{1,2}[-/]\d{2,4}',
            r'\d{4}[-/]\d{1,2}[-/]\d{1,2}',
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]* \d{1,2},? \d{4}'
        ]
        
        for pattern in date_patterns:
            dates = re.findall(pattern, text, re.IGNORECASE)
            entities['dates'].extend(dates)
        
        # Remove duplicates
        entities['dates'] = list(set(entities['dates']))[:5]
        
        # Extract numeric values with units (likely test results)
        number_pattern = r'(\d+\.?\d*)\s*([a-zA-Z]+/?[a-zA-Z]*)'
        numbers = re.findall(number_pattern, text)
        entities['numbers_with_units'] = numbers[:20]  # Limit to first 20
        
        # Extract patient name (if follows "Patient:" or "Name:")
        name_pattern = r'(?:Patient|Name):\s*([A-Z][a-z]+ [A-Z][a-z]+)'
        names = re.findall(name_pattern, text)
        if names:
            entities['patient_info']['name'] = names[0]
        
        # Common lab test names
        common_tests = [
            'hemoglobin', 'hb', 'glucose', 'sugar', 'cholesterol', 'triglycerides',
            'creatinine', 'urea', 'sodium', 'potassium', 'calcium',
            'wbc', 'white blood cell', 'rbc', 'red blood cell', 'platelet',
            'hba1c', 'tsh', 'vitamin', 'iron', 'ferritin',
            'alt', 'ast', 'bilirubin', 'albumin', 'protein'
        ]
        
        text_lower = text.lower()
        for test in common_tests:
            if test in text_lower:
                entities['test_names'].append(test)
        
        # Remove duplicates
        entities['test_names'] = list(set(entities['test_names']))
        
        # Common medication patterns
        med_patterns = [
            r'(?:Tab|Cap|Syp|Inj)\.?\s+([A-Z][a-z]+)',
            r'([A-Z][a-z]+)\s+\d+\s*mg',
        ]
        
        for pattern in med_patterns:
            meds = re.findall(pattern, text)
            entities['medications'].extend(meds)
        
        entities['medications'] = list(set(entities['medications']))[:10]
        
        return entities
    
    def validate_extraction(self, extracted_data):
        """Validate extracted medical data"""
        validation = {
            'is_valid': True,
            'warnings': [],
            'errors': [],
            'confidence': 'high'
        }
        
        # Check for minimum required fields
        if not extracted_data.get('raw_text') or len(extracted_data.get('raw_text', '')) < 50:
            validation['warnings'].append("Very little text extracted - may be poor quality scan")
            validation['confidence'] = 'low'
        
        # Check for dates
        if not extracted_data.get('entities', {}).get('dates'):
            validation['warnings'].append("No dates found in document")
        
        # Check for test results or medications
        has_numbers = len(extracted_data.get('entities', {}).get('numbers_with_units', [])) > 0
        has_tests = len(extracted_data.get('entities', {}).get('test_names', [])) > 0
        has_meds = len(extracted_data.get('entities', {}).get('medications', [])) > 0
        
        if not (has_numbers or has_tests or has_meds):
            validation['warnings'].append("No medical data (tests/medications) detected")
            validation['confidence'] = 'medium'
        
        # Check text length
        text_length = len(extracted_data.get('raw_text', ''))
        if text_length < 100:
            validation['errors'].append("Insufficient text extracted (less than 100 characters)")
            validation['is_valid'] = False
        
        return validation
    
    def extract_text_regions(self, image_path):
        """
        Advanced: Extract specific regions from image
        Useful for structured forms
        """
        try:
            img = cv2.imread(image_path)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Detect text regions
            thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)[1]
            
            # Find contours
            contours, _ = cv2.findContours(thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            regions = []
            for contour in contours:
                x, y, w, h = cv2.boundingRect(contour)
                if w > 50 and h > 20:  # Filter small regions
                    region = {
                        'x': x, 'y': y, 'width': w, 'height': h,
                        'area': w * h
                    }
                    regions.append(region)
            
            # Sort by position (top to bottom, left to right)
            regions = sorted(regions, key=lambda r: (r['y'], r['x']))
            
            return regions
        
        except Exception as e:
            print(f"Error extracting regions: {e}")
            return []

# Create processor instance
processor = DocumentProcessor()

def process_document(file_path, document_type):
    """
    Public function to process documents
    """
    return processor.process_document(file_path, document_type)

def validate_document(result):
    """
    Validate processed document
    """
    return processor.validate_extraction(result)

# Test function
if __name__ == "__main__":
    print("=" * 70)
    print("Document Processor Module - Test")
    print("=" * 70)
    
    # Check if Tesseract is available
    try:
        version = pytesseract.get_tesseract_version()
        print(f"\n✅ Tesseract OCR is installed: {version}")
    except:
        print("\n❌ Tesseract OCR is NOT installed!")
        print("   Please install it first.")
    
    # Test with sample file
    test_file = "data/uploads/sample_report.pdf"
    
    if os.path.exists(test_file):
        print(f"\n{'=' * 70}")
        print(f"Processing test file: {test_file}")
        print('=' * 70)
        
        result = process_document(test_file, "lab_report")
        
        print(f"\n📊 RESULTS:")
        print(f"  Status: {result['status']}")
        print(f"  Text length: {result['text_length']} characters")
        print(f"  File hash: {result['file_hash'][:16]}...")
        
        if result['entities']:
            print(f"\n🔍 EXTRACTED ENTITIES:")
            print(f"  Dates found: {len(result['entities']['dates'])}")
            if result['entities']['dates']:
                print(f"    - {result['entities']['dates']}")
            
            print(f"  Test names found: {len(result['entities']['test_names'])}")
            if result['entities']['test_names']:
                print(f"    - {', '.join(result['entities']['test_names'][:5])}")
            
            print(f"  Numbers with units: {len(result['entities']['numbers_with_units'])}")
            if result['entities']['numbers_with_units']:
                samples = result['entities']['numbers_with_units'][:3]
                for num, unit in samples:
                    print(f"    - {num} {unit}")
        
        print(f"\n📄 TEXT PREVIEW (first 300 characters):")
        print("-" * 70)
        print(result['raw_text'][:300])
        print("-" * 70)
        
        # Validate
        validation = validate_document(result)
        print(f"\n✓ VALIDATION:")
        print(f"  Valid: {validation['is_valid']}")
        print(f"  Confidence: {validation['confidence']}")
        if validation['warnings']:
            print(f"  Warnings:")
            for warning in validation['warnings']:
                print(f"    ⚠️ {warning}")
        if validation['errors']:
            print(f"  Errors:")
            for error in validation['errors']:
                print(f"    ❌ {error}")
    
    else:
        print(f"\n⚠️ Test file not found: {test_file}")
        print("\n📝 TO TEST THIS MODULE:")
        print("  1. Place a sample medical report PDF in: data/uploads/sample_report.pdf")
        print("  2. Run: python backend/document_processor.py")
        print("\n💡 OR test with an image:")
        print("  1. Place an image in: data/uploads/sample_image.jpg")
        print("  2. Update test_file path above")
        print("  3. Run again")
    
    print("\n" + "=" * 70)