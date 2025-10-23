import pandas as pd
import numpy as np
from typing import List, Dict, Any
import openai
from config import OPENAI_API_KEY, EMBEDDING_MODEL, EMBEDDING_DIMENSION

class DataProcessor:
    def __init__(self):
        # Use legacy method that works with this environment
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
            self.use_legacy = True
        else:
            self.use_legacy = False
        self.faqs_data = None
        self.funds_data = None
        self.combined_documents = []
        self.embeddings = []
        
    def load_data(self, faqs_path: str, funds_path: str):
        """Load and process both datasets"""
        # Load FAQs
        self.faqs_data = pd.read_csv(faqs_path)
        print(f"Loaded {len(self.faqs_data)} FAQs")
        
        # Load funds data
        self.funds_data = pd.read_csv(funds_path)
        print(f"Loaded {len(self.funds_data)} funds")
        
        # Process and combine data
        self._process_faqs()
        self._process_funds()
        
    def _process_faqs(self):
        """Process FAQ data into documents"""
        for _, row in self.faqs_data.iterrows():
            doc = {
                'id': f"faq_{len(self.combined_documents)}",
                'type': 'faq',
                'content': f"Q: {row['question']}\nA: {row['answer']}",
                'metadata': {
                    'question': row['question'],
                    'answer': row['answer']
                }
            }
            self.combined_documents.append(doc)
    
    def _process_funds(self):
        """Process funds data into text documents"""
        for _, row in self.funds_data.iterrows():
            # Create a comprehensive text description of the fund
            fund_text = f"""
            Fund: {row['fund_name']}
            Category: {row['category']}
            3-Year CAGR: {row['cagr_3yr (%)']}%
            Volatility: {row['volatility (%)']}%
            Sharpe Ratio: {row['sharpe_ratio']}
            
            This fund has delivered a {row['cagr_3yr (%)']}% annual return over 3 years with {row['volatility (%)']}% volatility and a Sharpe ratio of {row['sharpe_ratio']}.
            """.strip()
            
            doc = {
                'id': f"fund_{row['fund_id']}",
                'type': 'fund',
                'content': fund_text,
                'metadata': {
                    'fund_id': row['fund_id'],
                    'fund_name': row['fund_name'],
                    'category': row['category'],
                    'cagr_3yr': row['cagr_3yr (%)'],
                    'volatility': row['volatility (%)'],
                    'sharpe_ratio': row['sharpe_ratio']
                }
            }
            self.combined_documents.append(doc)
    
    def create_embeddings(self):
        """Create embeddings for all documents using OpenAI"""
        print("Creating embeddings...")
        
        if not OPENAI_API_KEY:
            print("Warning: OpenAI API key not found. Using random embeddings for testing.")
            # Create random embeddings for testing
            self.embeddings = np.random.rand(len(self.combined_documents), EMBEDDING_DIMENSION).astype('float32')
            print(f"Created random embeddings with shape: {self.embeddings.shape}")
            return
        
        for i, doc in enumerate(self.combined_documents):
            try:
                if not self.use_legacy:
                    print(f"Warning: OpenAI client not initialized for document {i}. Using random embedding.")
                    self.embeddings.append(np.random.rand(EMBEDDING_DIMENSION).tolist())
                    continue
                
                # Use legacy API method
                response = openai.embeddings.create(
                    input=doc['content'],
                    model=EMBEDDING_MODEL
                )
                embedding = response.data[0].embedding
                self.embeddings.append(embedding)
                
                if (i + 1) % 10 == 0:
                    print(f"Processed {i + 1}/{len(self.combined_documents)} documents")
                    
            except Exception as e:
                print(f"Error creating embedding for document {i}: {e}")
                # Add zero vector as fallback
                self.embeddings.append([0.0] * EMBEDDING_DIMENSION)
        
        self.embeddings = np.array(self.embeddings)
        print(f"Created embeddings with shape: {self.embeddings.shape}")
        
    def get_documents(self):
        """Return processed documents"""
        return self.combined_documents
    
    def get_embeddings(self):
        """Return embeddings array"""
        return self.embeddings
