#!/usr/bin/env python3
"""
Debug script to see Google AI response format
"""

import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def debug_response():
    """Debug the Google AI response format."""
    try:
        # Get API key
        api_key = os.getenv('GOOGLE_AI_API_KEY')
        if not api_key:
            print("❌ GOOGLE_AI_API_KEY not found")
            return
        
        # Configure Google AI
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Test with a simple JSON prompt
        prompt = """Return this JSON exactly as shown:
{
    "test": "value",
    "number": 42
}"""
        
        response = model.generate_content(prompt)
        
        print("Raw response:")
        print("=" * 50)
        print(repr(response.text))
        print("=" * 50)
        print("Response text:")
        print(response.text)
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    debug_response() 