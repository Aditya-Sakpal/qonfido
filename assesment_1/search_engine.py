import numpy as np
import faiss
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from typing import List, Dict, Any, Tuple
import pickle
import os

class SearchEngine:
    def __init__(self):
        self.documents = []
        self.embeddings = None
        self.faiss_index = None
        self.bm25 = None
        self.tfidf_vectorizer = None
        self.tfidf_matrix = None
        
    def build_indices(self, documents: List[Dict], embeddings: np.ndarray):
        """Build all search indices"""
        self.documents = documents
        self.embeddings = embeddings
        
        # Build FAISS index for semantic search
        self._build_faiss_index()
        
        # Build BM25 index for lexical search
        self._build_bm25_index()
        
        # Build TF-IDF index for alternative lexical search
        self._build_tfidf_index()
        
    def _build_faiss_index(self):
        """Build FAISS index for semantic search"""
        if self.embeddings is not None:
            dimension = self.embeddings.shape[1]
            self.faiss_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
            self.faiss_index.add(self.embeddings.astype('float32'))
            print(f"Built FAISS index with {self.faiss_index.ntotal} vectors")
    
    def _build_bm25_index(self):
        """Build BM25 index for lexical search"""
        # Tokenize documents for BM25
        tokenized_docs = []
        for doc in self.documents:
            tokens = doc['content'].lower().split()
            tokenized_docs.append(tokens)
        
        self.bm25 = BM25Okapi(tokenized_docs)
        print(f"Built BM25 index with {len(tokenized_docs)} documents")
    
    def _build_tfidf_index(self):
        """Build TF-IDF index for lexical search"""
        documents_text = [doc['content'] for doc in self.documents]
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=1000,
            stop_words='english',
            ngram_range=(1, 2)
        )
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents_text)
        print(f"Built TF-IDF index with {self.tfidf_matrix.shape[0]} documents")
    
    def semantic_search(self, query: str, k: int = 5, llm_service=None) -> List[Dict]:
        """Perform semantic search using FAISS"""
        if self.faiss_index is None:
            return []
        
        # Get query embedding using LLM service
        if llm_service:
            query_embedding = np.array(llm_service.get_embedding(query))
        else:
            query_embedding = self._get_query_embedding(query)
        
        # Search FAISS index
        scores, indices = self.faiss_index.search(
            query_embedding.reshape(1, -1).astype('float32'), k
        )
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx < len(self.documents):
                results.append({
                    'document': self.documents[idx],
                    'score': float(score),
                    'type': 'semantic'
                })
        
        return results
    
    def lexical_search_bm25(self, query: str, k: int = 5) -> List[Dict]:
        """Perform lexical search using BM25"""
        if self.bm25 is None:
            return []
        
        query_tokens = query.lower().split()
        scores = self.bm25.get_scores(query_tokens)
        
        # Get top k results
        top_indices = np.argsort(scores)[::-1][:k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:  # Only include documents with positive scores
                results.append({
                    'document': self.documents[idx],
                    'score': float(scores[idx]),
                    'type': 'lexical_bm25'
                })
        
        return results
    
    def lexical_search_tfidf(self, query: str, k: int = 5) -> List[Dict]:
        """Perform lexical search using TF-IDF"""
        if self.tfidf_vectorizer is None or self.tfidf_matrix is None:
            return []
        
        # Transform query
        query_vector = self.tfidf_vectorizer.transform([query])
        
        # Calculate cosine similarity
        similarities = (self.tfidf_matrix * query_vector.T).toarray().flatten()
        
        # Get top k results
        top_indices = np.argsort(similarities)[::-1][:k]
        
        results = []
        for idx in top_indices:
            if similarities[idx] > 0:  # Only include documents with positive similarity
                results.append({
                    'document': self.documents[idx],
                    'score': float(similarities[idx]),
                    'type': 'lexical_tfidf'
                })
        
        return results
    
    def hybrid_search(self, query: str, k: int = 5, alpha: float = 0.7, llm_service=None) -> List[Dict]:
        """Perform hybrid search combining semantic and lexical approaches"""
        # Get results from both methods
        semantic_results = self.semantic_search(query, k * 2, llm_service)
        lexical_results = self.lexical_search_bm25(query, k * 2)
        
        # Create a combined scoring system
        doc_scores = {}
        
        # Add semantic scores
        for result in semantic_results:
            doc_id = result['document']['id']
            doc_scores[doc_id] = {
                'document': result['document'],
                'semantic_score': result['score'],
                'lexical_score': 0.0
            }
        
        # Add lexical scores
        for result in lexical_results:
            doc_id = result['document']['id']
            if doc_id in doc_scores:
                doc_scores[doc_id]['lexical_score'] = result['score']
            else:
                doc_scores[doc_id] = {
                    'document': result['document'],
                    'semantic_score': 0.0,
                    'lexical_score': result['score']
                }
        
        # Calculate hybrid scores
        hybrid_results = []
        for doc_id, scores in doc_scores.items():
            hybrid_score = alpha * scores['semantic_score'] + (1 - alpha) * scores['lexical_score']
            hybrid_results.append({
                'document': scores['document'],
                'score': hybrid_score,
                'semantic_score': scores['semantic_score'],
                'lexical_score': scores['lexical_score'],
                'type': 'hybrid'
            })
        
        # Sort by hybrid score and return top k
        hybrid_results.sort(key=lambda x: x['score'], reverse=True)
        return hybrid_results[:k]
    
    def _get_query_embedding(self, query: str) -> np.ndarray:
        """Get embedding for query (placeholder - would use OpenAI API)"""
        # This is a placeholder - in real implementation, you'd call OpenAI API
        # For now, return a random vector of the right dimension
        return np.random.rand(1536).astype('float32')
    
    def save_indices(self, path: str):
        """Save indices to disk"""
        os.makedirs(path, exist_ok=True)
        
        # Save FAISS index
        if self.faiss_index is not None:
            faiss.write_index(self.faiss_index, os.path.join(path, "faiss_index.bin"))
        
        # Save other data
        with open(os.path.join(path, "search_data.pkl"), "wb") as f:
            pickle.dump({
                'documents': self.documents,
                'embeddings': self.embeddings,
                'bm25': self.bm25,
                'tfidf_vectorizer': self.tfidf_vectorizer,
                'tfidf_matrix': self.tfidf_matrix
            }, f)
    
    def load_indices(self, path: str):
        """Load indices from disk"""
        # Load FAISS index
        faiss_path = os.path.join(path, "faiss_index.bin")
        if os.path.exists(faiss_path):
            self.faiss_index = faiss.read_index(faiss_path)
        
        # Load other data
        data_path = os.path.join(path, "search_data.pkl")
        if os.path.exists(data_path):
            with open(data_path, "rb") as f:
                data = pickle.load(f)
                self.documents = data['documents']
                self.embeddings = data['embeddings']
                self.bm25 = data['bm25']
                self.tfidf_vectorizer = data['tfidf_vectorizer']
                self.tfidf_matrix = data['tfidf_matrix']
