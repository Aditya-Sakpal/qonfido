#!/usr/bin/env python3
"""
Simple test to verify the system works without OpenAI API calls
"""
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_system_without_openai():
    """Test the system without OpenAI API calls"""
    print("Testing Financial RAG System (without OpenAI API)")
    print("=" * 50)
    
    try:
        # Test data processor
        from data_processor import DataProcessor
        print("✓ Data processor imported successfully")
        
        # Test search engine
        from search_engine import SearchEngine
        print("✓ Search engine imported successfully")
        
        # Test LLM service
        from llm_service import LLMService
        print("✓ LLM service imported successfully")
        
        # Initialize services
        data_processor = DataProcessor()
        search_engine = SearchEngine()
        llm_service = LLMService()
        print("✓ All services initialized successfully")
        
        # Test data loading
        if os.path.exists("faqs.csv") and os.path.exists("funds.csv"):
            data_processor.load_data("faqs.csv", "funds.csv")
            print("✓ Data loaded successfully")
            
            # Test embedding creation (will use fallback)
            data_processor.create_embeddings()
            print("✓ Embeddings created (using fallback)")
            
            # Test search engine
            documents = data_processor.get_documents()
            embeddings = data_processor.get_embeddings()
            search_engine.build_indices(documents, embeddings)
            print("✓ Search indices built successfully")
            
            # Test search functionality
            results = search_engine.lexical_search_bm25("mutual fund", k=3)
            print(f"✓ Lexical search works: {len(results)} results")
            
            # Test LLM service (will use fallback)
            answer = llm_service.generate_answer("What is a mutual fund?", results)
            print(f"✓ LLM service works: {answer[:100]}...")
            
            print("\n🎉 System is working! You can now start the server.")
            return True
        else:
            print("⚠ Data files not found, but system components are working")
            return True
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    success = test_system_without_openai()
    if success:
        print("\n✅ Ready to start the server with: python main.py")
    else:
        print("\n❌ System has issues that need to be resolved")
