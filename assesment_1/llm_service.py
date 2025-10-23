import openai
import numpy as np
from typing import List, Dict, Any
from config import OPENAI_API_KEY, LLM_MODEL

class LLMService:
    def __init__(self):
        # Use legacy method that works with this environment
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
            self.use_legacy = True
        else:
            self.use_legacy = False
        
    def generate_answer(self, query: str, retrieved_docs: List[Dict]) -> str:
        """Generate answer using retrieved documents"""
        
        if not OPENAI_API_KEY:
            # Fallback response when API key is not available
            context = self._prepare_context(retrieved_docs)
            return f"Query: {query}\n\nRetrieved Context:\n{context}\n\nNote: OpenAI API key not configured. This is a fallback response."
        
        # Prepare context from retrieved documents
        context = self._prepare_context(retrieved_docs)
        
        # Create prompt
        prompt = f"""
        You are a financial advisor AI assistant. Answer the user's question based on the provided context.
        
        Context:
        {context}
        
        User Question: {query}
        
        Please provide a clear, helpful answer. If the question is about specific funds, include relevant metrics.
        If you don't have enough information in the context, say so.
        """
        
        try:
            if not self.use_legacy:
                return f"OpenAI client not initialized. API key: {'Set' if OPENAI_API_KEY else 'Not set'}"
            
            # Use legacy API method
            response = openai.chat.completions.create(
                model=LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful financial advisor AI assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"Error generating answer: {str(e)}"
    
    def _prepare_context(self, retrieved_docs: List[Dict]) -> str:
        """Prepare context string from retrieved documents"""
        context_parts = []
        
        for i, result in enumerate(retrieved_docs, 1):
            doc = result['document']
            score = result['score']
            doc_type = doc['type']
            
            if doc_type == 'faq':
                context_parts.append(f"FAQ {i}: {doc['content']}")
            elif doc_type == 'fund':
                context_parts.append(f"Fund {i}: {doc['content']}")
            
            context_parts.append(f"Relevance Score: {score:.3f}")
            context_parts.append("---")
        
        return "\n".join(context_parts)
    
    def get_embedding(self, text: str) -> List[float]:
        """Get embedding for text using OpenAI"""
        if not OPENAI_API_KEY:
            print("Warning: OpenAI API key not found. Using random embedding for testing.")
            return np.random.rand(1536).tolist()
        
        try:
            if not self.use_legacy:
                print("Warning: OpenAI client not initialized. Using random embedding for testing.")
                return np.random.rand(1536).tolist()
            
            # Use legacy API method
            response = openai.embeddings.create(
                input=text,
                model="text-embedding-ada-002"
            )
            return response.data[0].embedding
        except Exception as e:
            print(f"Error getting embedding: {e}")
            return [0.0] * 1536  # Return zero vector as fallback
