# backend/vector_db.py
"""
Vector database using ChromaDB for RAG (Retrieval Augmented Generation)
Stores and retrieves medical documents for context-aware AI responses
"""

import chromadb
from chromadb.config import Settings
from chromadb.utils import embedding_functions
import json
from datetime import datetime
from typing import List, Dict, Optional
from utils.config import Config

class VectorDB:
    """ChromaDB vector database for medical documents"""
    
    def __init__(self):
        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=str(Config.VECTOR_DB_PATH),
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # Use default sentence transformer embedding
        self.embedding_function = embedding_functions.SentenceTransformerEmbeddingFunction(
            model_name="all-MiniLM-L6-v2"  # Fast, efficient embedding model
        )
        
        # Create or get collections
        self.documents_collection = self._get_or_create_collection("medical_documents")
        self.lab_results_collection = self._get_or_create_collection("lab_results")
        self.medications_collection = self._get_or_create_collection("medications")
        
        print("✅ Vector database initialized")
    
    def _get_or_create_collection(self, name: str):
        """Get or create a collection"""
        try:
            collection = self.client.get_collection(
                name=name,
                embedding_function=self.embedding_function
            )
            print(f"  ✓ Loaded collection: {name}")
        except:
            collection = self.client.create_collection(
                name=name,
                embedding_function=self.embedding_function,
                metadata={"hnsw:space": "cosine"}
            )
            print(f"  ✓ Created collection: {name}")
        
        return collection
    
    # ========== DOCUMENT OPERATIONS ==========
    
    def add_document(self, user_id: str, document_id: str, text: str, 
                    document_type: str, metadata: Dict = None):
        """Add a medical document to vector store"""
        try:
            # Prepare metadata
            doc_metadata = {
                "user_id": user_id,
                "document_type": document_type,
                "timestamp": datetime.now().isoformat(),
                "text_length": len(text)
            }
            
            if metadata:
                doc_metadata.update(metadata)
            
            # Add to collection
            self.documents_collection.add(
                ids=[document_id],
                documents=[text],
                metadatas=[doc_metadata]
            )
            
            print(f"✅ Added document {document_id} to vector store")
            return True
        
        except Exception as e:
            print(f"Error adding document to vector store: {e}")
            return False
    
    def search_documents(self, query: str, user_id: str = None, 
                        document_type: str = None, n_results: int = 5) -> List[Dict]:
        """Search for relevant documents"""
        try:
            # Build where clause for filtering
            where = {}
            if user_id:
                where["user_id"] = user_id
            if document_type:
                where["document_type"] = document_type
            
            # Search
            results = self.documents_collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where if where else None
            )
            
            # Format results
            formatted_results = []
            if results and results['documents'] and len(results['documents']) > 0:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            return formatted_results
        
        except Exception as e:
            print(f"Error searching documents: {e}")
            return []
    
    def delete_document(self, document_id: str):
        """Delete a document from vector store"""
        try:
            self.documents_collection.delete(ids=[document_id])
            print(f"✅ Deleted document {document_id}")
            return True
        except Exception as e:
            print(f"Error deleting document: {e}")
            return False
    
    def get_user_documents(self, user_id: str, limit: int = 100) -> List[Dict]:
        """Get all documents for a user"""
        try:
            results = self.documents_collection.get(
                where={"user_id": user_id},
                limit=limit
            )
            
            formatted_results = []
            if results and results['documents']:
                for i in range(len(results['documents'])):
                    formatted_results.append({
                        'id': results['ids'][i],
                        'text': results['documents'][i],
                        'metadata': results['metadatas'][i]
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error getting user documents: {e}")
            return []
    
    # ========== LAB RESULTS OPERATIONS ==========
    
    def add_lab_result(self, user_id: str, result_id: str, test_name: str,
                      result_text: str, result_value: float = None,
                      test_date: str = None):
        """Add lab result to vector store"""
        try:
            # Create searchable text
            text = f"{test_name}: {result_text}"
            if result_value is not None:
                text += f" ({result_value})"
            
            metadata = {
                "user_id": user_id,
                "test_name": test_name,
                "result_value": str(result_value) if result_value else "N/A",
                "test_date": test_date or datetime.now().isoformat(),
                "type": "lab_result"
            }
            
            self.lab_results_collection.add(
                ids=[result_id],
                documents=[text],
                metadatas=[metadata]
            )
            
            return True
        except Exception as e:
            print(f"Error adding lab result: {e}")
            return False
    
    def search_lab_results(self, query: str, user_id: str = None, 
                          n_results: int = 10) -> List[Dict]:
        """Search lab results"""
        try:
            where = {"user_id": user_id} if user_id else None
            
            results = self.lab_results_collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where
            )
            
            formatted_results = []
            if results and results['documents'] and len(results['documents']) > 0:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching lab results: {e}")
            return []
    
    # ========== MEDICATION OPERATIONS ==========
    
    def add_medication(self, user_id: str, med_id: str, medication_name: str,
                      dosage: str = None, instructions: str = None):
        """Add medication to vector store"""
        try:
            text = f"{medication_name}"
            if dosage:
                text += f" {dosage}"
            if instructions:
                text += f" - {instructions}"
            
            metadata = {
                "user_id": user_id,
                "medication_name": medication_name,
                "dosage": dosage or "N/A",
                "type": "medication"
            }
            
            self.medications_collection.add(
                ids=[med_id],
                documents=[text],
                metadatas=[metadata]
            )
            
            return True
        except Exception as e:
            print(f"Error adding medication: {e}")
            return False
    
    def search_medications(self, query: str, user_id: str = None,
                          n_results: int = 5) -> List[Dict]:
        """Search medications"""
        try:
            where = {"user_id": user_id} if user_id else None
            
            results = self.medications_collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where
            )
            
            formatted_results = []
            if results and results['documents'] and len(results['documents']) > 0:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i]
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching medications: {e}")
            return []
    
    # ========== RAG HELPER FUNCTIONS ==========
    
    def get_context_for_question(self, user_id: str, question: str,
                                 max_context_length: int = 2000) -> str:
        """Get relevant context for answering a medical question"""
        # Search across all collections
        doc_results = self.search_documents(question, user_id=user_id, n_results=3)
        lab_results = self.search_lab_results(question, user_id=user_id, n_results=5)
        med_results = self.search_medications(question, user_id=user_id, n_results=3)
        
        # Build context string
        context_parts = []
        
        if doc_results:
            context_parts.append("=== RELEVANT MEDICAL DOCUMENTS ===")
            for result in doc_results:
                snippet = result['text'][:300]  # First 300 chars
                context_parts.append(f"- {snippet}...")
        
        if lab_results:
            context_parts.append("\n=== RELEVANT LAB RESULTS ===")
            for result in lab_results:
                context_parts.append(f"- {result['text']}")
        
        if med_results:
            context_parts.append("\n=== CURRENT MEDICATIONS ===")
            for result in med_results:
                context_parts.append(f"- {result['text']}")
        
        context = "\n".join(context_parts)
        
        # Truncate if too long
        if len(context) > max_context_length:
            context = context[:max_context_length] + "..."
        
        return context
    
    def get_user_health_summary(self, user_id: str) -> str:
        """Get a summary of user's health data"""
        docs = self.get_user_documents(user_id, limit=5)
        
        summary_parts = []
        
        if docs:
            summary_parts.append(f"Found {len(docs)} medical documents")
            
            doc_types = {}
            for doc in docs:
                doc_type = doc['metadata'].get('document_type', 'Unknown')
                doc_types[doc_type] = doc_types.get(doc_type, 0) + 1
            
            summary_parts.append(f"Document types: {', '.join([f'{k}({v})' for k, v in doc_types.items()])}")
        
        return " | ".join(summary_parts) if summary_parts else "No health data available"
    
    # ========== MAINTENANCE ==========
    
    def reset_database(self):
        """Reset all collections (USE WITH CAUTION)"""
        try:
            self.client.reset()
            print("⚠️ Vector database reset!")
            
            # Recreate collections
            self.documents_collection = self._get_or_create_collection("medical_documents")
            self.lab_results_collection = self._get_or_create_collection("lab_results")
            self.medications_collection = self._get_or_create_collection("medications")
            
            return True
        except Exception as e:
            print(f"Error resetting database: {e}")
            return False
    
    def get_collection_stats(self) -> Dict:
        """Get statistics about collections"""
        try:
            stats = {
                'documents': self.documents_collection.count(),
                'lab_results': self.lab_results_collection.count(),
                'medications': self.medications_collection.count()
            }
            return stats
        except Exception as e:
            print(f"Error getting stats: {e}")
            return {}

# Create global vector DB instance
vector_db = VectorDB()

# Convenience functions
def add_document_to_vectordb(user_id: str, document_id: str, text: str,
                             document_type: str, metadata: Dict = None):
    """Add document to vector database"""
    return vector_db.add_document(user_id, document_id, text, document_type, metadata)

def search_medical_context(user_id: str, question: str):
    """Get medical context for a question"""
    return vector_db.get_context_for_question(user_id, question)

def get_rag_context(user_id: str, query: str):
    """Get RAG context for LLM"""
    return vector_db.get_context_for_question(user_id, query)

# Test function
if __name__ == "__main__":
    print("Vector Database Test")
    print("=" * 50)
    
    # Test adding documents
    print("\n1. Testing document addition...")
    test_user_id = "test_user_001"
    test_doc_id = "doc_001"
    
    success = vector_db.add_document(
        user_id=test_user_id,
        document_id=test_doc_id,
        text="Patient has elevated glucose levels (120 mg/dL) and high cholesterol (240 mg/dL). Recommend dietary changes and exercise.",
        document_type="lab_report",
        metadata={"test_date": "2024-01-15"}
    )
    print(f"Document added: {success}")
    
    # Test searching
    print("\n2. Testing document search...")
    results = vector_db.search_documents(
        query="glucose levels",
        user_id=test_user_id,
        n_results=5
    )
    print(f"Found {len(results)} results")
    for result in results:
        print(f"  - {result['text'][:100]}...")
    
    # Test getting context
    print("\n3. Testing context retrieval...")
    context = vector_db.get_context_for_question(
        user_id=test_user_id,
        question="What were my glucose levels?"
    )
    print(f"Context length: {len(context)} characters")
    print(f"Context preview:\n{context[:200]}...")
    
    # Get stats
    print("\n4. Collection statistics...")
    stats = vector_db.get_collection_stats()
    print(f"Stats: {stats}")