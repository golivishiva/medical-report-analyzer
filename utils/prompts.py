# LLM Prompt Templates for Medical Data Extraction

LAB_REPORT_PROMPT = '''You are a medical data extraction specialist. Extract structured information from this lab report.

DOCUMENT TEXT:
{document_text}

Extract the following in JSON format (use null for missing values):
{{
  "patient_name": "",
  "test_date": "YYYY-MM-DD",
  "lab_name": "",
  "doctor_name": "",
  "tests": [
    {{
      "test_name": "",
      "result_value": "",
      "unit": "",
      "reference_range": "",
      "status": "normal|high|low|critical"
    }}
  ],
  "notes": ""
}}

Return ONLY valid JSON, no additional text.'''

PRESCRIPTION_PROMPT = '''Extract medication details from this prescription document.

PRESCRIPTION TEXT:
{document_text}

Return JSON format:
{{
  "patient_name": "",
  "date": "YYYY-MM-DD",
  "doctor_name": "",
  "medications": [
    {{
      "name": "",
      "dosage": "",
      "frequency": "",
      "duration": "",
      "instructions": ""
    }}
  ],
  "pharmacy_instructions": ""
}}

Return ONLY valid JSON, no additional text.'''

RADIOLOGY_PROMPT = '''Extract information from this radiology/imaging report.

REPORT TEXT:
{document_text}

Return JSON:
{{
  "patient_name": "",
  "exam_date": "YYYY-MM-DD",
  "exam_type": "X-ray|CT|MRI|Ultrasound|Other",
  "body_part": "",
  "findings": "",
  "impression": "",
  "radiologist": ""
}}

Return ONLY valid JSON, no additional text.'''

MEDICAL_QA_PROMPT = '''You are a helpful medical assistant explaining health information to patients in simple terms.

PATIENT QUESTION:
{user_question}

RELEVANT MEDICAL RECORDS:
{context}

Provide a clear, simple explanation avoiding complex medical jargon. 
If you notice concerning patterns, suggest consulting a doctor.
Always end with: "Note: This is for informational purposes only. Please consult your healthcare provider for medical advice."

Answer:'''

EXPLANATION_PROMPT = '''Explain this medical term or result in simple language that a patient can understand:

MEDICAL TERM/RESULT:
{medical_term}

CONTEXT (if available):
{context}

Provide a brief, clear explanation (2-3 sentences).'''

SUMMARY_PROMPT = '''Summarize this medical document for the patient:

DOCUMENT:
{document_text}

Provide a concise summary highlighting:
1. What type of test/consultation it was
2. Key findings
3. Any follow-up actions needed

Summary:'''