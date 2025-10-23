#!/usr/bin/env python3
"""
Test script for the Financial RAG System
"""
import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test health endpoint"""
    print("Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"Health check: {response.json()}")
    return response.status_code == 200

def test_stats():
    """Test stats endpoint"""
    print("\nTesting stats endpoint...")
    response = requests.get(f"{BASE_URL}/stats")
    print(f"Stats: {json.dumps(response.json(), indent=2)}")
    return response.status_code == 200

def test_queries():
    """Test various query types"""
    test_queries = [
        {
            "query": "What is a mutual fund?",
            "retrieval_mode": "semantic",
            "k": 3
        },
        {
            "query": "Which funds have the best Sharpe ratio?",
            "retrieval_mode": "lexical",
            "k": 5
        },
        {
            "query": "What is CAGR?",
            "retrieval_mode": "hybrid",
            "k": 3
        },
        {
            "query": "Show me large cap equity funds",
            "retrieval_mode": "semantic",
            "k": 5
        }
    ]
    
    print("\nTesting query endpoints...")
    for i, test_case in enumerate(test_queries, 1):
        print(f"\n--- Test Case {i} ---")
        print(f"Query: {test_case['query']}")
        print(f"Mode: {test_case['retrieval_mode']}")
        
        try:
            response = requests.post(f"{BASE_URL}/query", json=test_case)
            if response.status_code == 200:
                result = response.json()
                print(f"Answer: {result['answer']}")
                print(f"Retrieved {len(result['retrieved_sources'])} sources")
                
                # Show top source
                if result['retrieved_sources']:
                    top_source = result['retrieved_sources'][0]
                    print(f"Top source score: {top_source['score']:.3f}")
                    print(f"Source type: {top_source['document']['type']}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
        except Exception as e:
            print(f"Exception: {e}")

def test_direct_search():
    """Test direct search endpoints"""
    print("\nTesting direct search endpoints...")
    
    # Test semantic search
    print("\n--- Semantic Search ---")
    response = requests.get(f"{BASE_URL}/search/semantic", params={"query": "best performing funds", "k": 3})
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results['results'])} results")
        for i, result in enumerate(results['results'][:2]):
            print(f"  {i+1}. Score: {result['score']:.3f}, Type: {result['document']['type']}")
    
    # Test lexical search
    print("\n--- Lexical Search ---")
    response = requests.get(f"{BASE_URL}/search/lexical", params={"query": "Sharpe ratio", "k": 3})
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results['results'])} results")
        for i, result in enumerate(results['results'][:2]):
            print(f"  {i+1}. Score: {result['score']:.3f}, Type: {result['document']['type']}")
    
    # Test hybrid search
    print("\n--- Hybrid Search ---")
    response = requests.get(f"{BASE_URL}/search/hybrid", params={"query": "balanced funds", "k": 3, "alpha": 0.7})
    if response.status_code == 200:
        results = response.json()
        print(f"Found {len(results['results'])} results")
        for i, result in enumerate(results['results'][:2]):
            print(f"  {i+1}. Score: {result['score']:.3f}, Type: {result['document']['type']}")

def main():
    """Run all tests"""
    print("Financial RAG System Test Suite")
    print("=" * 40)
    
    # Wait for server to be ready
    print("Waiting for server to start...")
    time.sleep(5)
    
    # Run tests
    if not test_health():
        print("Health check failed. Make sure the server is running.")
        return
    
    test_stats()
    test_queries()
    test_direct_search()
    
    print("\n" + "=" * 40)
    print("Test suite completed!")

if __name__ == "__main__":
    main()
