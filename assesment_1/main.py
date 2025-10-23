from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn
import os
import numpy as np

from data_processor import DataProcessor
from search_engine import SearchEngine
from llm_service import LLMService

app = FastAPI(title="Financial RAG System", version="1.0.0")

# Global variables
data_processor = None
search_engine = None
llm_service = None

class QueryRequest(BaseModel):
    query: str
    retrieval_mode: str = "semantic"  # semantic, lexical, hybrid
    k: int = 5

class QueryResponse(BaseModel):
    answer: str
    retrieved_sources: List[Dict[str, Any]]
    retrieval_mode: str
    query: str

@app.on_event("startup")
async def startup_event():
    """Initialize the system on startup"""
    global data_processor, search_engine, llm_service
    
    print("Initializing Financial RAG System...")
    
    # Initialize services
    data_processor = DataProcessor()
    search_engine = SearchEngine()
    llm_service = LLMService()
    
    # Check if indices exist
    indices_path = "indices"
    if os.path.exists(indices_path) and os.path.exists(os.path.join(indices_path, "search_data.pkl")):
        print("Loading existing indices...")
        search_engine.load_indices(indices_path)
    else:
        print("Building new indices...")
        # Load and process data
        data_processor.load_data("faqs.csv", "funds.csv")
        data_processor.create_embeddings()
        
        # Build search indices
        documents = data_processor.get_documents()
        embeddings = data_processor.get_embeddings()
        search_engine.build_indices(documents, embeddings)
        
        # Save indices
        search_engine.save_indices(indices_path)
    
    print("System initialized successfully!")

@app.get("/")
async def root():
    return {"message": "Financial RAG System API", "status": "running"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "documents_loaded": len(search_engine.documents) if search_engine else 0}

@app.post("/query", response_model=QueryResponse)
async def query_system(request: QueryRequest):
    """Main query endpoint"""
    try:
        # Perform retrieval based on mode
        if request.retrieval_mode == "semantic":
            retrieved_docs = search_engine.semantic_search(request.query, request.k, llm_service)
        elif request.retrieval_mode == "lexical":
            retrieved_docs = search_engine.lexical_search_bm25(request.query, request.k)
        elif request.retrieval_mode == "hybrid":
            retrieved_docs = search_engine.hybrid_search(request.query, request.k, llm_service=llm_service)
        else:
            raise HTTPException(status_code=400, detail="Invalid retrieval mode")
        
        # Generate answer using LLM
        answer = llm_service.generate_answer(request.query, retrieved_docs)
        
        # Prepare response
        response = QueryResponse(
            answer=answer,
            retrieved_sources=retrieved_docs,
            retrieval_mode=request.retrieval_mode,
            query=request.query
        )
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search/semantic")
async def semantic_search(query: str, k: int = 5):
    """Direct semantic search endpoint"""
    try:
        results = search_engine.semantic_search(query, k, llm_service)
        return {"query": query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search/lexical")
async def lexical_search(query: str, k: int = 5):
    """Direct lexical search endpoint"""
    try:
        results = search_engine.lexical_search_bm25(query, k)
        return {"query": query, "results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/search/hybrid")
async def hybrid_search(query: str, k: int = 5, alpha: float = 0.7):
    """Direct hybrid search endpoint"""
    try:
        results = search_engine.hybrid_search(query, k, alpha, llm_service)
        return {"query": query, "results": results, "alpha": alpha}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    if not search_engine:
        return {"error": "System not initialized"}
    
    return {
        "total_documents": len(search_engine.documents),
        "faq_count": len([d for d in search_engine.documents if d['type'] == 'faq']),
        "fund_count": len([d for d in search_engine.documents if d['type'] == 'fund']),
        "embeddings_shape": search_engine.embeddings.shape if search_engine.embeddings is not None else None,
        "faiss_index_size": search_engine.faiss_index.ntotal if search_engine.faiss_index else 0
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
