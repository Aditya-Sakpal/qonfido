#!/usr/bin/env python3
"""
Startup script for the Financial RAG System
"""
import subprocess
import sys
import os
import time

def check_requirements():
    """Check if required files exist"""
    required_files = ["faqs.csv", "funds.csv"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"Error: Missing required files: {missing_files}")
        return False
    
    if not os.path.exists(".env"):
        print("Warning: .env file not found. Please create one with your OpenAI API key:")
        print("OPENAI_API_KEY=your_api_key_here")
        return False
    
    return True

def initialize_system():
    """Initialize the system if needed"""
    if not os.path.exists("indices") or not os.path.exists("indices/search_data.pkl"):
        print("Initializing system...")
        try:
            subprocess.run([sys.executable, "init_system.py"], check=True)
            print("System initialized successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Error initializing system: {e}")
            return False
    else:
        print("Using existing indices...")
    
    return True

def start_server():
    """Start the FastAPI server"""
    print("Starting Financial RAG System server...")
    print("Server will be available at: http://localhost:8000")
    print("API documentation: http://localhost:8000/docs")
    print("Press Ctrl+C to stop the server")
    
    try:
        subprocess.run([sys.executable, "main.py"])
    except KeyboardInterrupt:
        print("\nServer stopped.")

def main():
    """Main startup function"""
    print("Financial RAG System Startup")
    print("=" * 30)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Initialize system if needed
    if not initialize_system():
        sys.exit(1)
    
    # Start server
    start_server()

if __name__ == "__main__":
    main()
