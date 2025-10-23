#!/usr/bin/env python3
"""
Example usage of the Financial RAG System
This script demonstrates how to use the system programmatically
"""
import requests
import json
import time

def example_queries():
    """Example queries to test the system"""
    
    # Wait for server to be ready
    print("Waiting for server to start...")
    time.sleep(3)
    
    base_url = "http://localhost:8000"
    
    # Test queries
    queries = [
        {
            "name": "FAQ Query",
            "query": "What is a mutual fund?",
            "retrieval_mode": "semantic",
            "k": 3
        },
        {
            "name": "Fund Performance Query",
            "query": "Which funds have the best Sharpe ratio?",
            "retrieval_mode": "lexical",
            "k": 5
        },
        {
            "name": "Category Query",
            "query": "Show me large cap equity funds",
            "retrieval_mode": "hybrid",
            "k": 5
        },
        {
            "name": "Technical Query",
            "query": "What is CAGR and how is it calculated?",
            "retrieval_mode": "semantic",
            "k": 3
        }
    ]
    
    print("Financial RAG System - Example Usage")
    print("=" * 50)
    
    for i, query_info in enumerate(queries, 1):
        print(f"\n--- Example {i}: {query_info['name']} ---")
        print(f"Query: {query_info['query']}")
        print(f"Mode: {query_info['retrieval_mode']}")
        
        try:
            # Make request
            response = requests.post(
                f"{base_url}/query",
                json={
                    "query": query_info['query'],
                    "retrieval_mode": query_info['retrieval_mode'],
                    "k": query_info['k']
                },
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"Answer: {result['answer']}")
                print(f"Retrieved {len(result['retrieved_sources'])} sources")
                
                # Show top sources
                print("\nTop sources:")
                for j, source in enumerate(result['retrieved_sources'][:2], 1):
                    doc = source['document']
                    print(f"  {j}. {doc['type'].upper()}: {doc['content'][:100]}...")
                    print(f"     Score: {source['score']:.3f}")
            else:
                print(f"Error: {response.status_code} - {response.text}")
                
        except requests.exceptions.RequestException as e:
            print(f"Request failed: {e}")
        except Exception as e:
            print(f"Error: {e}")
        
        print("-" * 50)

def test_direct_search():
    """Test direct search endpoints"""
    base_url = "http://localhost:8000"
    
    print("\n--- Testing Direct Search Endpoints ---")
    
    # Test semantic search
    try:
        response = requests.get(
            f"{base_url}/search/semantic",
            params={"query": "best performing funds", "k": 3}
        )
        if response.status_code == 200:
            results = response.json()
            print(f"Semantic search found {len(results['results'])} results")
        else:
            print(f"Semantic search failed: {response.status_code}")
    except Exception as e:
        print(f"Semantic search error: {e}")
    
    # Test lexical search
    try:
        response = requests.get(
            f"{base_url}/search/lexical",
            params={"query": "Sharpe ratio", "k": 3}
        )
        if response.status_code == 200:
            results = response.json()
            print(f"Lexical search found {len(results['results'])} results")
        else:
            print(f"Lexical search failed: {response.status_code}")
    except Exception as e:
        print(f"Lexical search error: {e}")

def main():
    """Main function"""
    print("Starting Financial RAG System example...")
    print("Make sure the server is running (python main.py)")
    print("Press Ctrl+C to stop")
    
    try:
        example_queries()
        test_direct_search()
        print("\nExample completed successfully!")
    except KeyboardInterrupt:
        print("\nExample stopped by user.")
    except Exception as e:
        print(f"Example failed: {e}")

if __name__ == "__main__":
    main()
