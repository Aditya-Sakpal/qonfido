#!/usr/bin/env python3
"""
Debug script to test OpenAI client initialization
"""
import sys
import os

print("Python version:", sys.version)
print("Python executable:", sys.executable)

try:
    import openai
    print("OpenAI version:", openai.__version__)
    print("OpenAI location:", openai.__file__)
except Exception as e:
    print("Error importing openai:", e)

# Test different initialization methods
print("\n=== Testing OpenAI Client Initialization ===")

# Method 1: Direct client creation
try:
    print("Method 1: Direct client creation")
    client = openai.OpenAI(api_key="test-key")
    print("✓ Method 1 successful")
except Exception as e:
    print(f"✗ Method 1 failed: {e}")

# Method 2: With environment variable
try:
    print("\nMethod 2: With environment variable")
    os.environ['OPENAI_API_KEY'] = 'test-key'
    client = openai.OpenAI()
    print("✓ Method 2 successful")
except Exception as e:
    print(f"✗ Method 2 failed: {e}")

# Method 3: Legacy method
try:
    print("\nMethod 3: Legacy method")
    openai.api_key = "test-key"
    print("✓ Method 3 successful")
except Exception as e:
    print(f"✗ Method 3 failed: {e}")

print("\n=== Testing API calls ===")

# Test a simple API call
try:
    print("Testing simple API call...")
    client = openai.OpenAI(api_key="test-key")
    # This will fail but should not give the proxies error
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=[{"role": "user", "content": "test"}],
        max_tokens=5
    )
    print("✓ API call successful")
except Exception as e:
    print(f"API call failed (expected): {e}")
    if "proxies" in str(e):
        print("❌ PROXIES ERROR DETECTED!")
    else:
        print("✓ No proxies error - this is good!")
