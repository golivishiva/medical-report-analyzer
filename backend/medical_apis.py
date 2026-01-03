# backend/medical_apis.py
"""
Integration with FREE medical APIs:
- RxNorm (Drug information)
- ICD-10 (Disease codes)
- PubMed (Medical research)
- FDA Drug Database
"""

import requests
import json
from typing import Dict, List, Optional
from utils.config import Config

class MedicalAPIs:
    """Wrapper for free medical APIs"""
    
    def __init__(self):
        self.rxnorm_base = Config.RXNORM_API
        self.icd10_base = Config.ICD10_API
        self.pubmed_base = Config.PUBMED_API
        self.fda_base = "https://api.fda.gov/drug"
    
    # ========== RxNorm API (Drug Information) ==========
    
    def search_drug(self, drug_name: str) -> Optional[Dict]:
        """Search for drug information using RxNorm"""
        try:
            url = f"{self.rxnorm_base}/drugs.json"
            params = {'name': drug_name}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('drugGroup') and data['drugGroup'].get('conceptGroup'):
                concepts = data['drugGroup']['conceptGroup']
                
                results = []
                for concept in concepts:
                    if concept.get('conceptProperties'):
                        for prop in concept['conceptProperties']:
                            results.append({
                                'rxcui': prop.get('rxcui'),
                                'name': prop.get('name'),
                                'synonym': prop.get('synonym'),
                                'tty': prop.get('tty')
                            })
                
                return {
                    'drug_name': drug_name,
                    'found': True,
                    'matches': results[:5]  # Top 5 matches
                }
            
            return {'drug_name': drug_name, 'found': False}
        
        except Exception as e:
            print(f"RxNorm API Error: {e}")
            return None
    
    def get_drug_interactions(self, rxcui: str) -> Optional[List[Dict]]:
        """Get drug interaction information"""
        try:
            url = f"{self.rxnorm_base}/interaction/interaction.json"
            params = {'rxcui': rxcui}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            interactions = []
            if data.get('interactionTypeGroup'):
                for group in data['interactionTypeGroup']:
                    if group.get('interactionType'):
                        for interaction in group['interactionType']:
                            if interaction.get('interactionPair'):
                                for pair in interaction['interactionPair']:
                                    interactions.append({
                                        'description': pair.get('description'),
                                        'severity': pair.get('severity', 'Unknown'),
                                        'interacts_with': pair.get('interactionConcept', [{}])[1].get('minConceptItem', {}).get('name')
                                    })
            
            return interactions[:10]  # Limit to 10
        
        except Exception as e:
            print(f"Drug Interaction API Error: {e}")
            return None
    
    def get_drug_properties(self, rxcui: str) -> Optional[Dict]:
        """Get detailed drug properties"""
        try:
            url = f"{self.rxnorm_base}/rxcui/{rxcui}/allProperties.json"
            params = {'prop': 'all'}
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            properties = {}
            if data.get('propConceptGroup') and data['propConceptGroup'].get('propConcept'):
                for prop in data['propConceptGroup']['propConcept']:
                    prop_name = prop.get('propName')
                    prop_value = prop.get('propValue')
                    if prop_name and prop_value:
                        properties[prop_name] = prop_value
            
            return properties
        
        except Exception as e:
            print(f"Drug Properties API Error: {e}")
            return None
    
    # ========== ICD-10 API (Disease Codes) ==========
    
    def search_disease_code(self, disease_name: str, max_results: int = 10) -> Optional[List[Dict]]:
        """Search for ICD-10 disease codes"""
        try:
            url = f"{self.icd10_base}"
            params = {
                'terms': disease_name,
                'maxList': max_results
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if len(data) >= 4 and data[3]:
                results = []
                codes = data[1]  # ICD-10 codes
                descriptions = data[3]  # Full descriptions
                
                for i in range(min(len(codes), max_results)):
                    results.append({
                        'code': codes[i],
                        'description': descriptions[i],
                        'match_score': i + 1
                    })
                
                return results
            
            return []
        
        except Exception as e:
            print(f"ICD-10 API Error: {e}")
            return None
    
    def get_disease_info(self, icd_code: str) -> Optional[Dict]:
        """Get detailed information about an ICD-10 code"""
        try:
            url = f"{self.icd10_base}"
            params = {
                'terms': icd_code,
                'maxList': 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if len(data) >= 4 and data[3]:
                return {
                    'code': data[1][0] if data[1] else icd_code,
                    'description': data[3][0] if data[3] else 'No description available'
                }
            
            return None
        
        except Exception as e:
            print(f"ICD-10 Info Error: {e}")
            return None
    
    # ========== PubMed API (Medical Research) ==========
    
    def search_pubmed(self, query: str, max_results: int = 5) -> Optional[List[Dict]]:
        """Search PubMed for medical research articles"""
        try:
            # Step 1: Search for article IDs
            search_url = f"{self.pubmed_base}/esearch.fcgi"
            search_params = {
                'db': 'pubmed',
                'term': query,
                'retmax': max_results,
                'retmode': 'json'
            }
            
            search_response = requests.get(search_url, params=search_params, timeout=10)
            search_response.raise_for_status()
            
            search_data = search_response.json()
            
            if not search_data.get('esearchresult') or not search_data['esearchresult'].get('idlist'):
                return []
            
            article_ids = search_data['esearchresult']['idlist']
            
            # Step 2: Fetch article details
            fetch_url = f"{self.pubmed_base}/esummary.fcgi"
            fetch_params = {
                'db': 'pubmed',
                'id': ','.join(article_ids),
                'retmode': 'json'
            }
            
            fetch_response = requests.get(fetch_url, params=fetch_params, timeout=10)
            fetch_response.raise_for_status()
            
            fetch_data = fetch_response.json()
            
            articles = []
            if fetch_data.get('result'):
                for article_id in article_ids:
                    article = fetch_data['result'].get(article_id)
                    if article:
                        articles.append({
                            'pmid': article_id,
                            'title': article.get('title', 'No title'),
                            'authors': [author.get('name', '') for author in article.get('authors', [])[:3]],
                            'source': article.get('source', 'Unknown'),
                            'pub_date': article.get('pubdate', 'Unknown'),
                            'url': f"https://pubmed.ncbi.nlm.nih.gov/{article_id}/"
                        })
            
            return articles
        
        except Exception as e:
            print(f"PubMed API Error: {e}")
            return None
    
    # ========== FDA Drug Database ==========
    
    def search_fda_drug(self, drug_name: str) -> Optional[Dict]:
        """Search FDA drug database"""
        try:
            url = f"{self.fda_base}/label.json"
            params = {
                'search': f'openfda.brand_name:"{drug_name}"',
                'limit': 1
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            if data.get('results') and len(data['results']) > 0:
                result = data['results'][0]
                
                return {
                    'brand_name': result.get('openfda', {}).get('brand_name', ['Unknown'])[0],
                    'generic_name': result.get('openfda', {}).get('generic_name', ['Unknown'])[0],
                    'manufacturer': result.get('openfda', {}).get('manufacturer_name', ['Unknown'])[0],
                    'purpose': result.get('purpose', ['Not specified'])[0] if result.get('purpose') else 'Not specified',
                    'warnings': result.get('warnings', ['No warnings listed'])[0] if result.get('warnings') else 'No warnings listed',
                    'route': result.get('openfda', {}).get('route', ['Unknown'])[0] if result.get('openfda', {}).get('route') else 'Unknown'
                }
            
            return None
        
        except Exception as e:
            print(f"FDA API Error: {e}")
            return None
    
    # ========== Convenience Methods ==========
    
    def get_comprehensive_drug_info(self, drug_name: str) -> Dict:
        """Get comprehensive drug information from multiple sources"""
        info = {
            'drug_name': drug_name,
            'rxnorm_data': None,
            'fda_data': None,
            'interactions': None,
            'research_articles': None
        }
        
        # Search RxNorm
        rxnorm_results = self.search_drug(drug_name)
        if rxnorm_results and rxnorm_results.get('matches'):
            info['rxnorm_data'] = rxnorm_results
            
            # Get interactions for first match
            rxcui = rxnorm_results['matches'][0].get('rxcui')
            if rxcui:
                info['interactions'] = self.get_drug_interactions(rxcui)
        
        # Search FDA
        info['fda_data'] = self.search_fda_drug(drug_name)
        
        # Search PubMed for research
        info['research_articles'] = self.search_pubmed(f"{drug_name} clinical trial", max_results=3)
        
        return info
    
    def get_disease_information(self, disease_name: str) -> Dict:
        """Get comprehensive disease information"""
        info = {
            'disease_name': disease_name,
            'icd10_codes': None,
            'research_articles': None
        }
        
        # Search ICD-10 codes
        info['icd10_codes'] = self.search_disease_code(disease_name, max_results=5)
        
        # Search PubMed for research
        info['research_articles'] = self.search_pubmed(disease_name, max_results=5)
        
        return info

# Create global API instance
medical_apis = MedicalAPIs()

# Convenience functions
def lookup_drug(drug_name: str):
    """Quick drug lookup"""
    return medical_apis.get_comprehensive_drug_info(drug_name)

def lookup_disease(disease_name: str):
    """Quick disease lookup"""
    return medical_apis.get_disease_information(disease_name)

def search_medical_research(topic: str, max_results: int = 5):
    """Search medical research"""
    return medical_apis.search_pubmed(topic, max_results)

# Test function
if __name__ == "__main__":
    print("Medical APIs Test")
    print("=" * 50)
    
    # Test drug search
    print("\n1. Testing RxNorm Drug Search...")
    drug_info = medical_apis.search_drug("aspirin")
    print(f"Results: {json.dumps(drug_info, indent=2)}")
    
    # Test ICD-10 search
    print("\n2. Testing ICD-10 Disease Search...")
    disease_info = medical_apis.search_disease_code("diabetes")
    print(f"Results: {json.dumps(disease_info, indent=2)}")
    
    # Test PubMed search
    print("\n3. Testing PubMed Search...")
    articles = medical_apis.search_pubmed("hypertension treatment", max_results=3)
    if articles:
        print(f"Found {len(articles)} articles:")
        for article in articles:
            print(f"  - {article['title'][:80]}...")
    
    # Test comprehensive drug info
    print("\n4. Testing Comprehensive Drug Info...")
    comprehensive = medical_apis.get_comprehensive_drug_info("metformin")
    print(f"Results: {json.dumps(comprehensive, indent=2)}")