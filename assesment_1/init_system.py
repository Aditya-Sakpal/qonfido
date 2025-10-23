#!/usr/bin/env python3
"""
Initialize the Financial RAG System
This script processes the data and creates embeddings
"""
import os
import sys
from data_processor import DataProcessor
from search_engine import SearchEngine

def main():
    print("Initializing Financial RAG System...")
    
    # Check if data files exist
    if not os.path.exists("faqs.csv"):
        print("Error: faqs.csv not found")
        sys.exit(1)
    
    if not os.path.exists("funds.csv"):
        print("Error: funds.csv not found")
        sys.exit(1)
    
    # Initialize data processor
    print("Loading and processing data...")
    data_processor = DataProcessor()
    data_processor.load_data("faqs.csv", "funds.csv")
    
    # Create embeddings
    print("Creating embeddings...")
    data_processor.create_embeddings()
    
    # Build search indices
    print("Building search indices...")
    search_engine = SearchEngine()
    documents = data_processor.get_documents()
    embeddings = data_processor.get_embeddings()
    search_engine.build_indices(documents, embeddings)
    
    # Save indices
    print("Saving indices...")
    search_engine.save_indices("indices")
    
    print("System initialization completed!")
    print(f"Processed {len(documents)} documents")
    print(f"Created embeddings with shape: {embeddings.shape}")

if __name__ == "__main__":
    main()
