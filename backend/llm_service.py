# backend/llm_service.py
"""
LLM Service using Ollama (FREE local LLM)
Handles all AI-powered text generation and extraction
"""

import json
import ollama
from utils.config import Config
from utils.prompts import (
    LAB_REPORT_PROMPT,
    PRESCRIPTION_PROMPT,
    RADIOLOGY_PROMPT,
    MEDICAL_QA_PROMPT,
    EXPLANATION_PROMPT,
    SUMMARY_PROMPT
)

class LLMService:
    """Service for interacting with Ollama LLM"""
    
    def __init__(self):
        self.model = Config.OLLAMA_MODEL
        self.temperature = Config.LLM_TEMPERATURE
        self.max_tokens = Config.LLM_MAX_TOKENS
        
        # Check if Ollama is running
        self._check_ollama()
    
    def _check_ollama(self):
        """Check if Ollama is running and model is available"""
        try:
            models = ollama.list()
            model_names = [m['name'] for m in models['models']]
            
            if not any(self.model in name for name in model_names):
                print(f"⚠️ Model {self.model} not found!")
                print(f"   Available models: {model_names}")
                print(f"   Run: ollama pull {self.model}")
                return False
            
            print(f"✅ Ollama is running with model: {self.model}")
            return True
            
        except Exception as e:
            print(f"❌ Ollama connection error: {e}")
            print("   Make sure Ollama is running: https://ollama.ai")
            return False
    
    def _generate(self, prompt, system_prompt=None):
        """Generate response from LLM"""
        try:
            messages = []
            
            if system_prompt:
                messages.append({
                    'role': 'system',
                    'content': system_prompt
                })
            
            messages.append({
                'role': 'user',
                'content': prompt
            })
            
            response = ollama.chat(
                model=self.model,
                messages=messages,
                options={
                    'temperature': self.temperature,
                    'num_predict': self.max_tokens
                }
            )
            
            return response['message']['content']
        
        except Exception as e:
            print(f"LLM Generation Error: {e}")
            return None
    
    def extract_lab_report(self, document_text):
        """Extract structured data from lab report"""
        prompt = LAB_REPORT_PROMPT.format(document_text=document_text)
        
        system_prompt = "You are a medical data extraction AI. Return only valid JSON."
        
        response = self._generate(prompt, system_prompt)
        
        if response:
            try:
                # Try to parse JSON
                data = self._extract_json(response)
                return data
            except Exception as e:
                print(f"JSON parsing error: {e}")
                return {'error': 'Failed to parse extraction', 'raw_response': response}
        
        return None
    
    def extract_prescription(self, document_text):
        """Extract structured data from prescription"""
        prompt = PRESCRIPTION_PROMPT.format(document_text=document_text)
        
        system_prompt = "You are a medical data extraction AI. Return only valid JSON."
        
        response = self._generate(prompt, system_prompt)
        
        if response:
            try:
                data = self._extract_json(response)
                return data
            except Exception as e:
                print(f"JSON parsing error: {e}")
                return {'error': 'Failed to parse extraction', 'raw_response': response}
        
        return None
    
    def extract_radiology_report(self, document_text):
        """Extract structured data from radiology report"""
        prompt = RADIOLOGY_PROMPT.format(document_text=document_text)
        
        system_prompt = "You are a medical data extraction AI. Return only valid JSON."
        
        response = self._generate(prompt, system_prompt)
        
        if response:
            try:
                data = self._extract_json(response)
                return data
            except Exception as e:
                print(f"JSON parsing error: {e}")
                return {'error': 'Failed to parse extraction', 'raw_response': response}
        
        return None
    
    def extract_by_type(self, document_text, document_type):
        """Route extraction based on document type"""
        extractors = {
            'Lab Report': self.extract_lab_report,
            'Prescription': self.extract_prescription,
            'Radiology Report': self.extract_radiology_report,
            'lab_report': self.extract_lab_report,
            'prescription': self.extract_prescription,
            'radiology': self.extract_radiology_report,
        }
        
        extractor = extractors.get(document_type)
        
        if extractor:
            return extractor(document_text)
        else:
            # Generic extraction
            return self._generic_extraction(document_text, document_type)
    
    def _generic_extraction(self, document_text, document_type):
        """Generic extraction for unknown document types"""
        prompt = f"""Extract key medical information from this {document_type} document.

DOCUMENT:
{document_text}

Return JSON with relevant fields like: patient_name, date, findings, recommendations, doctor_name, etc.
Return only valid JSON."""
        
        response = self._generate(prompt)
        
        if response:
            try:
                return self._extract_json(response)
            except:
                return {'raw_text': document_text, 'type': document_type}
        
        return None
    
    def answer_medical_question(self, question, context=""):
        """Answer medical questions using RAG context"""
        prompt = MEDICAL_QA_PROMPT.format(
            user_question=question,
            context=context if context else "No medical records available."
        )
        
        system_prompt = "You are a helpful medical assistant. Provide clear, accurate information while emphasizing the importance of consulting healthcare professionals."
        
        response = self._generate(prompt, system_prompt)
        
        return response
    
    def explain_medical_term(self, term, context=""):
        """Explain medical terminology in simple language"""
        prompt = EXPLANATION_PROMPT.format(
            medical_term=term,
            context=context
        )
        
        system_prompt = "You are a medical educator. Explain terms clearly for patients without medical training."
        
        response = self._generate(prompt, system_prompt)
        
        return response
    
    def summarize_document(self, document_text):
        """Create patient-friendly summary of medical document"""
        prompt = SUMMARY_PROMPT.format(document_text=document_text)
        
        system_prompt = "You are a medical communicator. Create clear summaries for patients."
        
        response = self._generate(prompt, system_prompt)
        
        return response
    
    def generate_doctor_questions(self, medical_records):
        """Generate relevant questions to ask doctor"""
        prompt = f"""Based on these recent medical records, generate 5 important questions 
the patient should ask their doctor:

MEDICAL RECORDS:
{medical_records}

Return a numbered list of specific, relevant questions."""
        
        response = self._generate(prompt)
        
        return response
    
    def _extract_json(self, text):
        """Extract JSON from LLM response (handles markdown code blocks)"""
        # Remove markdown code blocks if present
        text = text.strip()
        
        if text.startswith('```json'):
            text = text[7:]
        if text.startswith('```'):
            text = text[3:]
        if text.endswith('```'):
            text = text[:-3]
        
        text = text.strip()
        
        # Parse JSON
        return json.loads(text)
    
    def analyze_trend(self, test_name, historical_values):
        """Analyze trends in test results"""
        prompt = f"""Analyze this trend for {test_name}:

Historical values: {historical_values}

Provide:
1. Trend direction (increasing/decreasing/stable)
2. Clinical significance
3. Whether the patient should be concerned

Keep response concise and patient-friendly."""
        
        response = self._generate(prompt)
        
        return response
    
    def check_medication_interactions(self, medications):
        """Check for potential drug interactions"""
        med_list = ", ".join(medications)
        
        prompt = f"""Review these medications for potential interactions:

Medications: {med_list}

Identify any:
1. Known drug-drug interactions
2. Common side effects
3. Recommendations

Format as a brief, clear summary for patients."""
        
        response = self._generate(prompt)
        
        return response

# Create global LLM service instance
llm_service = LLMService()

# Convenience functions
def extract_medical_data(document_text, document_type):
    """Extract structured medical data from document"""
    return llm_service.extract_by_type(document_text, document_type)

def ask_medical_question(question, context=""):
    """Ask a medical question"""
    return llm_service.answer_medical_question(question, context)

def explain_term(term, context=""):
    """Explain a medical term"""
    return llm_service.explain_medical_term(term, context)

# Test function
if __name__ == "__main__":
    print("LLM Service Test")
    print("=" * 50)
    
    # Test simple generation
    print("\n1. Testing basic generation...")
    response = llm_service._generate("Say 'Hello, I am working!' in one sentence.")
    print(f"Response: {response}")
    
    # Test medical term explanation
    print("\n2. Testing medical term explanation...")
    explanation = llm_service.explain_medical_term("hemoglobin")
    print(f"Explanation: {explanation}")
    
    # Test lab report extraction
    print("\n3. Testing lab report extraction...")
    sample_lab_text = """
    Lab Report
    Patient: John Doe
    Date: 2024-01-15
    
    Test Results:
    - Hemoglobin: 14.5 g/dL (Normal: 13.5-17.5)
    - Glucose: 105 mg/dL (Normal: 70-100)
    - Cholesterol: 220 mg/dL (Normal: <200)
    """
    
    extraction = llm_service.extract_lab_report(sample_lab_text)
    print(f"Extracted data: {json.dumps(extraction, indent=2)}")